from huggingface_hub import HfApi
import os

token = os.getenv("HF_TOKEN")
api = HfApi(token=token)

try:
    user = api.whoami()
    print(f"Logged in as: {user['name']}")
    print("Available Spaces:")
    spaces = api.list_spaces(author=user['name'])
    for space in spaces:
        print(f" - {space.id}")
except Exception as e:
    print(f"Error: {e}")
