import json, os

FILE = "database/conversations.json"

def load_data():
    if not os.path.exists(FILE):
        return {}
    try:
        with open(FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    os.makedirs(os.path.dirname(FILE), exist_ok=True)
    with open(FILE, "w") as f:
        json.dump(data, f, indent=4)

def get_conversation(user_id):
    data = load_data()
    return data.get(str(user_id), {"locked": False, "admin": None})

def lock_conversation(user_id, admin_id):
    data = load_data()
    data[str(user_id)] = {"locked": True, "admin": admin_id}
    save_data(data)

def unlock_conversation(user_id):
    data = load_data()
    if str(user_id) in data:
        del data[str(user_id)]
    save_data(data)
