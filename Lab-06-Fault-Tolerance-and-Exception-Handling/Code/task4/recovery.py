import json
import os
CHECKPOINT_FILE = "checkpoint.json"
def new_state():
    return {
        "processed": 0,
        "passed": 0,
        "failed": 0,
        "total_percentage": 0.0,
        "results": [],
    }
def save_checkpoint(state):
    temp_file = CHECKPOINT_FILE + ".tmp"
    with open(temp_file, "w") as f:
        json.dump(state, f)
    os.replace(temp_file, CHECKPOINT_FILE)
def recover():
    try:
        with open(CHECKPOINT_FILE) as f:
            state = json.load(f)
    except FileNotFoundError:
        print("[RECOVERY] No checkpoint found. Starting from the beginning.")
        state = new_state()
    except json.JSONDecodeError:
        print("[RECOVERY] Checkpoint is corrupted. Starting from the beginning.")
        state = new_state()

    done = state["processed"]
    print(f"[RECOVERY] Checkpoint restored: {done} record(s) already completed.")
    print(f"[RECOVERY] Resuming from record {done + 1}.")
    return state
