import json
from importlib.resources import files
from pathlib import Path
from typing import Any

from axiom.dashboard.data import load_run

_SLOT = "__AXIOM_DATA__"


def template() -> str:
    return files("axiom.dashboard").joinpath("template.html").read_text(encoding="utf-8")


def render(payload: dict[str, Any], page: str) -> str:
    data = json.dumps(payload, allow_nan=False, separators=(",", ":"))
    return page.replace(_SLOT, data.replace("</", "<\\/"))


def build_dashboard(run: Path, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(load_run(run), template()), encoding="utf-8")
    return out
