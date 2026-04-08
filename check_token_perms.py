from huggingface_hub import HfApi

token = ""
api = HfApi(token=token)

try:
    user = api.whoami()
    print(f"Logged in as: {user['name']}")
    print(f"Token type: {user.get('type', 'unknown')}")
    print(f"Auth Method: {user.get('auth', {}).get('method', 'unknown')}")
    print(f"Full User Info: {user}")
except Exception as e:
    print(f"Error: {e}")
