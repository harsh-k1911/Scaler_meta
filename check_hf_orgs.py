from huggingface_hub import HfApi
import os

token = os.getenv("HF_TOKEN")
api = HfApi(token=token)

try:
    user = api.whoami()
    print(f"Logged in as: {user['name']}")
    print(f"Organizations: {[org.get('name', org.get('id', '')) for org in user.get('orgs', [])]}")
    
    # List all spaces again, but looking across all accounts
    print("Listing ALL accessible spaces:")
    spaces = api.list_spaces()
    # This might be too many. Let's filter by those the user can push to.
    for space in spaces:
        if space.id.startswith(user['name'] + "/") or any(space.id.startswith(org.get('id', '') + "/") for org in user.get('orgs', [])):
             # Filter to only show the user's or their org's spaces
             pass
    
    # Actually, listing spaces for the author is better.
    # I already did that and only saw one.
    
except Exception as e:
    print(f"Error: {e}")
