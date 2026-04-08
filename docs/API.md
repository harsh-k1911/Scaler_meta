# Environment API Documentation

## Overview

The Early Cancer Detective environment follows the OpenEnv specification and provides a standardized interface for agent interaction.

## Core Classes

### CancerDetectionEnv

Main environment class implementing the OpenEnv interface.

**Constructor:**
```python
CancerDetectionEnv(
    difficulty: str = "medium",
    max_patients: int = 100,
    cancer_prevalence: float = 0.15,
    random_seed: Optional[int] = None
)
```

**Methods:**

#### `reset() -> Dict[str, Any]`
Reset the environment and return the first patient observation.

**Returns:** Observation dictionary with patient data

**Example:**
```python
env = CancerDetectionEnv(difficulty='medium')
obs = env.reset()
# obs = {
#     'patient_id': 'P000001',
#     'risk_score': 0.567,
#     'image_features': [0.45, 0.67, ...],
#     'symptoms': [1, 0, 1, 0, 0],
#     'age': 58,
#     'has_family_history': True
# }
```

#### `step(action: int) -> Tuple[Dict, float, bool, Dict]`
Execute an action and transition to the next state.

**Parameters:**
- `action`: Integer action (0=BIOPSY, 1=FOLLOW_UP, 2=CLEAR)

**Returns:**
- `observation`: Next patient observation (or empty dict if done)
- `reward`: Numerical reward for the action taken
- `done`: Boolean indicating if episode is complete
- `info`: Dictionary with additional information

**Example:**
```python
obs, reward, done, info = env.step(0)  # Order biopsy
print(f"Reward: {reward}")
print(f"Outcome: {info['outcome']}")
```

#### `state() -> Dict[str, Any]`
Return current environment state for debugging/monitoring.

**Returns:** State dictionary

---

## Data Models

### PatientRecord

Complete patient record with ground truth (used internally).

**Fields:**
- `patient_id: str`
- `risk_score: float` (0-1)
- `image_features: NDArray[10]` (float32)
- `symptoms: NDArray[5]` (int32)
- `age: int` (18-90)
- `has_family_history: bool`
- `ground_truth_cancer: bool`
- `cancer_stage: Optional[int]` (0=early, 1=late)

### Action

Enum defining available actions:

```python
class Action(IntEnum):
    ORDER_BIOPSY = 0
    FOLLOW_UP_6_MONTHS = 1
    CLEAR_PATIENT = 2
```

### EpisodeMetrics

Tracks performance metrics during an episode:

**Fields:**
- `total_patients: int`
- `true_positives: int`
- `false_positives: int`
- `true_negatives: int`
- `false_negatives: int`
- `early_detections: int`
- `late_detections: int`
- `total_reward: float`

**Methods:**
- `get_accuracy() -> float`
- `get_sensitivity() -> float`
- `get_specificity() -> float`
- `get_precision() -> float`

---

## Patient Simulator

### PatientSimulator

Generates synthetic patient data with realistic feature distributions.

**Constructor:**
```python
PatientSimulator(
    difficulty: str = "medium",
    cancer_prevalence: float = 0.15,
    random_seed: Optional[int] = None
)
```

**Methods:**

#### `generate_patient(force_cancer: Optional[bool] = None) -> PatientRecord`
Generate a single patient with all features and ground truth.

**Parameters:**
- `force_cancer`: If set, force cancer status (for testing)

**Returns:** Complete PatientRecord

---

## Tasks

### Task

Encapsulates a task with environment factory and evaluation logic.

**Fields:**
- `name: str`
- `description: str`
- `difficulty: str`
- `env_factory: Callable[[], CancerDetectionEnv]`
- `evaluation_fn: Callable[[Dict], float]`

### Task Factory Functions

```python
get_task(difficulty: str, seed: int = 42) -> Task
```

Available tasks:
- `'easy'`: Clear separation, expected score >0.90
- `'medium'`: Moderate overlap, expected score 0.70-0.85
- `'hard'`: Noisy data, expected score 0.60-0.75

---

## Agent Grader

### AgentGrader

Evaluates agent performance with comprehensive metrics.

**Constructor:**
```python
AgentGrader(verbose: bool = True)
```

**Methods:**

#### `evaluate_agent(agent_fn, task, num_episodes=1) -> EvaluationResult`
Evaluate agent on a single task.

**Parameters:**
- `agent_fn`: Function taking observation dict, returning action int
- `task`: Task instance to evaluate on
- `num_episodes`: Number of episodes to average

**Returns:** EvaluationResult with score and metrics

#### `evaluate_all_tasks(agent_fn, seed=42, num_episodes=1) -> Dict`
Evaluate agent across all difficulty levels.

**Returns:** Dictionary mapping difficulty to EvaluationResult

---

## Example Workflows

### Custom Agent Development

```python
from src.environment import CancerDetectionEnv
from src.models import Action

def my_agent(obs):
    # Your logic here
    if obs['risk_score'] > 0.7:
        return Action.ORDER_BIOPSY
    elif obs['risk_score'] > 0.4:
        return Action.FOLLOW_UP_6_MONTHS
    else:
        return Action.CLEAR_PATIENT

# Test locally
env = CancerDetectionEnv(difficulty='easy', random_seed=42)
obs = env.reset()

for _ in range(100):
    action = my_agent(obs)
    obs, reward, done, info = env.step(action)
    if done:
        print(info['episode_metrics'])
        break
```

### Evaluation Pipeline

```python
from src.grader import AgentGrader
from src.tasks import get_task

grader = AgentGrader(verbose=True)

# Single difficulty
task = get_task('medium')
result = grader.evaluate_agent(my_agent, task)

# All difficulties
results = grader.evaluate_all_tasks(my_agent, num_episodes=5)

# Export results
import json
with open('results.json', 'w') as f:
    json.dump({k: v.to_dict() for k, v in results.items()}, f, indent=2)
```
