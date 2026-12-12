import shutil
import subprocess
import sys
import sysconfig
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RELEASE = ROOT / "artifacts" / "release"
NOTEBOOKS = {
    "demo": ROOT / "artifacts" / "demo",
    "robust-comparison": ROOT / "artifacts" / "demo_robust",
    "residual-comparison": ROOT / "artifacts" / "demo_residual",
}
RUNTIME = ("numpy==2.4.6", "scipy==1.17.1")


def _pip(*arguments: str) -> None:
    subprocess.run([sys.executable, "-m", "pip", "-q", *arguments], check=True)


def _version() -> str:
    for line in (ROOT / "pyproject.toml").read_text(encoding="utf-8").splitlines():
        if line.startswith("version"):
            return line.split('"')[1]
    raise ValueError("version not found in pyproject.toml")


def _tag() -> str:
    major, minor = sys.version_info[:2]
    return f"py{major}{minor}-{sysconfig.get_platform()}"


def stage(staging: Path) -> None:
    wheels = staging / "wheels"
    _pip("wheel", "--no-deps", "-w", str(wheels), str(ROOT))
    _pip("download", "--only-binary=:all:", "-d", str(wheels), *RUNTIME)
    for name, folder in NOTEBOOKS.items():
        page = folder / "dashboard.html"
        if not page.is_file():
            raise FileNotFoundError(f"missing notebook {page}; run python -m axiom.demo first")
        shutil.copyfile(page, staging / "notebook" / f"{name}.html")
        shutil.copyfile(folder / "report.json", staging / "notebook" / f"{name}-report.json")
    for name in ("LICENSE", "README.md"):
        shutil.copyfile(ROOT / name, staging / name)
    shutil.copyfile(ROOT / "docs" / "release-install.md", staging / "INSTALL.md")


def build() -> Path:
    name = f"axiom-{_version()}-{_tag()}"
    staging = RELEASE / name
    if staging.exists():
        shutil.rmtree(staging)
    (staging / "notebook").mkdir(parents=True)
    stage(staging)
    archive = RELEASE / f"{name}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(staging.rglob("*")):
            if path.is_file():
                bundle.write(path, Path(name) / path.relative_to(staging))
    return archive


if __name__ == "__main__":
    print(build())
