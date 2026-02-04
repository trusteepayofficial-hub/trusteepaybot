import json, os

USER_FILE = "database/users.json"
MSG_FILE = "database/messages.json"

def load_json(path):
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r") as f:
            return json.load(f)
    except:
        return {}

def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=4)

def save_user_info(**info):
    data = load_json(USER_FILE)
    data[str(info["user_id"])] = info
    save_json(USER_FILE, data)

def save_message(user_id, sender, message):
    data = load_json(MSG_FILE)
    if str(user_id) not in data:
        data[str(user_id)] = []
    data[str(user_id)].append({"from": sender, "text": message})
    save_json(MSG_FILE, data)

def get_chat_history(user_id):
    data = load_json(MSG_FILE)
    return data.get(str(user_id), [])

def load_json(path):
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r") as f:
            return json.load(f)
    except:
        return {}
