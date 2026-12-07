#!/usr/bin/env python3
"""Install Wizmaker Wand 12W materials, recipes, and (optionally) machine/dialect into Rayforge.

Works with both Flatpak Rayforge (Linux) and native Rayforge installs (Linux/macOS/Windows)
using only the Python standard library.
"""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent


def detect_rayforge_config_dir() -> Path | None:
    """Locate the active Rayforge configuration directory."""
    system = platform.system()
    candidates: list[Path] = []

    if system == "Linux":
        flatpak_dir = Path.home() / ".var/app/org.rayforge.rayforge/config/rayforge"
        xdg = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        native_dir = xdg / "rayforge"
        # Prefer whichever exists and was most recently modified
        existing = [p for p in (flatpak_dir, native_dir) if p.is_dir()]
        if existing:
            return max(existing, key=lambda p: p.stat().st_mtime)
        candidates.extend([flatpak_dir, native_dir])
    elif system == "Darwin":
        candidates.append(Path.home() / "Library/Application Support/rayforge")
        candidates.append(Path.home() / ".config/rayforge")
    elif system == "Windows":
        appdata = os.environ.get("APPDATA")
        if appdata:
            candidates.append(Path(appdata) / "rayforge")

    for path in candidates:
        if path.is_dir():
            return path
    return None


def copy_tree_files(src: Path, dst: Path, dry_run: bool) -> int:
    count = 0
    for item in sorted(src.glob("*.yaml")):
        target = dst / item.name
        if dry_run:
            print(f"  [dry-run] copy {item.name} -> {target}")
        else:
            dst.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)
        count += 1
    return count


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install Wizmaker Wand 12W materials, recipes, and optional machine/dialect into Rayforge."
    )
    parser.add_argument(
        "--config-dir",
        type=Path,
        default=None,
        help="Path to Rayforge config directory (auto-detected if omitted).",
    )
    parser.add_argument(
        "--with-machine",
        action="store_true",
        help="Also install the standalone Wizmaker Wand 12W machine & dialect YAML files.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview what would be copied without modifying any files.",
    )
    args = parser.parse_args()

    config_dir = args.config_dir or detect_rayforge_config_dir()
    if config_dir is None:
        print(
            "Could not auto-detect your Rayforge config directory.\n"
            "Launch Rayforge once first, or pass --config-dir /path/to/rayforge.",
            file=sys.stderr,
        )
        return 1

    print(f"Target Rayforge config directory: {config_dir}")

    # 1. Custom material library
    mat_src = REPO_ROOT / "materials" / "wizmaker-wand-12w"
    mat_dst = config_dir / "materials" / "wizmaker-wand-12w"
    n_mat = copy_tree_files(mat_src, mat_dst, args.dry_run)
    print(f"Materials: {n_mat} files -> {mat_dst}")

    # 2. Recipes
    rec_src = REPO_ROOT / "recipes"
    rec_dst = config_dir / "recipes"
    n_rec = copy_tree_files(rec_src, rec_dst, args.dry_run)
    print(f"Recipes:   {n_rec} files -> {rec_dst}")

    # 3. Optional standalone machine & dialect
    if args.with_machine:
        dialect_src = REPO_ROOT / "machine" / "wizmaker-wand-12w-dialect.yaml"
        dialect_dst = config_dir / "dialects" / dialect_src.name
        machine_src = REPO_ROOT / "machine" / "wizmaker-wand-12w.yaml"
        machine_dst = config_dir / "machines" / machine_src.name

        if args.dry_run:
            print(f"  [dry-run] copy {dialect_src.name} -> {dialect_dst}")
            print(f"  [dry-run] copy {machine_src.name} -> {machine_dst}")
        else:
            dialect_dst.parent.mkdir(parents=True, exist_ok=True)
            machine_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dialect_src, dialect_dst)
            shutil.copy2(machine_src, machine_dst)
        print(f"Dialect:   installed -> {dialect_dst}")
        print(f"Machine:   installed -> {machine_dst}")
        print(
            "Note: Update the serial port in Rayforge Machine Settings if your laser is not on /dev/ttyUSB0."
        )

    if args.dry_run:
        print("\nDry run complete (no files modified).")
    else:
        print(
            "\nInstallation complete! Restart Rayforge to load the new materials and recipes."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
