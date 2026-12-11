import argparse
import sys
import webbrowser
from collections.abc import Callable
from pathlib import Path

from axiom.dashboard import build_dashboard
from axiom.eval.benchmark import CONFIGS, run_benchmark

DEFAULT_OUT = Path("artifacts/demo")


def run_demo(
    config: str,
    out: Path,
    opener: Callable[[str], object] | None = None,
) -> Path:
    run_benchmark(CONFIGS[config], out)
    page = build_dashboard(out, out / "dashboard.html")
    if opener is not None:
        opener(page.resolve().as_uri())
    return page


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="python -m axiom.demo")
    parser.add_argument("--config", choices=sorted(CONFIGS), default="demo")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--no-open", action="store_true")
    arguments = parser.parse_args(argv)
    opener = None if arguments.no_open else webbrowser.open
    print(f"Running {arguments.config} synthetic simulation; fitting candidate laws...", flush=True)
    try:
        page = run_demo(arguments.config, arguments.out, opener)
    except (OSError, ValueError) as error:
        parser.error(f"cannot generate demo: {error}")
    print(f"wrote {page.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
