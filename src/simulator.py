"""
Patient data simulator with realistic feature distributions.
Generates synthetic patient records with configurable cancer probability.
"""

import numpy as np
from typing import Tuple, Optional
from .models import PatientRecord


class PatientSimulator:
    """
    Generates realistic patient data with configurable difficulty.
    
    Difficulty is controlled by the separation between healthy and
    malignant feature distributions.
    """
    
    def __init__(
        self,
        difficulty: str = "medium",
        cancer_prevalence: float = 0.15,
        random_seed: Optional[int] = None
    ):
        """
        Initialize patient simulator.
        
        Args:
            difficulty: One of 'easy', 'medium', 'hard'
            cancer_prevalence: Base rate of cancer in population
            random_seed: Random seed for reproducibility
        """
        self.difficulty = difficulty
        self.cancer_prevalence = cancer_prevalence
        self.rng = np.random.RandomState(random_seed)
        self.patient_counter = 0
        
        # Configure difficulty parameters
        if difficulty == "easy":
            self.feature_separation = 3.0  # Large separation
            self.noise_level = 0.1
            self.feature_overlap = 0.05
        elif difficulty == "medium":
            self.feature_separation = 1.5  # Moderate separation
            self.noise_level = 0.3
            self.feature_overlap = 0.20
        elif difficulty == "hard":
            self.feature_separation = 0.8  # Subtle separation
            self.noise_level = 0.5
            self.feature_overlap = 0.40
        else:
            raise ValueError(f"Unknown difficulty: {difficulty}")
    
    def generate_patient(self, force_cancer: Optional[bool] = None) -> PatientRecord:
        """
        Generate a single patient record.
        
        Args:
            force_cancer: If set, force cancer status (for testing)
            
        Returns:
            PatientRecord with all features and ground truth
        """
        self.patient_counter += 1
        patient_id = f"P{self.patient_counter:06d}"
        
        # Determine cancer status
        if force_cancer is not None:
            has_cancer = force_cancer
        else:
            has_cancer = self.rng.random() < self.cancer_prevalence
        
        # Generate demographics
        age = self._generate_age(has_cancer)
        has_family_history = self._generate_family_history(has_cancer)
        
        # Generate imaging features
        image_features = self._generate_image_features(has_cancer)
        
        # Generate symptoms
        symptoms = self._generate_symptoms(has_cancer)
        
        # Compute risk score (combines multiple factors)
        risk_score = self._compute_risk_score(
            age, has_family_history, image_features, symptoms, has_cancer
        )
        
        # Determine cancer stage if present
        cancer_stage = None
        if has_cancer:
            # 60% early stage, 40% late stage for realistic distribution
            cancer_stage = 0 if self.rng.random() < 0.6 else 1
        
        return PatientRecord(
            patient_id=patient_id,
            risk_score=risk_score,
            image_features=image_features,
            symptoms=symptoms,
            age=age,
            has_family_history=has_family_history,
            ground_truth_cancer=has_cancer,
            cancer_stage=cancer_stage
        )
    
    def _generate_age(self, has_cancer: bool) -> int:
        """Generate age (cancer risk increases with age)."""
        if has_cancer:
            # Cancer cases skew older
            mean_age = 62
            std_age = 12
        else:
            # Healthy cases younger distribution
            mean_age = 48
            std_age = 15
        
        age = int(self.rng.normal(mean_age, std_age))
        return np.clip(age, 18, 90)
    
    def _generate_family_history(self, has_cancer: bool) -> bool:
        """Generate family history (strong predictor)."""
        if has_cancer:
            prob_family_history = 0.35
        else:
            prob_family_history = 0.15
        
        return self.rng.random() < prob_family_history
    
    def _generate_image_features(self, has_cancer: bool) -> np.ndarray:
        """
        Generate 10D imaging feature vector.
        
        Features represent: density, calcifications, asymmetry,
        border irregularity, texture patterns, etc.
        """
        if has_cancer:
            # Malignant: higher feature values
            mean = np.array([0.7, 0.65, 0.6, 0.75, 0.7, 0.68, 0.72, 0.65, 0.7, 0.63])
            # Adjust mean based on difficulty
            mean = mean - (1 - self.feature_separation / 3.0) * 0.3
        else:
            # Benign: lower feature values
            mean = np.array([0.3, 0.35, 0.4, 0.25, 0.3, 0.32, 0.28, 0.35, 0.3, 0.37])
            # Add noise based on difficulty
            mean = mean + self.feature_overlap * 0.2
        
        # Generate features with noise
        std = np.ones(10) * self.noise_level
        features = self.rng.normal(mean, std)
        
        # Clip to valid range [0, 1]
        features = np.clip(features, 0.0, 1.0).astype(np.float32)
        
        return features
    
    def _generate_symptoms(self, has_cancer: bool) -> np.ndarray:
        """
        Generate 5 binary symptoms.
        
        Symptoms: pain, fatigue, weight_loss, lump_detected, skin_changes
        """
        if has_cancer:
            # Higher probability of symptoms
            symptom_probs = np.array([0.4, 0.5, 0.35, 0.6, 0.3])
        else:
            # Lower probability of symptoms
            symptom_probs = np.array([0.15, 0.25, 0.1, 0.05, 0.05])
        
        symptoms = (self.rng.random(5) < symptom_probs).astype(np.int32)
        return symptoms
    
    def _compute_risk_score(
        self,
        age: int,
        has_family_history: bool,
        image_features: np.ndarray,
        symptoms: np.ndarray,
        has_cancer: bool
    ) -> float:
        """
        Compute overall risk score using weighted combination.
        
        This is a realistic risk model based on medical literature,
        with added noise based on difficulty.
        """
        # Age factor (normalized)
        age_factor = (age - 18) / (90 - 18)
        
        # Family history factor
        family_factor = 0.3 if has_family_history else 0.0
        
        # Imaging factor (mean of top 5 features)
        top_features = np.sort(image_features)[-5:]
        imaging_factor = np.mean(top_features)
        
        # Symptom factor
        symptom_factor = np.sum(symptoms) / 5.0
        
        # Weighted combination
        risk = (
            0.25 * age_factor +
            0.25 * family_factor +
            0.35 * imaging_factor +
            0.15 * symptom_factor
        )
        
        # Add realistic noise
        noise = self.rng.normal(0, 0.05 * (1 + self.noise_level))
        risk = risk + noise
        
        # In hard mode, add confounding factors
        if self.difficulty == "hard":
            # Some healthy patients have high risk scores
            if not has_cancer and self.rng.random() < 0.15:
                risk += self.rng.uniform(0.2, 0.4)
            # Some cancer patients have low risk scores
            elif has_cancer and self.rng.random() < 0.10:
                risk -= self.rng.uniform(0.2, 0.3)
        
        return float(np.clip(risk, 0.0, 1.0))
    
    def generate_batch(self, n: int) -> list[PatientRecord]:
        """Generate batch of patients."""
        return [self.generate_patient() for _ in range(n)]
