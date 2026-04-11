from huggingface_hub import HfApi
import os

token = os.getenv("HF_TOKEN")
repo_id = "time-pass06/cancer_detection"
folder_path = os.path.dirname(os.path.abspath(__file__))

api = HfApi(token=token)

print(f"Ensuring space {repo_id} exists...")
try:
    api.create_repo(
        repo_id=repo_id,
        repo_type="space",
        space_sdk="docker",
        private=False,
        exist_ok=True
    )
    print("Space created or already exists!")
    
    print(f"Pushing folder {folder_path} to {repo_id}...")
    api.upload_folder(
        folder_path=folder_path,
        repo_id=repo_id,
        repo_type="space",
        ignore_patterns=["venv/*", ".git/*", "__pycache__/*", "*.pyc", "*.py[cod]", "push_to_hf*", "check_hf*", "ensure_hf*"]
    )
    print("🚀 Deployment Successful!")
    print(f"URL: https://huggingface.co/spaces/{repo_id}")
except Exception as e:
    print(f"❌ Error: {e}")
