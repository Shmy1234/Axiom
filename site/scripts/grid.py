import json
import sys
from pathlib import Path

from axiom.dashboard.data import load_run

report = load_run(Path(sys.argv[1]))
target = Path(__file__).resolve().parents[1] / "data" / "runs"
target.mkdir(parents=True, exist_ok=True)
for episode in report["episodes"]:
    data = episode | {
        "id": Path(episode["file"]).stem,
        "budget": report["settings"]["episode_budget"],
        "noise": report["settings"]["noise_std"],
        "rows": [
            r
            for r in report["rows"]
            if r["selector"] == episode["selector"]
            and r["budget"] == report["settings"]["episode_budget"]
        ],
    }
    (target / episode["file"]).write_text(json.dumps(data, allow_nan=False), encoding="utf-8")
