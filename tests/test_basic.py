"""
Quick test script to validate environment setup.
"""

from src.environment import CancerDetectionEnv
from src.simulator import PatientSimulator
from src.tasks import get_task
from src.grader import AgentGrader
from src.models import Action


def test_simulator():
    """Test patient simulator."""
    print("Testing patient simulator...")
    sim = PatientSimulator(difficulty='medium', random_seed=42)
    patient = sim.generate_patient()
    assert patient.risk_score >= 0.0 and patient.risk_score <= 1.0
    assert len(patient.image_features) == 10
    assert len(patient.symptoms) == 5
    print("✓ Simulator OK")


def test_environment():
    """Test environment."""
    print("Testing environment...")
    env = CancerDetectionEnv(difficulty='medium', max_patients=5, random_seed=42)
    obs = env.reset()
    assert 'patient_id' in obs
    assert 'risk_score' in obs
    
    obs, reward, done, info = env.step(Action.ORDER_BIOPSY)
    assert isinstance(reward, (int, float))
    print("✓ Environment OK")


def test_tasks():
    """Test task loading."""
    print("Testing tasks...")
    for difficulty in ['easy', 'medium', 'hard']:
        task = get_task(difficulty, seed=42)
        env = task.env_factory()
        assert env.difficulty == difficulty
    print("✓ Tasks OK")


def test_grader():
    """Test grader."""
    print("Testing grader...")
    
    def dummy_agent(obs):
        return 0 if obs['risk_score'] > 0.5 else 2
    
    grader = AgentGrader(verbose=False)
    task = get_task('easy', seed=42)
    result = grader.evaluate_agent(dummy_agent, task, num_episodes=1)
    assert result.score >= 0.0 and result.score <= 1.0
    print("✓ Grader OK")


def main():
    """Run all tests."""
    print("\n" + "="*50)
    print("RUNNING VALIDATION TESTS")
    print("="*50 + "\n")
    
    test_simulator()
    test_environment()
    test_tasks()
    test_grader()
    
    print("\n" + "="*50)
    print("ALL TESTS PASSED ✓")
    print("="*50 + "\n")


if __name__ == "__main__":
    main()
