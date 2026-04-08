#!/bin/bash
# Final verification script

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║        FINAL VERIFICATION - Cancer Detective                ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

PYTHONPATH=/Users/harsh/Desktop/Scaler/cancer-detective

# Test 1: Imports
echo "Test 1: Checking all imports..."
python3 -c "
from src.environment import CancerDetectionEnv
from src.simulator import PatientSimulator
from src.models import Action, PatientRecord, EpisodeMetrics
from src.tasks import get_task, TASKS
from src.grader import AgentGrader, grade_agent
print('✓ All imports successful')
" || exit 1

# Test 2: Environment creation
echo ""
echo "Test 2: Creating environment..."
python3 -c "
from src.environment import CancerDetectionEnv
env = CancerDetectionEnv(difficulty='medium', max_patients=10, random_seed=42)
obs = env.reset()
assert 'patient_id' in obs
assert 'risk_score' in obs
print('✓ Environment created and reset')
" || exit 1

# Test 3: Single episode
echo ""
echo "Test 3: Running single episode..."
python3 -c "
from src.environment import CancerDetectionEnv
env = CancerDetectionEnv(difficulty='easy', max_patients=5, random_seed=42)
obs = env.reset()
done = False
while not done:
    action = 0 if obs['risk_score'] > 0.6 else 2
    obs, reward, done, info = env.step(action)
print('✓ Episode completed successfully')
" || exit 1

# Test 4: All tasks load
echo ""
echo "Test 4: Loading all task difficulties..."
python3 -c "
from src.tasks import get_task
for diff in ['easy', 'medium', 'hard']:
    task = get_task(diff, seed=42)
    env = task.env_factory()
    assert env.difficulty == diff
print('✓ All 3 tasks load correctly')
" || exit 1

# Test 5: Grader works
echo ""
echo "Test 5: Testing grader..."
python3 -c "
from src.grader import grade_agent
from src.tasks import get_task

def simple_agent(obs):
    return 0 if obs['risk_score'] > 0.5 else 2

score = grade_agent(simple_agent, difficulty='easy', seed=42, num_episodes=1, verbose=False)
assert 0.0 <= score <= 1.0
print(f'✓ Grader works (score: {score:.3f})')
" || exit 1

# Test 6: Baseline agent
echo ""
echo "Test 6: Running baseline agent (quick test)..."
python3 -c "
import sys
sys.path.insert(0, '.')
from baseline import BaselineAgent
from src.tasks import get_task
from src.grader import AgentGrader

agent = BaselineAgent()
task = get_task('easy', seed=42)
grader = AgentGrader(verbose=False)
result = grader.evaluate_agent(agent, task, num_episodes=1)
print(f'✓ Baseline agent works (score: {result.score:.3f})')
" || exit 1

# Test 7: Example agents
echo ""
echo "Test 7: Testing example agents..."
PYTHONPATH=. python3 -c "
import sys
sys.path.insert(0, 'examples')
from strategy_comparison import BalancedAgent
from src.tasks import get_task
from src.grader import AgentGrader

agent = BalancedAgent()
task = get_task('medium', seed=42)
grader = AgentGrader(verbose=False)
result = grader.evaluate_agent(agent, task, num_episodes=1)
print(f'✓ Example agents work (score: {result.score:.3f})')
" || exit 1

echo ""
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║              ✅ ALL VERIFICATIONS PASSED                     ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "The Cancer Detective environment is fully functional and ready to use!"
echo ""
