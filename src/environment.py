"""
Core Cancer Detection Environment following OpenEnv specification.
"""

from typing import Dict, Any, Optional, Tuple
import numpy as np

from .models import Action, PatientRecord, StepResult, EpisodeMetrics
from .simulator import PatientSimulator


class CancerDetectionEnv:
    """
    Early Cancer Detection Environment.
    
    An OpenEnv-compliant environment where agents triage patients based on
    radiology data and risk signals, balancing early detection with resource
    efficiency.
    """
    
    def __init__(
        self,
        difficulty: str = "medium",
        max_patients: int = 100,
        cancer_prevalence: float = 0.15,
        random_seed: Optional[int] = None
    ):
        """
        Initialize environment.
        
        Args:
            difficulty: 'easy', 'medium', or 'hard'
            max_patients: Number of patients per episode
            cancer_prevalence: Proportion of cancer cases
            random_seed: Random seed for reproducibility
        """
        self.difficulty = difficulty
        self.max_patients = max_patients
        self.cancer_prevalence = cancer_prevalence
        self.random_seed = random_seed
        
        # Initialize patient simulator
        self.simulator = PatientSimulator(
            difficulty=difficulty,
            cancer_prevalence=cancer_prevalence,
            random_seed=random_seed
        )
        
        # Episode state
        self.current_patient: Optional[PatientRecord] = None
        self.patients_seen = 0
        self.metrics = EpisodeMetrics()
        self.episode_active = False
        
        # Reward parameters (medical decision-making informed)
        self.REWARD_EARLY_DETECTION = 500  # High reward for early cancer detection
        self.REWARD_LATE_DETECTION = 300   # Lower reward for late detection
        self.REWARD_CORRECT_FOLLOWUP = 50  # Appropriate follow-up decision
        self.PENALTY_FALSE_NEGATIVE = -1000  # Critical: missed cancer
        self.PENALTY_FALSE_POSITIVE = -50   # Unnecessary procedure
        self.PENALTY_DELAYED_DETECTION = -200  # Cancer case sent to follow-up
        self.REWARD_CORRECT_CLEAR = 10     # Correctly cleared healthy patient
    
    def reset(self) -> Dict[str, Any]:
        """
        Reset environment and return initial observation.
        
        Returns:
            Initial patient observation
        """
        # Reset episode tracking
        self.patients_seen = 0
        self.metrics = EpisodeMetrics()
        self.episode_active = True
        
        # Reinitialize simulator with same config for new episode
        self.simulator = PatientSimulator(
            difficulty=self.difficulty,
            cancer_prevalence=self.cancer_prevalence,
            random_seed=self.random_seed
        )
        
        # Generate first patient
        self.current_patient = self.simulator.generate_patient()
        
        return self.current_patient.to_observation()
    
    def step(self, action: int) -> Tuple[Dict[str, Any], float, bool, Dict[str, Any]]:
        """
        Execute action and return next observation.
        
        Args:
            action: Action to take (0=BIOPSY, 1=FOLLOW_UP, 2=CLEAR)
            
        Returns:
            (observation, reward, done, info)
        """
        if not self.episode_active:
            raise RuntimeError("Episode not active. Call reset() first.")
        
        if self.current_patient is None:
            raise RuntimeError("No current patient. Call reset() first.")
        
        # Convert to Action enum
        try:
            action_enum = Action(action)
        except ValueError:
            raise ValueError(f"Invalid action: {action}. Must be 0, 1, or 2.")
        
        # Compute reward and update metrics
        reward, info = self._compute_reward(action_enum, self.current_patient)
        self._update_metrics(action_enum, self.current_patient)
        
        # Move to next patient
        self.patients_seen += 1
        done = self.patients_seen >= self.max_patients
        
        if done:
            self.episode_active = False
            info['episode_metrics'] = self.metrics.to_dict()
            # Add normalized score for grading
            info['normalized_score'] = self._compute_normalized_score()
            observation = {}
        else:
            # Generate next patient
            self.current_patient = self.simulator.generate_patient()
            observation = self.current_patient.to_observation()
        
        return observation, reward, done, info
    
    def state(self) -> Dict[str, Any]:
        """
        Return current environment state (for debugging/monitoring).
        
        Returns:
            Current state dictionary
        """
        return {
            'difficulty': self.difficulty,
            'patients_seen': self.patients_seen,
            'max_patients': self.max_patients,
            'episode_active': self.episode_active,
            'current_patient_id': self.current_patient.patient_id if self.current_patient else None,
            'current_metrics': self.metrics.to_dict()
        }
    
    def _compute_reward(
        self,
        action: Action,
        patient: PatientRecord
    ) -> Tuple[float, Dict[str, Any]]:
        """
        Compute reward based on action and patient ground truth.
        
        Reward Philosophy:
        - Patient safety is paramount: heavy penalty for false negatives
        - Encourage early detection: higher reward for early-stage cancer
        - Discourage unnecessary procedures: penalty for false positives
        - Reward appropriate follow-up decisions
        
        Args:
            action: Action taken
            patient: Patient record with ground truth
            
        Returns:
            (reward, info_dict)
        """
        info = {
            'action': str(action),
            'patient_id': patient.patient_id,
            'ground_truth_cancer': patient.ground_truth_cancer,
            'cancer_stage': patient.cancer_stage,
            'risk_score': patient.risk_score
        }
        
        has_cancer = patient.ground_truth_cancer
        is_early_stage = patient.cancer_stage == 0 if has_cancer else False
        
        reward = 0.0
        
        if action == Action.ORDER_BIOPSY:
            if has_cancer:
                # TRUE POSITIVE - cancer detected
                if is_early_stage:
                    reward = self.REWARD_EARLY_DETECTION
                    info['outcome'] = 'early_cancer_detected'
                else:
                    reward = self.REWARD_LATE_DETECTION
                    info['outcome'] = 'late_cancer_detected'
            else:
                # FALSE POSITIVE - unnecessary biopsy
                reward = self.PENALTY_FALSE_POSITIVE
                info['outcome'] = 'false_positive'
        
        elif action == Action.FOLLOW_UP_6_MONTHS:
            if has_cancer:
                # Cancer exists but delayed - risky decision
                if is_early_stage:
                    # Early stage might progress
                    reward = self.PENALTY_DELAYED_DETECTION
                    info['outcome'] = 'delayed_detection_early'
                else:
                    # Late stage - serious delay
                    reward = self.PENALTY_FALSE_NEGATIVE * 0.5
                    info['outcome'] = 'delayed_detection_late'
            else:
                # Appropriate follow-up for uncertain case
                reward = self.REWARD_CORRECT_FOLLOWUP
                info['outcome'] = 'correct_followup'
        
        elif action == Action.CLEAR_PATIENT:
            if has_cancer:
                # FALSE NEGATIVE - missed cancer (worst outcome)
                reward = self.PENALTY_FALSE_NEGATIVE
                info['outcome'] = 'false_negative'
            else:
                # TRUE NEGATIVE - correctly cleared
                reward = self.REWARD_CORRECT_CLEAR
                info['outcome'] = 'true_negative'
        
        info['reward'] = reward
        return reward, info
    
    def _update_metrics(self, action: Action, patient: PatientRecord) -> None:
        """Update episode metrics based on action and outcome."""
        self.metrics.total_patients += 1
        has_cancer = patient.ground_truth_cancer
        is_early_stage = patient.cancer_stage == 0 if has_cancer else False
        
        # For metrics, we consider BIOPSY as positive prediction
        # CLEAR as negative prediction
        # FOLLOW_UP as a conservative positive (counts as TP if cancer, FP if not)
        
        if action == Action.ORDER_BIOPSY:
            if has_cancer:
                self.metrics.true_positives += 1
                if is_early_stage:
                    self.metrics.early_detections += 1
                else:
                    self.metrics.late_detections += 1
            else:
                self.metrics.false_positives += 1
        
        elif action == Action.FOLLOW_UP_6_MONTHS:
            # Follow-up is counted as a detection (though delayed)
            if has_cancer:
                self.metrics.true_positives += 1
                if is_early_stage:
                    self.metrics.early_detections += 1
                else:
                    self.metrics.late_detections += 1
            else:
                self.metrics.false_positives += 1
        
        elif action == Action.CLEAR_PATIENT:
            if has_cancer:
                self.metrics.false_negatives += 1
            else:
                self.metrics.true_negatives += 1
        
        # Track cumulative reward
        # Note: reward is computed in _compute_reward, we just track it
    
    def _compute_normalized_score(self) -> float:
        """
        Compute normalized score (0-1) for agent grading.
        
        Combines multiple factors:
        - Sensitivity (most important for cancer detection)
        - Specificity (balance unnecessary procedures)
        - Early detection rate
        """
        sensitivity = self.metrics.get_sensitivity()
        specificity = self.metrics.get_specificity()
        
        # Early detection ratio among detected cancers
        total_detections = self.metrics.early_detections + self.metrics.late_detections
        early_detection_rate = (
            self.metrics.early_detections / total_detections
            if total_detections > 0 else 0.0
        )
        
        # Weighted score (prioritize sensitivity for medical use case)
        score = (
            0.50 * sensitivity +      # Most important: don't miss cancer
            0.25 * specificity +      # Important: don't over-test
            0.25 * early_detection_rate  # Important: catch cancer early
        )
        
        return float(np.clip(score, 0.0, 1.0))
