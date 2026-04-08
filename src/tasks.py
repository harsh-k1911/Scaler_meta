"""
Task definitions for different difficulty levels.
Each task provides a configured environment and evaluation logic.
"""

from typing import Dict, Any, Callable
from dataclasses import dataclass

from .environment import CancerDetectionEnv


@dataclass
class Task:
    """
    A task definition with evaluation logic.
    
    Attributes:
        name: Task identifier
        description: Human-readable description
        difficulty: Difficulty level
        env_factory: Function that creates the environment
        evaluation_fn: Function that evaluates agent performance
    """
    name: str
    description: str
    difficulty: str
    env_factory: Callable[[], CancerDetectionEnv]
    evaluation_fn: Callable[[Dict[str, Any]], float]


def create_easy_task(seed: int = 42) -> Task:
    """
    Easy difficulty task.
    
    Characteristics:
    - Clear separation between healthy and malignant cases
    - Low noise in features
    - Risk scores are highly predictive
    - 100 patients per episode
    
    Returns:
        Task instance
    """
    def env_factory() -> CancerDetectionEnv:
        return CancerDetectionEnv(
            difficulty="easy",
            max_patients=100,
            cancer_prevalence=0.15,
            random_seed=seed
        )
    
    def evaluate(episode_metrics: Dict[str, Any]) -> float:
        """
        Evaluate agent on easy task.
        
        Expected performance: >0.90 score
        High bar because data is clean and separable.
        """
        sensitivity = episode_metrics.get('sensitivity', 0.0)
        specificity = episode_metrics.get('specificity', 0.0)
        
        # For easy task, we expect very high sensitivity
        # Penalize heavily for missing cancer
        if sensitivity < 0.95:
            base_score = sensitivity * 0.5
        else:
            base_score = 0.5 + (sensitivity - 0.95) * 10  # Reward high sensitivity
        
        # Add specificity component
        specificity_score = specificity * 0.4
        
        # Bonus for perfect or near-perfect performance
        total_score = base_score + specificity_score
        if sensitivity >= 0.98 and specificity >= 0.85:
            total_score += 0.1  # Bonus
        
        return min(1.0, total_score)
    
    return Task(
        name="easy",
        description="Clear separation between healthy and malignant cases. Risk scores are highly predictive.",
        difficulty="easy",
        env_factory=env_factory,
        evaluation_fn=evaluate
    )


def create_medium_task(seed: int = 42) -> Task:
    """
    Medium difficulty task.
    
    Characteristics:
    - Overlapping feature distributions
    - Moderate noise
    - Some ambiguous cases
    - 100 patients per episode
    
    Returns:
        Task instance
    """
    def env_factory() -> CancerDetectionEnv:
        return CancerDetectionEnv(
            difficulty="medium",
            max_patients=100,
            cancer_prevalence=0.15,
            random_seed=seed
        )
    
    def evaluate(episode_metrics: Dict[str, Any]) -> float:
        """
        Evaluate agent on medium task.
        
        Expected performance: 0.70-0.85 score
        Balanced evaluation with realistic expectations.
        """
        sensitivity = episode_metrics.get('sensitivity', 0.0)
        specificity = episode_metrics.get('specificity', 0.0)
        accuracy = episode_metrics.get('accuracy', 0.0)
        
        # Weighted combination favoring sensitivity
        score = (
            0.50 * sensitivity +
            0.30 * specificity +
            0.20 * accuracy
        )
        
        # Penalty for very low sensitivity (dangerous)
        if sensitivity < 0.70:
            score *= 0.5
        
        return min(1.0, score)
    
    return Task(
        name="medium",
        description="Overlapping features with moderate ambiguity. Some cases are challenging to classify.",
        difficulty="medium",
        env_factory=env_factory,
        evaluation_fn=evaluate
    )


def create_hard_task(seed: int = 42) -> Task:
    """
    Hard difficulty task.
    
    Characteristics:
    - Noisy data with subtle signals
    - Confounding factors present
    - Realistic edge cases
    - 100 patients per episode
    
    Returns:
        Task instance
    """
    def env_factory() -> CancerDetectionEnv:
        return CancerDetectionEnv(
            difficulty="hard",
            max_patients=100,
            cancer_prevalence=0.15,
            random_seed=seed
        )
    
    def evaluate(episode_metrics: Dict[str, Any]) -> float:
        """
        Evaluate agent on hard task.
        
        Expected performance: 0.60-0.75 score
        Realistic expectations for noisy data.
        """
        sensitivity = episode_metrics.get('sensitivity', 0.0)
        specificity = episode_metrics.get('specificity', 0.0)
        false_negatives = episode_metrics.get('false_negatives', 0)
        
        # High weight on sensitivity (critical for cancer)
        score = 0.60 * sensitivity + 0.40 * specificity
        
        # Heavy penalty for multiple missed cancers
        if false_negatives >= 3:
            score *= 0.7
        elif false_negatives >= 5:
            score *= 0.5
        
        return min(1.0, score)
    
    return Task(
        name="hard",
        description="Noisy data with subtle signals and realistic edge cases. Requires careful decision-making.",
        difficulty="hard",
        env_factory=env_factory,
        evaluation_fn=evaluate
    )


# Task registry
TASKS = {
    'easy': create_easy_task,
    'medium': create_medium_task,
    'hard': create_hard_task
}


def get_task(difficulty: str, seed: int = 42) -> Task:
    """
    Get task by difficulty level.
    
    Args:
        difficulty: 'easy', 'medium', or 'hard'
        seed: Random seed for reproducibility
        
    Returns:
        Task instance
    """
    if difficulty not in TASKS:
        raise ValueError(f"Unknown difficulty: {difficulty}. Must be one of {list(TASKS.keys())}")
    
    return TASKS[difficulty](seed=seed)
