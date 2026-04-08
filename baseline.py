"""
Baseline agent for cancer detection using rule-based thresholds.
Provides a simple benchmark for comparison.
"""

from typing import Dict, Any
import numpy as np

from src.models import Action
from src.grader import AgentGrader
from src.tasks import get_task


class BaselineAgent:
    """
    Simple rule-based agent using risk score thresholds.
    
    Strategy:
    - High risk (>= high_threshold): Order biopsy
    - Medium risk (>= low_threshold): Follow-up in 6 months
    - Low risk (< low_threshold): Clear patient
    
    Also incorporates basic feature analysis for improved decisions.
    """
    
    def __init__(
        self,
        high_threshold: float = 0.65,
        low_threshold: float = 0.35,
        use_features: bool = True
    ):
        """
        Initialize baseline agent.
        
        Args:
            high_threshold: Threshold for ordering biopsy
            low_threshold: Threshold for follow-up vs clear
            use_features: Whether to use imaging features in addition to risk score
        """
        self.high_threshold = high_threshold
        self.low_threshold = low_threshold
        self.use_features = use_features
    
    def __call__(self, observation: Dict[str, Any]) -> int:
        """
        Make decision based on observation.
        
        Args:
            observation: Patient observation dictionary
            
        Returns:
            Action (0=BIOPSY, 1=FOLLOW_UP, 2=CLEAR)
        """
        risk_score = observation['risk_score']
        
        # Enhanced decision using imaging features
        if self.use_features:
            # Analyze imaging features
            image_features = np.array(observation['image_features'])
            mean_feature = np.mean(image_features)
            max_feature = np.max(image_features)
            
            # Count suspicious features (>0.7)
            suspicious_count = np.sum(image_features > 0.7)
            
            # Adjust risk score based on features
            adjusted_risk = risk_score
            
            # Strong imaging signals
            if max_feature > 0.85 or suspicious_count >= 4:
                adjusted_risk = max(adjusted_risk, 0.7)
            
            # Very suspicious: multiple high features
            if suspicious_count >= 6 and mean_feature > 0.65:
                adjusted_risk = max(adjusted_risk, 0.75)
            
            # Age and family history adjustment
            age = observation['age']
            family_history = observation['has_family_history']
            
            if age > 60 and family_history:
                adjusted_risk += 0.1
            
            # Symptom check
            symptoms = np.array(observation['symptoms'])
            symptom_count = np.sum(symptoms)
            
            if symptom_count >= 3:
                adjusted_risk += 0.05
            
            # Clip to valid range
            adjusted_risk = np.clip(adjusted_risk, 0.0, 1.0)
            
        else:
            adjusted_risk = risk_score
        
        # Make decision based on adjusted risk
        if adjusted_risk >= self.high_threshold:
            return int(Action.ORDER_BIOPSY)
        elif adjusted_risk >= self.low_threshold:
            return int(Action.FOLLOW_UP_6_MONTHS)
        else:
            return int(Action.CLEAR_PATIENT)


def run_baseline(difficulty: str = "medium", seed: int = 42, verbose: bool = True) -> float:
    """
    Run baseline agent on specified difficulty.
    
    Args:
        difficulty: 'easy', 'medium', or 'hard'
        seed: Random seed for reproducibility
        verbose: Print detailed output
        
    Returns:
        Score (0.0 to 1.0)
    """
    # Create baseline agent with optimized thresholds
    if difficulty == "easy":
        # Easy task: can be more conservative
        agent = BaselineAgent(high_threshold=0.60, low_threshold=0.35)
    elif difficulty == "medium":
        # Medium task: balanced thresholds
        agent = BaselineAgent(high_threshold=0.55, low_threshold=0.30)
    else:  # hard
        # Hard task: more aggressive detection
        agent = BaselineAgent(high_threshold=0.50, low_threshold=0.25)
    
    # Evaluate
    grader = AgentGrader(verbose=verbose)
    task = get_task(difficulty, seed=seed)
    result = grader.evaluate_agent(agent, task, num_episodes=1)
    
    return result.score


def main():
    """Run baseline agent on all difficulty levels."""
    print("\n" + "="*60)
    print("BASELINE AGENT EVALUATION")
    print("="*60)
    print("\nRule-based agent using risk score thresholds and feature analysis.")
    print("This provides a benchmark for comparison with learned agents.\n")
    
    results = {}
    
    for difficulty in ['easy', 'medium', 'hard']:
        score = run_baseline(difficulty=difficulty, seed=42, verbose=True)
        results[difficulty] = score
    
    print("\n" + "="*60)
    print("BASELINE SUMMARY")
    print("="*60)
    for difficulty, score in results.items():
        print(f"{difficulty.upper():6s}: {score:.3f}")
    
    avg_score = sum(results.values()) / len(results)
    print(f"\nAverage Score: {avg_score:.3f}")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
