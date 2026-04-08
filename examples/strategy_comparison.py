"""
Advanced Examples: Different Agent Strategies

This file demonstrates various approaches to building cancer detection agents:
1. Conservative Agent (maximize sensitivity)
2. Balanced Agent (balance sensitivity/specificity)
3. Efficient Agent (minimize false positives)
4. ML-based Agent (simple classifier)
"""

from typing import Dict, Any
import numpy as np
from src.models import Action
from src.grader import AgentGrader


class ConservativeAgent:
    """
    Conservative strategy: Prioritize not missing any cancer cases.
    Better to have false positives than false negatives.
    """
    
    def __call__(self, obs: Dict[str, Any]) -> int:
        risk = obs['risk_score']
        features = np.array(obs['image_features'])
        
        # Very low threshold for biopsy
        if risk >= 0.45 or np.max(features) > 0.70:
            return int(Action.ORDER_BIOPSY)
        elif risk >= 0.25:
            return int(Action.FOLLOW_UP_6_MONTHS)
        else:
            return int(Action.CLEAR_PATIENT)


class BalancedAgent:
    """
    Balanced strategy: Optimize for overall accuracy.
    Use multiple signals for better decisions.
    """
    
    def __call__(self, obs: Dict[str, Any]) -> int:
        risk = obs['risk_score']
        features = np.array(obs['image_features'])
        symptoms = np.array(obs['symptoms'])
        age = obs['age']
        family_history = obs['has_family_history']
        
        # Compute weighted risk
        feature_score = np.mean(features)
        symptom_score = np.sum(symptoms) / 5.0
        age_score = (age - 18) / (90 - 18)
        
        combined_risk = (
            0.40 * risk +
            0.30 * feature_score +
            0.15 * symptom_score +
            0.10 * age_score +
            0.05 * (1.0 if family_history else 0.0)
        )
        
        # Balanced thresholds
        if combined_risk >= 0.60:
            return int(Action.ORDER_BIOPSY)
        elif combined_risk >= 0.35:
            return int(Action.FOLLOW_UP_6_MONTHS)
        else:
            return int(Action.CLEAR_PATIENT)


class EfficientAgent:
    """
    Efficient strategy: Minimize unnecessary procedures.
    Higher bar for ordering biopsies.
    """
    
    def __call__(self, obs: Dict[str, Any]) -> int:
        risk = obs['risk_score']
        features = np.array(obs['image_features'])
        symptoms = np.array(obs['symptoms'])
        
        # Count strong signals
        high_risk_features = np.sum(features > 0.75)
        has_symptoms = np.sum(symptoms) >= 2
        
        # Require multiple confirming signals
        if risk >= 0.70 and (high_risk_features >= 3 or has_symptoms):
            return int(Action.ORDER_BIOPSY)
        elif risk >= 0.50 or high_risk_features >= 2:
            return int(Action.FOLLOW_UP_6_MONTHS)
        else:
            return int(Action.CLEAR_PATIENT)


class SimpleMLAgent:
    """
    ML-based agent using a simple linear classifier.
    Demonstrates how to integrate machine learning.
    """
    
    def __init__(self):
        # Simple learned weights (in practice, train on data)
        self.weights = {
            'risk_score': 2.5,
            'mean_features': 2.0,
            'max_features': 1.5,
            'symptoms': 1.0,
            'age_normalized': 0.5,
            'family_history': 0.8
        }
        self.bias = -1.2
        
    def __call__(self, obs: Dict[str, Any]) -> int:
        features = np.array(obs['image_features'])
        symptoms = np.array(obs['symptoms'])
        
        # Feature engineering
        score = (
            self.weights['risk_score'] * obs['risk_score'] +
            self.weights['mean_features'] * np.mean(features) +
            self.weights['max_features'] * np.max(features) +
            self.weights['symptoms'] * (np.sum(symptoms) / 5.0) +
            self.weights['age_normalized'] * ((obs['age'] - 18) / 72) +
            self.weights['family_history'] * (1.0 if obs['has_family_history'] else 0.0) +
            self.bias
        )
        
        # Sigmoid activation
        probability = 1 / (1 + np.exp(-score))
        
        # Decision based on probability
        if probability >= 0.70:
            return int(Action.ORDER_BIOPSY)
        elif probability >= 0.40:
            return int(Action.FOLLOW_UP_6_MONTHS)
        else:
            return int(Action.CLEAR_PATIENT)


def compare_strategies():
    """Compare all agent strategies."""
    print("\n" + "="*60)
    print("COMPARING AGENT STRATEGIES")
    print("="*60)
    
    agents = {
        'Conservative': ConservativeAgent(),
        'Balanced': BalancedAgent(),
        'Efficient': EfficientAgent(),
        'Simple ML': SimpleMLAgent()
    }
    
    grader = AgentGrader(verbose=False)
    
    # Test on medium difficulty
    from src.tasks import get_task
    task = get_task('medium', seed=42)
    
    results = {}
    for name, agent in agents.items():
        print(f"\nEvaluating {name} agent...")
        result = grader.evaluate_agent(agent, task, num_episodes=1)
        results[name] = result
        
        print(f"  Score: {result.score:.3f}")
        print(f"  Sensitivity: {result.episode_metrics['sensitivity']:.3f}")
        print(f"  Specificity: {result.episode_metrics['specificity']:.3f}")
        print(f"  FN: {result.episode_metrics['false_negatives']}, "
              f"FP: {result.episode_metrics['false_positives']}")
    
    # Summary comparison
    print("\n" + "="*60)
    print("STRATEGY COMPARISON SUMMARY")
    print("="*60)
    print(f"{'Strategy':<15} {'Score':>8} {'Sens':>8} {'Spec':>8} {'FN':>6} {'FP':>6}")
    print("-"*60)
    
    for name, result in results.items():
        m = result.episode_metrics
        print(f"{name:<15} {result.score:>8.3f} {m['sensitivity']:>8.3f} "
              f"{m['specificity']:>8.3f} {m['false_negatives']:>6} {m['false_positives']:>6}")
    
    print("="*60)
    
    # Key insights
    print("\n📊 Key Insights:")
    print("  - Conservative: High sensitivity, many false positives")
    print("  - Balanced: Good overall performance")
    print("  - Efficient: Fewer false positives, risk of false negatives")
    print("  - ML-based: Learned decision boundary")
    print("\n💡 Choose strategy based on your priorities:")
    print("  - Patient safety → Conservative")
    print("  - Resource efficiency → Efficient")
    print("  - Overall performance → Balanced or ML")
    print()


if __name__ == "__main__":
    compare_strategies()
