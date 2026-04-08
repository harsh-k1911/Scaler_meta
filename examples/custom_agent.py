"""
Example: Simple custom agent for cancer detection.
Demonstrates how to create and evaluate a custom agent.
"""

from typing import Dict, Any
import numpy as np

from src.models import Action
from src.grader import AgentGrader
from src.tasks import get_task


def my_custom_agent(observation: Dict[str, Any]) -> int:
    """
    Example custom agent implementation.
    
    This is a simple demonstration agent that combines multiple signals.
    You can replace this with your own ML model or decision logic.
    
    Args:
        observation: Patient observation dictionary
        
    Returns:
        Action (0=BIOPSY, 1=FOLLOW_UP, 2=CLEAR)
    """
    # Extract features
    risk_score = observation['risk_score']
    image_features = np.array(observation['image_features'])
    symptoms = np.array(observation['symptoms'])
    age = observation['age']
    family_history = observation['has_family_history']
    
    # Compute custom risk assessment
    # This is just an example - you would use your own logic/model here
    
    # Image analysis
    high_risk_features = np.sum(image_features > 0.75)
    mean_features = np.mean(image_features)
    
    # Symptom severity
    symptom_count = np.sum(symptoms)
    
    # Combined risk
    combined_risk = (
        0.40 * risk_score +
        0.30 * mean_features +
        0.15 * (high_risk_features / 10.0) +
        0.10 * (symptom_count / 5.0) +
        0.05 * (1.0 if family_history else 0.0)
    )
    
    # Age adjustment
    if age > 65:
        combined_risk += 0.05
    
    # Decision thresholds
    if combined_risk >= 0.60:
        return int(Action.ORDER_BIOPSY)
    elif combined_risk >= 0.35:
        return int(Action.FOLLOW_UP_6_MONTHS)
    else:
        return int(Action.CLEAR_PATIENT)


def main():
    """Evaluate custom agent on all difficulty levels."""
    print("\n" + "="*60)
    print("CUSTOM AGENT EXAMPLE")
    print("="*60)
    
    grader = AgentGrader(verbose=True)
    
    # Evaluate on all difficulties
    results = grader.evaluate_all_tasks(
        agent_fn=my_custom_agent,
        seed=42,
        num_episodes=1
    )
    
    print("\nExample completed!")
    print("Modify the my_custom_agent() function to implement your own logic.")


if __name__ == "__main__":
    main()
