import argparse
import sys
from pathlib import Path

from axiom.dashboard.page import build_dashboard


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="python -m axiom.dashboard")
    parser.add_argument("run", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    arguments = parser.parse_args(argv)
    print(f"wrote {build_dashboard(arguments.run, arguments.out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
