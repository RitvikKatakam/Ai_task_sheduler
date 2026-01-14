import json
import os
from datetime import datetime

FILE_PATH = "data/tasks.json"

def init_state():
    if os.path.exists(FILE_PATH):
        with open(FILE_PATH, "r") as f:
            try:
                data = json.load(f)
            except Exception:
                # Corrupt or empty file
                return {}

        # Case 1: legacy plain list -> single user named 'global'
        if isinstance(data, list):
            state = {"global": {"active": data, "archived": [], "history": []}}
            for task in state["global"]["active"]:
                if isinstance(task.get("due_datetime"), str):
                    try:
                        task["due_datetime"] = datetime.fromisoformat(task["due_datetime"])
                    except Exception:
                        pass
            save_state(state)
            return state

        # Case 2: single-user dict with keys 'active' etc -> wrap as 'global'
        if isinstance(data, dict) and "active" in data:
            for task in data.get("active", []):
                if isinstance(task.get("due_datetime"), str):
                    try:
                        task["due_datetime"] = datetime.fromisoformat(task["due_datetime"])
                    except Exception:
                        pass
            state = {"global": data}
            save_state(state)
            return state

        # Case 3: per-user mapping (username -> list or username -> dict)
        if isinstance(data, dict):
            normalized = {}
            for user, val in data.items():
                if isinstance(val, list):
                    user_state = {"active": val, "archived": [], "history": []}
                elif isinstance(val, dict) and "active" in val:
                    user_state = val
                elif isinstance(val, dict):
                    user_state = {
                        "active": val.get("active", []),
                        "archived": val.get("archived", []),
                        "history": val.get("history", [])
                    }
                else:
                    user_state = {"active": [], "archived": [], "history": []}

                for task in user_state.get("active", []):
                    if isinstance(task.get("due_datetime"), str):
                        try:
                            task["due_datetime"] = datetime.fromisoformat(task["due_datetime"])
                        except Exception:
                            pass

                normalized[user] = user_state

            save_state(normalized)
            return normalized

    # Default empty state mapping
    return {}

def save_state(state):
    with open(FILE_PATH, "w") as f:
        json.dump(state, f, default=str)
