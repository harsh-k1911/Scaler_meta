"""
Data models for the Cancer Detection Environment.
Defines typed structures for observations, actions, and state.
"""

from enum import IntEnum
from typing import Dict, Any, Optional
from dataclasses import dataclass
import numpy as np
from numpy.typing import NDArray


class Action(IntEnum):
    """Available actions for the cancer detection agent."""
    ORDER_BIOPSY = 0
    FOLLOW_UP_6_MONTHS = 1
    CLEAR_PATIENT = 2

    def __str__(self) -> str:
        return self.name


@dataclass
class PatientRecord:
    """
    Complete patient record with clinical and imaging data.
    
    Attributes:
        patient_id: Unique identifier
        risk_score: Computed risk score (0-1)
        image_features: 10D vector of imaging features
        symptoms: 5D binary vector of symptom presence
        age: Patient age (18-90)
        has_family_history: Family history of cancer
        ground_truth_cancer: True cancer status (for evaluation)
        cancer_stage: If cancer present, stage (0=early, 1=late)
    """
    patient_id: str
    risk_score: float
    image_features: NDArray[np.float32]
    symptoms: NDArray[np.int32]
    age: int
    has_family_history: bool
    ground_truth_cancer: bool
    cancer_stage: Optional[int] = None  # 0=early, 1=late
    
    def to_observation(self) -> Dict[str, Any]:
        """Convert to observation dict (without ground truth)."""
        return {
            'patient_id': self.patient_id,
            'risk_score': float(self.risk_score),
            'image_features': self.image_features.tolist(),
            'symptoms': self.symptoms.tolist(),
            'age': int(self.age),
            'has_family_history': bool(self.has_family_history)
        }


@dataclass
class StepResult:
    """Result of environment step."""
    observation: Dict[str, Any]
    reward: float
    done: bool
    info: Dict[str, Any]


@dataclass
class EpisodeMetrics:
    """Metrics tracked during an episode."""
    total_patients: int = 0
    true_positives: int = 0
    false_positives: int = 0
    true_negatives: int = 0
    false_negatives: int = 0
    early_detections: int = 0
    late_detections: int = 0
    total_reward: float = 0.0
    
    def get_accuracy(self) -> float:
        """Calculate accuracy."""
        total = self.total_patients
        if total == 0:
            return 0.0
        correct = self.true_positives + self.true_negatives
        return correct / total
    
    def get_sensitivity(self) -> float:
        """Calculate sensitivity (recall for cancer cases)."""
        positives = self.true_positives + self.false_negatives
        if positives == 0:
            return 0.0
        return self.true_positives / positives
    
    def get_specificity(self) -> float:
        """Calculate specificity (correct negatives)."""
        negatives = self.true_negatives + self.false_positives
        if negatives == 0:
            return 0.0
        return self.true_negatives / negatives
    
    def get_precision(self) -> float:
        """Calculate precision (positive predictive value)."""
        predicted_positive = self.true_positives + self.false_positives
        if predicted_positive == 0:
            return 0.0
        return self.true_positives / predicted_positive
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metrics to dictionary."""
        return {
            'total_patients': self.total_patients,
            'true_positives': self.true_positives,
            'false_positives': self.false_positives,
            'true_negatives': self.true_negatives,
            'false_negatives': self.false_negatives,
            'early_detections': self.early_detections,
            'late_detections': self.late_detections,
            'total_reward': self.total_reward,
            'accuracy': self.get_accuracy(),
            'sensitivity': self.get_sensitivity(),
            'specificity': self.get_specificity(),
            'precision': self.get_precision()
        }
