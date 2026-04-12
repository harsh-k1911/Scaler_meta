"""
Inference script for cancer detection using rule-based agent.
Hackathon-compliant with OpenAI client integration.
"""

import os
import json
from typing import Dict, Any, Optional
import numpy as np

# OpenAI client (required for hackathon compliance)
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

from src.models import Action
from src.grader import AgentGrader
from src.tasks import get_task


class InferenceAgent:
    """
    Rule-based agent for cancer detection inference.
    
    Uses threshold-based decision making with feature analysis.
    Optionally integrates with OpenAI for enhanced reasoning (if configured).
    """
    
    def __init__(
        self,
        high_threshold: float = 0.65,
        low_threshold: float = 0.35,
        use_features: bool = True,
        use_openai: bool = False
    ):
        self.high_threshold = high_threshold
        self.low_threshold = low_threshold
        self.use_features = use_features
        self.use_openai = use_openai
        
        self.openai_client = None
        if self.use_openai and OpenAI is not None:
            api_base = os.getenv('API_BASE_URL', 'https://api.openai.com/v1')
            api_key = os.getenv('HF_TOKEN') or os.getenv('OPENAI_API_KEY', 'dummy-key')
            
            if api_key and api_key != 'dummy-key':
                try:
                    self.openai_client = OpenAI(
                        api_key=api_key,
                        base_url=api_base
                    )
                except Exception as e:
                    print(f"Warning: OpenAI client initialization failed: {e}", flush=True)
                    self.openai_client = None
    
    def _get_openai_suggestion(self, observation: Dict[str, Any]) -> Optional[float]:
        if not self.openai_client:
            return None
        
        try:
            model_name = os.getenv('MODEL_NAME', 'gpt-3.5-turbo')
            prompt = f"""Patient cancer risk assessment:
Risk Score: {observation['risk_score']:.3f}
Age: {observation['age']}
Family History: {observation['has_family_history']}

Provide a single number between 0 and 1 representing adjusted risk."""

            response = self.openai_client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=10,
                temperature=0.0
            )
            
            text = response.choices[0].message.content.strip()
            adjustment = float(text)
            return np.clip(adjustment, 0.0, 1.0)
            
        except Exception:
            return None
    
    def __call__(self, observation: Dict[str, Any]) -> int:
        risk_score = observation['risk_score']
        
        if self.use_features:
            image_features = np.array(observation['image_features'])
            mean_feature = np.mean(image_features)
            max_feature = np.max(image_features)
            suspicious_count = np.sum(image_features > 0.7)
            adjusted_risk = risk_score
            
            if max_feature > 0.85 or suspicious_count >= 4:
                adjusted_risk = max(adjusted_risk, 0.7)
            
            if suspicious_count >= 6 and mean_feature > 0.65:
                adjusted_risk = max(adjusted_risk, 0.75)
            
            age = observation['age']
            family_history = observation['has_family_history']
            
            if age > 60 and family_history:
                adjusted_risk += 0.1
            
            symptoms = np.array(observation['symptoms'])
            symptom_count = np.sum(symptoms)
            
            if symptom_count >= 3:
                adjusted_risk += 0.05
            
            if self.use_openai:
                openai_adjustment = self._get_openai_suggestion(observation)
                if openai_adjustment is not None:
                    adjusted_risk = 0.8 * adjusted_risk + 0.2 * openai_adjustment
            
            adjusted_risk = np.clip(adjusted_risk, 0.0, 1.0)
            
        else:
            adjusted_risk = risk_score
        
        if adjusted_risk >= self.high_threshold:
            return int(Action.ORDER_BIOPSY)
        elif adjusted_risk >= self.low_threshold:
            return int(Action.FOLLOW_UP_6_MONTHS)
        else:
            return int(Action.CLEAR_PATIENT)


def run_inference(
    difficulty: str = "medium",
    seed: int = 42,
    verbose: bool = True,
    use_openai: bool = False
) -> Dict[str, Any]:
    if difficulty == "easy":
        agent = InferenceAgent(high_threshold=0.60, low_threshold=0.35, use_openai=use_openai)
    elif difficulty == "medium":
        agent = InferenceAgent(high_threshold=0.55, low_threshold=0.30, use_openai=use_openai)
    else:
        agent = InferenceAgent(high_threshold=0.50, low_threshold=0.25, use_openai=use_openai)
    
    grader = AgentGrader(verbose=verbose)
    task = get_task(difficulty, seed=seed)
    result = grader.evaluate_agent(agent, task, num_episodes=1)
    
    return {
        'difficulty': difficulty,
        'score': result.score,
        'metrics': result.episode_metrics,
        'seed': seed
    }


def main():
    """
    Main inference entry point.
    Runs deterministic evaluation on all difficulty levels.
    """
    print("\n" + "="*70, flush=True)
    print("CANCER DETECTIVE - INFERENCE SCRIPT", flush=True)
    print("="*70, flush=True)
    print("\nRule-based agent with deterministic evaluation (seed=42)", flush=True)
    
    use_openai = bool(os.getenv('API_BASE_URL') or os.getenv('OPENAI_API_KEY'))
    if use_openai:
        print("OpenAI integration: ENABLED", flush=True)
    else:
        print("OpenAI integration: DISABLED (using pure rule-based logic)", flush=True)
    
    results = {}
    total_steps = 0

    for difficulty in ['easy', 'medium', 'hard']:

        # START block
        print(f"[START] task=cancer_detection_{difficulty}", flush=True)

        result = run_inference(
            difficulty=difficulty,
            seed=42,
            verbose=True,
            use_openai=use_openai
        )
        total_steps += 1

        # Clamp score to strictly (0, 1) — 0.0 and 1.0 are NOT allowed
        safe_score = float(np.clip(result['score'], 0.0001, 0.9999))
        results[difficulty] = safe_score

        # STEP block
        print(f"[STEP] step={total_steps} reward={safe_score:.4f}", flush=True)

        # END block
        print(f"[END] task=cancer_detection_{difficulty} score={safe_score:.4f} steps=1", flush=True)

    # Summary
    print("\n" + "="*70, flush=True)
    print("INFERENCE SUMMARY", flush=True)
    print("="*70, flush=True)
    for difficulty, score in results.items():
        print(f"{difficulty.upper():6s}: {score:.4f}", flush=True)
    
    avg_score = sum(results.values()) / len(results)
    print(f"\nAverage Score: {avg_score:.4f}", flush=True)
    print(f"Seed: 42 (deterministic)", flush=True)
    print("="*70 + "\n", flush=True)
    
    output = {
        'results': results,
        'average_score': avg_score,
        'seed': 42,
        'deterministic': True,
        'openai_enabled': use_openai
    }
    
    with open('inference_results.json', 'w') as f:
        json.dump(output, f, indent=2)
    
    print("Results saved to: inference_results.json", flush=True)


if __name__ == "__main__":
    main()