import json
import os

file_path = "users.json"

def read_users():
    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            try:
                return json.load(f)
            except:
                return []
    return []

def write_users(users):
    with open(file_path, "w") as f:
        json.dump(users, f, indent=4)