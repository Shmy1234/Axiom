import subprocess
from pathlib import Path


def test_standalone_dashboard_axes() -> None:
    script = Path(__file__).with_name("dashboard-axes.cjs")
    subprocess.run(["node", str(script)], check=True, timeout=10)
