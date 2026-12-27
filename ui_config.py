import json
from pathlib import Path


def load_ui_config():
    config_path = Path(__file__).with_name("ui_config.json")

    with config_path.open("r", encoding="utf-8") as file:
        return json.load(file)


UI_CONFIG = load_ui_config()