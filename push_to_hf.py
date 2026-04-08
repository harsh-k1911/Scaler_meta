
from huggingface_hub import HfApi
import os

repo_id = "time-pass06/scaler"
token = os.getenv("HF_TOKEN")
folder_path = "/Users/harsh/Desktop/Scaler/cancer-detective"

api = HfApi(token=token)

print(f"Pushing folder {folder_path} to {repo_id}...")
try:
    api.upload_folder(
        folder_path=folder_path,
        repo_id=repo_id,
        repo_type="space",
        ignore_patterns=["venv/*", ".git/*", "__pycache__/*", "*.pyc"]
    )
    print("Push successful!")
except Exception as e:
    print(f"Error: {e}")
