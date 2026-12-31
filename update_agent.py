"""
Tiny helper CLI for updating an agent on TRAVRoX // NAVI HQ from any script or AI tool.
Usage:
    python update_agent.py gemini working "Building shader pass" 65
    python update_agent.py boss supervising "Locking Act II boss"
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
STATUS_PATH = os.path.join(ROOT, "status.json")


def main():
    if len(sys.argv) < 4:
        print("Usage: python update_agent.py <agent_id|boss> <state> <task_or_message> [progress_0_100]")
        sys.exit(2)

    target = sys.argv[1].lower()
    new_state = sys.argv[2].lower()
    text = sys.argv[3]
    progress = int(sys.argv[4]) if len(sys.argv) >= 5 else None

    with open(STATUS_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    if target == "boss":
        data["boss"]["state"] = new_state
        data["boss"]["message"] = text
    else:
        agent = next((a for a in data["agents"] if a["id"] == target), None)
        if not agent:
            valid = ", ".join(a["id"] for a in data["agents"])
            print(f"Unknown agent '{target}'. Valid: boss, {valid}")
            sys.exit(1)
        agent["state"] = new_state
        agent["task"] = text
        if progress is not None:
            agent["progress"] = max(0, min(100, progress))

    with open(STATUS_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"Updated {target} -> [{new_state}] {text}")


if __name__ == "__main__":
    main()
