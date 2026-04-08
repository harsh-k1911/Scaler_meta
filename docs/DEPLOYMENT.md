# Hugging Face Spaces Deployment Guide

## Quick Deploy to HF Spaces

### Option 1: Web UI

1. Go to [Hugging Face Spaces](https://huggingface.co/spaces)
2. Click "Create new Space"
3. Configure:
   - **Name**: `cancer-detective`
   - **License**: MIT
   - **SDK**: Docker
   - **Hardware**: CPU Basic (free tier works fine)
4. Clone the space repository
5. Copy all files from this project
6. Push to the space repository

### Option 2: CLI

```bash
# Install Hugging Face CLI
pip install huggingface_hub

# Login
huggingface-cli login

# Create space
huggingface-cli repo create cancer-detective --type space --space_sdk docker

# Clone and push
git clone https://huggingface.co/spaces/YOUR_USERNAME/cancer-detective
cd cancer-detective
cp -r /path/to/cancer-detective/* .
git add .
git commit -m "Initial commit"
git push
```

## Space Configuration

Create `README.md` in the Space with frontmatter:

```yaml
---
title: Early Cancer Detective
emoji: 🏥
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---
```

## Custom App Interface (Optional)

To add a web interface, create `app.py`:

```python
import gradio as gr
from baseline import BaselineAgent
from src.environment import CancerDetectionEnv
from src.models import Action
import numpy as np

def evaluate_patient(risk_score, age, family_history, features_str):
    """Evaluate a single patient with baseline agent."""
    
    # Parse features
    features = [float(x.strip()) for x in features_str.split(',')]
    if len(features) != 10:
        return "Error: Need exactly 10 image features"
    
    # Create observation
    obs = {
        'patient_id': 'DEMO',
        'risk_score': risk_score,
        'image_features': features,
        'symptoms': [0, 0, 0, 0, 0],
        'age': age,
        'has_family_history': family_history
    }
    
    # Run baseline agent
    agent = BaselineAgent()
    action = agent(obs)
    
    action_names = {
        0: "🔴 ORDER BIOPSY (High Risk)",
        1: "🟡 FOLLOW-UP IN 6 MONTHS (Medium Risk)",
        2: "🟢 CLEAR PATIENT (Low Risk)"
    }
    
    return action_names[action]

# Create Gradio interface
demo = gr.Interface(
    fn=evaluate_patient,
    inputs=[
        gr.Slider(0, 1, value=0.5, label="Risk Score"),
        gr.Slider(18, 90, value=50, step=1, label="Age"),
        gr.Checkbox(label="Family History"),
        gr.Textbox(
            value="0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5",
            label="Image Features (10 comma-separated values 0-1)"
        )
    ],
    outputs=gr.Textbox(label="Recommendation"),
    title="🏥 Early Cancer Detective Demo",
    description="AI-powered cancer detection decision support system (Research Demo)"
)

if __name__ == "__main__":
    demo.launch(server_port=7860)
```

Update `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir gradio

COPY . .

ENV PYTHONPATH=/app

EXPOSE 7860

CMD ["python", "app.py"]
```

## Local Docker Testing

```bash
# Build
docker build -t cancer-detective .

# Run baseline
docker run cancer-detective

# Run with app interface
docker run -p 7860:7860 cancer-detective python app.py

# Access at http://localhost:7860
```

## Environment Variables

You can configure via environment variables:

```bash
docker run -e DIFFICULTY=hard -e MAX_PATIENTS=200 cancer-detective
```

Update baseline.py to read from env:

```python
import os

difficulty = os.getenv('DIFFICULTY', 'medium')
max_patients = int(os.getenv('MAX_PATIENTS', '100'))
```

## Monitoring and Logs

View logs in HF Spaces:
1. Go to your Space
2. Click "Logs" tab
3. Monitor performance and errors

## Troubleshooting

**Build fails:**
- Check Dockerfile syntax
- Verify all requirements are in requirements.txt
- Check Python version compatibility

**App doesn't start:**
- Verify app.py exists and launches correctly
- Check port 7860 is exposed
- Review startup logs

**Out of memory:**
- Reduce max_patients
- Use lighter numpy operations
- Request upgraded hardware tier

## Resources

- [HF Spaces Documentation](https://huggingface.co/docs/hub/spaces)
- [Docker SDK Guide](https://huggingface.co/docs/hub/spaces-sdks-docker)
- [Gradio Documentation](https://gradio.app/docs)
