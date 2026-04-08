from huggingface_hub import HfApi
import os

token = os.getenv("HF_TOKEN")
repo_id = "time-pass06/scaler"
api = HfApi(token=token)

try:
    print(f"Attempting to create space {repo_id}...")
    api.create_repo(
        repo_id=repo_id,
        repo_type="space",
        space_sdk="docker",
        private=False
    )
    print("Space created successfully!")
except Exception as e:
    if "already exists" in str(e).lower():
        print("Space already exists.")
    else:
        print(f"Error creating space: {e}")
