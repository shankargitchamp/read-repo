# services/config_service.py
import yaml
from pathlib import Path

def load_config(path="config/config.yaml"):
    p = Path(path)
    if not p.exists():
        return {}
    return yaml.safe_load(p.read_text())
