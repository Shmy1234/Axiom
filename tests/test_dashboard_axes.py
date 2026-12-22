import shutil
import subprocess
from pathlib import Path

import pytest


def test_standalone_dashboard_axes() -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("Dashboard chart checks require Node.js")
    subprocess.run(
        [node, str(Path(__file__).with_name("dashboard-axes.cjs"))], check=True, timeout=10
    )
