#!/usr/bin/env python3
"""
Client Bundle Builder

Creates a minimal source bundle with only the files needed to run
Data Tester. The client can install dependencies from the provided
requirements file and run the application.

Outputs:
- dist/client_bundle/ (folder)
- dist/client_bundle.zip (zip archive)

Usage:
  python scripts/make_client_bundle.py
"""

import os
import sys
import shutil
from pathlib import Path
from typing import List
import argparse

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DIST_DIR = PROJECT_ROOT / "dist"
BUNDLE_DIR = DIST_DIR / "client_bundle"
ZIP_PATH = None  # Will be set per-version in main()

FILES_TO_INCLUDE: List[str] = [
    # Entrypoint
    "main.py",
    # UI modules
    "ui/__init__.py",
    "ui/main_window.py",
    "ui/modern_styles.py",
    "ui/modern_data_preview.py",
    "ui/data_preview_widget.py",
    "ui/quality_score_widget.py",
    # Core logic
    "core/__init__.py",
    "core/data_loader.py",
    "core/comparison_engine.py",
    "core/report_generator.py",
    "core/data_quality_scorer.py",
    "core/data_preview.py",
    # Utilities
    "utils/__init__.py",
    "utils/config_manager.py",
    # Base requirements (we will generate a client-only list)
    "requirements.txt",
    # README (optional, we create a client README below)
    "README.md",
    # Docs
    "docs/UserGuide.md",
    "docs/OverviewAndResults.md",
    "docs/QualityAssessment.md",
]

DIRS_TO_INCLUDE: List[str] = [
    "sample_data",
]

RUNTIME_ONLY_PACKAGES = {
    # Keep runtime deps here. We will filter out dev/build packages.
    "pandas",
    "openpyxl",
    "numpy",
    "scipy",
    "matplotlib",
    "ttkthemes",
}


def ensure_clean_dir(path: Path) -> None:
    """Create a clean directory by removing if exists and recreating it."""
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def copy_with_structure(src_rel: str) -> None:
    """Copy a file preserving relative structure into the bundle directory."""
    source = PROJECT_ROOT / src_rel
    dest = BUNDLE_DIR / src_rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)


def copy_directory(src_rel: str) -> None:
    """Copy entire directory tree into the bundle directory."""
    source = PROJECT_ROOT / src_rel
    dest = BUNDLE_DIR / src_rel
    if dest.exists():
        shutil.rmtree(dest)
    if source.exists():
        shutil.copytree(source, dest)


def make_client_requirements() -> None:
    """Generate a trimmed requirements_client.txt for runtime-only packages."""
    src_req = PROJECT_ROOT / "requirements.txt"
    dst_req = BUNDLE_DIR / "requirements_client.txt"

    if not src_req.exists():
        # Fallback: write runtime packages only
        lines = sorted(RUNTIME_ONLY_PACKAGES)
        dst_req.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return

    # Read and filter
    out_lines: List[str] = []
    for line in src_req.read_text(encoding="utf-8").splitlines():
        clean = line.strip()
        if not clean or clean.startswith("#"):
            continue
        pkg_name = clean.split("[")[-1].split("=")[0].split(">")[0].split("<")[0].strip()
        base_name = pkg_name.lower()
        if any(base_name.startswith(dev) for dev in ["pytest", "pyinstaller"]):
            continue
        out_lines.append(clean)

    # If nothing matched, fall back to runtime set
    if not out_lines:
        out_lines = sorted(RUNTIME_ONLY_PACKAGES)

    dst_req.write_text("\n".join(out_lines) + "\n", encoding="utf-8")


def write_client_readme() -> None:
    """Write a concise README_CLIENT.md with install and run instructions."""
    content = (
        "# Data Tester - Client Bundle\n\n"
        "This bundle contains just the files required to run the Data Tester application.\n\n"
        "## Prerequisites\n"
        "- Windows 11\n"
        "- Python 3.11+ installed and on PATH\n\n"
        "## Setup\n"
        "1. Open PowerShell in this folder.\n"
        "2. Create and activate a virtual environment:\n\n"
        "   ```powershell\n"
        "   python -m venv venv\n"
        "   .\\venv\\Scripts\\Activate.ps1\n"
        "   ```\n\n"
        "3. Install dependencies (full):\n\n"
        "   ```powershell\n"
        "   pip install -r requirements.txt\n"
        "   ```\n\n"
        "## Run\n"
        "```powershell\n"
        "python main.py\n"
        "```\n\n"
        "The application will create `logs/` and `output/` folders as needed.\n"
    )
    (BUNDLE_DIR / "README_CLIENT.md").write_text(content, encoding="utf-8")


def build_zip(zip_path: Path) -> None:
    """Create a zip archive of the client bundle in dist/."""
    # Remove existing zip if present
    if zip_path.exists():
        zip_path.unlink()
    shutil.make_archive(zip_path.with_suffix(""), "zip", BUNDLE_DIR)


def main() -> int:
    """Build the minimal client bundle and zip it."""
    parser = argparse.ArgumentParser(description="Build client bundle")
    parser.add_argument("--version", default="v1.0.0", help="Version tag for zip name (e.g., v1.0.0 or 1.0.0)")
    args = parser.parse_args()
    version = args.version if args.version.startswith("v") else f"v{args.version}"

    print("Creating client bundle...")
    ensure_clean_dir(BUNDLE_DIR)

    # Copy required files
    for rel in FILES_TO_INCLUDE:
        path = PROJECT_ROOT / rel
        if not path.exists():
            print(f"Warning: missing file {rel}, skipping.")
            continue
        copy_with_structure(rel)

    # Copy required directories (e.g., sample_data)
    for rel_dir in DIRS_TO_INCLUDE:
        dir_path = PROJECT_ROOT / rel_dir
        if not dir_path.exists():
            print(f"Warning: missing directory {rel_dir}, skipping.")
            continue
        copy_directory(rel_dir)

    # Write a client README
    write_client_readme()

    # Create versioned zip
    zip_path = DIST_DIR / f"client_bundle_{version}.zip"
    build_zip(zip_path)

    print(f"\nDone. Bundle folder: {BUNDLE_DIR}")
    print(f"Zip archive: {zip_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())