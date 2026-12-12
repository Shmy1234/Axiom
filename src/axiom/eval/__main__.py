import argparse
import sys
from pathlib import Path

from axiom.eval.benchmark import CONFIGS, run_benchmark


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="python -m axiom.eval")
    parser.add_argument("config", choices=sorted(CONFIGS))
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument(
        "--resume", action="store_true", help="reuse validated baseline checkpoints"
    )
    arguments = parser.parse_args(argv)
    run_benchmark(CONFIGS[arguments.config], arguments.out, resume=arguments.resume)
    print(f"wrote {arguments.out / 'report.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
