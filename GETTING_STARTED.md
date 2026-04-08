# 🚀 Getting Started with Cancer Detective

## Welcome! 

This guide will help you get up and running with the Early Cancer Detective environment in 5 minutes.

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- (Optional) Docker for containerized deployment

## Installation

### Method 1: Quick Install (Recommended)

```bash
# Navigate to the project directory
cd cancer-detective

# Install dependencies
pip install -r requirements.txt

# Verify installation
PYTHONPATH=. python3 tests/test_basic.py
```

### Method 2: Development Install

```bash
# Install in development mode
pip install -e .
```

### Method 3: Docker

```bash
# Build the Docker image
docker build -t cancer-detective .

# Run the baseline agent
docker run cancer-detective
```

## First Steps

### 1. Run the Baseline Agent

See how the rule-based baseline performs across all difficulty levels:

```bash
python3 baseline.py
```

**Expected output:**
- Easy task: Score 1.000 (perfect sensitivity)
- Medium task: Score 0.649
- Hard task: Score 0.605

### 2. Try the Examples

**Custom Agent:**
```bash
python3 examples/custom_agent.py
```

**Compare Strategies:**
```bash
python3 examples/strategy_comparison.py
```

This shows 4 different agent strategies:
- Conservative (prioritize sensitivity)
- Balanced (optimize overall)
- Efficient (minimize false positives)
- ML-based (learned weights)

### 3. Create Your Own Agent

Edit `examples/custom_agent.py` or create a new file:

```python
from src.grader import grade_agent

def my_agent(observation):
    """Your custom logic here."""
    risk = observation['risk_score']
    
    # Simple threshold strategy
    if risk >= 0.7:
        return 0  # ORDER_BIOPSY
    elif risk >= 0.4:
        return 1  # FOLLOW_UP_6_MONTHS
    else:
        return 2  # CLEAR_PATIENT

# Evaluate your agent
score = grade_agent(my_agent, difficulty='medium', verbose=True)
print(f"Your score: {score:.3f}")
```

## Understanding the Environment

### Observation Space

Each patient observation contains:

```python
{
    'patient_id': 'P000001',
    'risk_score': 0.567,              # 0-1 computed risk
    'image_features': [0.45, ...],    # 10D imaging vector
    'symptoms': [1, 0, 1, 0, 0],      # 5 binary symptoms
    'age': 58,                         # 18-90 years
    'has_family_history': True         # Boolean
}
```

### Actions

You must choose one action per patient:

- **0 (ORDER_BIOPSY)**: High suspicion, immediate diagnosis
- **1 (FOLLOW_UP_6_MONTHS)**: Uncertain, monitor with imaging
- **2 (CLEAR_PATIENT)**: Low risk, no action needed

### Rewards

The reward system reflects medical priorities:

- **+500**: Detected early-stage cancer ✅
- **+300**: Detected late-stage cancer
- **-1000**: Missed cancer (false negative) ⚠️ CRITICAL
- **-50**: Unnecessary biopsy (false positive)
- **-200**: Cancer case sent to follow-up (risky delay)
- **+50**: Appropriate follow-up decision
- **+10**: Correctly cleared healthy patient

## Basic Usage Pattern

```python
from src.environment import CancerDetectionEnv

# Create environment
env = CancerDetectionEnv(
    difficulty='medium',
    max_patients=100,
    random_seed=42
)

# Reset to get first patient
obs = env.reset()

# Agent loop
done = False
total_reward = 0

while not done:
    # Your agent makes decision
    action = my_agent(obs)
    
    # Step environment
    obs, reward, done, info = env.step(action)
    total_reward += reward
    
    if done:
        # Episode complete
        print(f"Final metrics: {info['episode_metrics']}")
        print(f"Total reward: {total_reward}")
```

## Evaluation

### Quick Evaluation

```python
from src.grader import grade_agent

score = grade_agent(
    agent_fn=my_agent,
    difficulty='medium',
    num_episodes=1,
    verbose=True
)
```

### Comprehensive Evaluation

```python
from src.grader import AgentGrader

grader = AgentGrader(verbose=True)

# Evaluate across all difficulties
results = grader.evaluate_all_tasks(
    agent_fn=my_agent,
    seed=42,
    num_episodes=3  # Average over 3 episodes
)

# Access results
for difficulty, result in results.items():
    print(f"{difficulty}: {result.score:.3f}")
    print(f"  Sensitivity: {result.episode_metrics['sensitivity']:.3f}")
    print(f"  Specificity: {result.episode_metrics['specificity']:.3f}")
```

## Tips for Success

### 🎯 Prioritize Sensitivity
Missing cancer (false negatives) has the highest penalty. Most successful agents maintain >95% sensitivity.

### 🔍 Use Multiple Signals
Don't rely only on risk_score. Combine:
- Image features (especially max values)
- Symptom count
- Age and family history

### ⚖️ Balance Strategies
- **Conservative**: Low thresholds, high sensitivity, many FPs
- **Efficient**: High thresholds, fewer FPs, risk of FNs
- **Balanced**: Optimize weighted combination

### 📊 Monitor Metrics
Track all metrics:
- Sensitivity (don't miss cancer)
- Specificity (don't over-test)
- Early detection rate (catch it early)

## Common Issues

### ModuleNotFoundError

```bash
# Set PYTHONPATH
export PYTHONPATH=/path/to/cancer-detective
# Or
PYTHONPATH=. python3 your_script.py
```

### Import Errors

Make sure you're in the correct directory and dependencies are installed:

```bash
pip install -r requirements.txt
```

### Docker Build Fails

Check Docker is running and you have sufficient disk space:

```bash
docker system prune  # Clean up if needed
docker build -t cancer-detective .
```

## Next Steps

1. **Read the documentation**:
   - `README.md` - Main documentation
   - `docs/API.md` - API reference
   - `docs/MEDICAL_BACKGROUND.md` - Medical context

2. **Experiment with strategies**:
   - Try different threshold combinations
   - Implement feature weighting
   - Test ensemble methods

3. **Improve the baseline**:
   - Can you beat the baseline score?
   - Can you maintain 100% sensitivity with better specificity?

4. **Deploy your agent**:
   - Follow `docs/DEPLOYMENT.md` for HF Spaces deployment
   - Share your results!

## Getting Help

- Check `docs/API.md` for detailed API documentation
- Review examples in `examples/` directory
- Read medical background in `docs/MEDICAL_BACKGROUND.md`

## License

MIT License - See LICENSE file

---

**Happy Building! 🏥🤖**

Built with ❤️ for advancing AI in healthcare research
