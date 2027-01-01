import json
import os


def lire():
    with open(os.environ["CNC_SCENARIO"], encoding="utf-8") as f:
        return json.load(f)
