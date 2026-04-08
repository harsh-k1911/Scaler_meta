#!/usr/bin/env python3
"""
Hackathon Compliance Validation Script
Validates all requirements are met.
"""

import os
import sys
import json
from pathlib import Path

print("="*70)
print("HACKATHON COMPLIANCE VALIDATION")
print("="*70)
print()

# Track validation results
checks = []

def check(name, condition, details=""):
    """Record a validation check."""
    status = "✅ PASS" if condition else "❌ FAIL"
    checks.append((name, condition))
    print(f"{status} | {name}")
    if details:
        print(f"        {details}")
    return condition

# 1. Check file structure
print("1. FILE STRUCTURE")
print("-" * 70)
required_files = {
    'app.py': 'FastAPI server',
    'inference.py': 'Inference script',
    'openenv.yaml': 'OpenEnv specification',
    'Dockerfile': 'Docker configuration',
    'requirements.txt': 'Dependencies',
    'README.md': 'Documentation',
    'src/environment.py': 'Environment implementation'
}

for file, desc in required_files.items():
    exists = Path(file).exists()
    check(f"{file}", exists, desc)

print()

# 2. Check inference.py
print("2. INFERENCE SCRIPT")
print("-" * 70)

inference_exists = Path('inference.py').exists()
if inference_exists:
    with open('inference.py', 'r') as f:
        content = f.read()
    
    check("Has OpenAI import", 'from openai import OpenAI' in content or 'import openai' in content)
    check("Reads API_BASE_URL", 'API_BASE_URL' in content)
    check("Reads MODEL_NAME", 'MODEL_NAME' in content)
    check("Reads HF_TOKEN", 'HF_TOKEN' in content)
    check("Has main() function", 'def main():' in content)
    check("Deterministic (seed)", 'seed' in content.lower())

print()

# 3. Check app.py (FastAPI)
print("3. FASTAPI SERVER")
print("-" * 70)

app_exists = Path('app.py').exists()
if app_exists:
    with open('app.py', 'r') as f:
        content = f.read()
    
    check("Has FastAPI import", 'from fastapi import FastAPI' in content)
    check("Has /health endpoint", '@app.get("/health")' in content or '@app.get(\'/health\')' in content)
    check("Has /reset endpoint", '@app.get("/reset")' in content or '@app.get(\'/reset\')' in content)
    check("Has /step endpoint", '@app.post("/step")' in content or '@app.post(\'/step\')' in content)
    check("Imports environment", 'from src.environment import' in content)

print()

# 4. Check Dockerfile
print("4. DOCKERFILE")
print("-" * 70)

dockerfile_exists = Path('Dockerfile').exists()
if dockerfile_exists:
    with open('Dockerfile', 'r') as f:
        content = f.read()
    
    check("Has uvicorn CMD", 'uvicorn' in content and 'CMD' in content)
    check("Exposes port 8000", 'EXPOSE 8000' in content or '8000' in content)
    check("Sets PYTHONPATH", 'PYTHONPATH' in content)

print()

# 5. Check requirements.txt
print("5. DEPENDENCIES")
print("-" * 70)

req_exists = Path('requirements.txt').exists()
if req_exists:
    with open('requirements.txt', 'r') as f:
        content = f.read().lower()
    
    check("Has fastapi", 'fastapi' in content)
    check("Has uvicorn", 'uvicorn' in content)
    check("Has openai", 'openai' in content)
    check("Has numpy", 'numpy' in content)

print()

# 6. Check OpenEnv compliance
print("6. OPENENV COMPLIANCE")
print("-" * 70)

env_exists = Path('src/environment.py').exists()
if env_exists:
    with open('src/environment.py', 'r') as f:
        content = f.read()
    
    check("Has reset() method", 'def reset(' in content)
    check("Has step() method", 'def step(' in content)
    check("Has state() method", 'def state(' in content)

yaml_exists = Path('openenv.yaml').exists()
if yaml_exists:
    with open('openenv.yaml', 'r') as f:
        content = f.read()
    
    check("Has observation_space", 'observation_space' in content)
    check("Has action_space", 'action_space' in content)

print()

# 7. Test imports
print("7. IMPORT TESTS")
print("-" * 70)

try:
    from src.environment import CancerDetectionEnv
    check("Can import CancerDetectionEnv", True)
except Exception as e:
    check("Can import CancerDetectionEnv", False, str(e))

try:
    from src.tasks import get_task
    check("Can import get_task", True)
except Exception as e:
    check("Can import get_task", False, str(e))

try:
    import app
    check("Can import app", True)
except Exception as e:
    check("Can import app", False, str(e))

print()

# 8. Test tasks
print("8. TASK VALIDATION")
print("-" * 70)

try:
    from src.tasks import get_task
    
    for difficulty in ['easy', 'medium', 'hard']:
        task = get_task(difficulty, seed=42)
        check(f"Task '{difficulty}' exists", True)
except Exception as e:
    check("Task loading", False, str(e))

print()

# Summary
print("="*70)
print("VALIDATION SUMMARY")
print("="*70)

passed = sum(1 for _, result in checks if result)
total = len(checks)
percentage = (passed / total * 100) if total > 0 else 0

print(f"Passed: {passed}/{total} ({percentage:.1f}%)")
print()

if passed == total:
    print("🎉 ALL CHECKS PASSED - HACKATHON READY!")
    sys.exit(0)
else:
    print("⚠️  SOME CHECKS FAILED - REVIEW ABOVE")
    sys.exit(1)
