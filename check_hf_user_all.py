from huggingface_hub import HfApi
import os

token = os.getenv("HF_TOKEN")
api = HfApi(token=token)

try:
    user = api.whoami()
    print(f"Logged in as: {user['name']}")
    
    print("Available Models:")
    models = api.list_models(author=user['name'])
    for model in models:
        print(f" - {model.id}")
        
    print("Available Datasets:")
    datasets = api.list_datasets(author=user['name'])
    for dataset in datasets:
        print(f" - {dataset.id}")
        
    print("Available Spaces:")
    spaces = api.list_spaces(author=user['name'])
    for space in spaces:
        print(f" - {space.id}")
        
except Exception as e:
    print(f"Error: {e}")
