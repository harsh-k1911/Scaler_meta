"""
Agent grader for evaluating performance on cancer detection tasks.
Tracks metrics and produces normalized scores.
"""

from typing import Dict, Any, List, Callable, Optional
import json
from dataclasses import dataclass, asdict

from .environment import CancerDetectionEnv
from .tasks import Task, get_task


@dataclass
class EvaluationResult:
    """Results from agent evaluation on a task."""
    task_name: str
    difficulty: str
    score: float  # 0.0 to 1.0
    episode_metrics: Dict[str, Any]
    detailed_info: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)
    
    def print_summary(self) -> None:
        """Print human-readable summary."""
        print(f"\n{'='*60}")
        print(f"Task: {self.task_name.upper()} (Difficulty: {self.difficulty})")
        print(f"{'='*60}")
        print(f"Final Score: {self.score:.3f}")
        print(f"\nPerformance Metrics:")
        print(f"  Accuracy:    {self.episode_metrics['accuracy']:.3f}")
        print(f"  Sensitivity: {self.episode_metrics['sensitivity']:.3f} (recall)")
        print(f"  Specificity: {self.episode_metrics['specificity']:.3f}")
        print(f"  Precision:   {self.episode_metrics['precision']:.3f}")
        print(f"\nConfusion Matrix:")
        print(f"  True Positives:  {self.episode_metrics['true_positives']}")
        print(f"  False Positives: {self.episode_metrics['false_positives']}")
        print(f"  True Negatives:  {self.episode_metrics['true_negatives']}")
        print(f"  False Negatives: {self.episode_metrics['false_negatives']}")
        print(f"\nDetection Breakdown:")
        print(f"  Early Detections: {self.episode_metrics['early_detections']}")
        print(f"  Late Detections:  {self.episode_metrics['late_detections']}")
        print(f"  Total Reward:     {self.episode_metrics['total_reward']:.1f}")
        print(f"{'='*60}\n")


class AgentGrader:
    """
    Grades agent performance on cancer detection tasks.
    
    Evaluates agents across difficulty levels and tracks comprehensive metrics.
    """
    
    def __init__(self, verbose: bool = True):
        """
        Initialize grader.
        
        Args:
            verbose: Whether to print progress during evaluation
        """
        self.verbose = verbose
    
    def evaluate_agent(
        self,
        agent_fn: Callable[[Dict[str, Any]], int],
        task: Task,
        num_episodes: int = 1
    ) -> EvaluationResult:
        """
        Evaluate agent on a single task.
        
        Args:
            agent_fn: Function that takes observation and returns action (0, 1, or 2)
            task: Task to evaluate on
            num_episodes: Number of episodes to average over
            
        Returns:
            EvaluationResult with metrics and score
        """
        if self.verbose:
            print(f"\nEvaluating on {task.name} task ({task.difficulty} difficulty)...")
        
        all_metrics = []
        total_rewards = []
        
        for episode in range(num_episodes):
            if self.verbose and num_episodes > 1:
                print(f"  Episode {episode + 1}/{num_episodes}...")
            
            # Create fresh environment
            env = task.env_factory()
            
            # Run episode
            obs = env.reset()
            done = False
            episode_reward = 0.0
            
            while not done:
                # Agent makes decision
                action = agent_fn(obs)
                
                # Step environment
                obs, reward, done, info = env.step(action)
                episode_reward += reward
            
            # Collect metrics
            metrics = info['episode_metrics']
            metrics['total_reward'] = episode_reward
            all_metrics.append(metrics)
            total_rewards.append(episode_reward)
        
        # Average metrics across episodes
        avg_metrics = self._average_metrics(all_metrics)
        
        # Compute score using task-specific evaluation
        score = task.evaluation_fn(avg_metrics)
        
        # Prepare detailed info
        detailed_info = {
            'num_episodes': num_episodes,
            'avg_reward': sum(total_rewards) / len(total_rewards),
            'reward_std': float(self._std(total_rewards)) if len(total_rewards) > 1 else 0.0,
            'task_description': task.description
        }
        
        result = EvaluationResult(
            task_name=task.name,
            difficulty=task.difficulty,
            score=score,
            episode_metrics=avg_metrics,
            detailed_info=detailed_info
        )
        
        if self.verbose:
            result.print_summary()
        
        return result
    
    def evaluate_all_tasks(
        self,
        agent_fn: Callable[[Dict[str, Any]], int],
        seed: int = 42,
        num_episodes: int = 1
    ) -> Dict[str, EvaluationResult]:
        """
        Evaluate agent on all difficulty levels.
        
        Args:
            agent_fn: Function that takes observation and returns action
            seed: Random seed for reproducibility
            num_episodes: Number of episodes per task
            
        Returns:
            Dictionary mapping task name to EvaluationResult
        """
        results = {}
        
        for difficulty in ['easy', 'medium', 'hard']:
            task = get_task(difficulty, seed=seed)
            result = self.evaluate_agent(agent_fn, task, num_episodes)
            results[difficulty] = result
        
        # Print overall summary
        if self.verbose:
            self._print_overall_summary(results)
        
        return results
    
    def _average_metrics(self, metrics_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Average metrics across multiple episodes."""
        if len(metrics_list) == 1:
            return metrics_list[0]
        
        # Sum integer metrics
        avg = {
            'total_patients': 0,
            'true_positives': 0,
            'false_positives': 0,
            'true_negatives': 0,
            'false_negatives': 0,
            'early_detections': 0,
            'late_detections': 0,
            'total_reward': 0.0
        }
        
        for m in metrics_list:
            for key in avg.keys():
                avg[key] += m[key]
        
        # Average counts
        n = len(metrics_list)
        for key in list(avg.keys()):
            if key != 'total_reward':
                avg[key] = int(avg[key] / n)
            else:
                avg[key] = avg[key] / n
        
        # Recompute derived metrics
        total = avg['total_patients']
        if total > 0:
            correct = avg['true_positives'] + avg['true_negatives']
            avg['accuracy'] = correct / total
        else:
            avg['accuracy'] = 0.0
        
        positives = avg['true_positives'] + avg['false_negatives']
        avg['sensitivity'] = avg['true_positives'] / positives if positives > 0 else 0.0
        
        negatives = avg['true_negatives'] + avg['false_positives']
        avg['specificity'] = avg['true_negatives'] / negatives if negatives > 0 else 0.0
        
        predicted_positive = avg['true_positives'] + avg['false_positives']
        avg['precision'] = avg['true_positives'] / predicted_positive if predicted_positive > 0 else 0.0
        
        return avg
    
    def _std(self, values: List[float]) -> float:
        """Compute standard deviation."""
        if len(values) <= 1:
            return 0.0
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / (len(values) - 1)
        return variance ** 0.5
    
    def _print_overall_summary(self, results: Dict[str, EvaluationResult]) -> None:
        """Print summary across all tasks."""
        print("\n" + "="*60)
        print("OVERALL PERFORMANCE SUMMARY")
        print("="*60)
        
        for difficulty in ['easy', 'medium', 'hard']:
            if difficulty in results:
                r = results[difficulty]
                print(f"\n{difficulty.upper():6s}: Score = {r.score:.3f} | "
                      f"Sensitivity = {r.episode_metrics['sensitivity']:.3f} | "
                      f"Specificity = {r.episode_metrics['specificity']:.3f}")
        
        # Compute average score
        avg_score = sum(r.score for r in results.values()) / len(results)
        print(f"\nAverage Score: {avg_score:.3f}")
        print("="*60 + "\n")


def grade_agent(
    agent_fn: Callable[[Dict[str, Any]], int],
    difficulty: str = "medium",
    seed: int = 42,
    num_episodes: int = 1,
    verbose: bool = True
) -> float:
    """
    Convenience function to grade an agent.
    
    Args:
        agent_fn: Function that takes observation and returns action
        difficulty: Task difficulty ('easy', 'medium', 'hard')
        seed: Random seed
        num_episodes: Number of episodes to average
        verbose: Print detailed output
        
    Returns:
        Normalized score (0.0 to 1.0)
    """
    grader = AgentGrader(verbose=verbose)
    task = get_task(difficulty, seed=seed)
    result = grader.evaluate_agent(agent_fn, task, num_episodes)
    return result.score
