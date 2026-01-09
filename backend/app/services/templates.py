import json
from pathlib import Path
from typing import Dict, Any, List

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "data" / "templates"


def load_templates() -> List[Dict[str, Any]]:
    out = []
    for fp in sorted(TEMPLATES_DIR.glob("*.json")):
        out.append(json.loads(fp.read_text(encoding="utf-8")))
    return out


def get_template(template_id: str) -> Dict[str, Any]:
    fp = TEMPLATES_DIR / f"{template_id}.json"
    if not fp.exists():
        raise FileNotFoundError(template_id)
    return json.loads(fp.read_text(encoding="utf-8"))
