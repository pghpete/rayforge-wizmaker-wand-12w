#!/usr/bin/env python3
"""Back up local Rayforge settings, machine, dialect, materials, and recipes into this repo.

Sanitizes machine-specific UUIDs, runtime counters, and local file paths so the backup
is safe to commit to GitHub and portable to a brand-new system.
"""

from __future__ import annotations

import argparse
import datetime
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    print(
        "PyYAML is required for backup.py (install with: pip install pyyaml "
        "or sudo dnf/apt install python3-pyyaml).",
        file=sys.stderr,
    )
    raise SystemExit(1)

REPO_ROOT = Path(__file__).resolve().parent

PORTABLE_MACHINE_UID = "wizmaker-wand-12w"
PORTABLE_DIALECT_UID = "wizmaker-wand-12w-dialect"
PORTABLE_HEAD_UID = "wizmaker-wand-12w-head"


def detect_rayforge_config_dir() -> Path | None:
    """Locate the active Rayforge configuration directory."""
    system = platform.system()
    candidates: list[Path] = []

    if system == "Linux":
        flatpak_dir = Path.home() / ".var/app/org.rayforge.rayforge/config/rayforge"
        xdg = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        native_dir = xdg / "rayforge"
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


def slugify(text: str, prefix: str = "") -> str:
    raw = text.lower()
    if raw.startswith("wand 12w - "):
        raw = "wand12w-" + raw[len("wand 12w - "):]
    elif prefix and not raw.startswith(prefix):
        raw = f"{prefix}-{raw}"
    chars = [c if c.isalnum() else "-" for c in raw]
    slug = "-".join(part for part in "".join(chars).split("-") if part)
    return slug or "unnamed"


def write_yaml(path: Path, data: dict[str, Any], dry_run: bool) -> None:
    if dry_run:
        print(f"  [dry-run] write {path.relative_to(REPO_ROOT)}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(
            data,
            f,
            default_flow_style=False,
            sort_keys=False,
            allow_unicode=True,
        )


def sanitize_config(config_data: dict[str, Any]) -> dict[str, Any]:
    """Sanitize Rayforge app preferences for portable deployment."""
    clean = dict(config_data)
    clean["machine"] = PORTABLE_MACHINE_UID
    # Strip machine-local / private runtime paths & timestamps
    clean["last_opened_project"] = None
    clean["startup_project_path"] = None
    clean.pop("usage_consent_date", None)
    return clean


def sanitize_dialect(dialect_data: dict[str, Any]) -> dict[str, Any]:
    """Normalize dialect UID and metadata for portable deployment."""
    clean = dict(dialect_data)
    clean["uid"] = PORTABLE_DIALECT_UID
    if not clean.get("label") or clean["label"] == "Wand (device dialect)":
        clean["label"] = "Wizmaker Wand 12W"
    if not clean.get("description"):
        clean["description"] = (
            "Continuous-laser M4 GRBL dialect for Wizmaker Wand 12W (ESP32 GRBL)."
        )
    return clean


def sanitize_machine(machine_data: dict[str, Any]) -> dict[str, Any]:
    """Sanitize active machine config while preserving all tuning & hardware settings."""
    clean = {"machine": dict(machine_data.get("machine", machine_data))}
    m = clean["machine"]
    m["dialect_uid"] = PORTABLE_DIALECT_UID
    # Reset ephemeral runtime counters
    m["machine_hours"] = {"total_hours": 0.0, "counters": {}}
    # Normalize laser head UIDs deterministically so configs stay clean
    heads = []
    for idx, head in enumerate(m.get("heads") or []):
        h = dict(head)
        h["uid"] = PORTABLE_HEAD_UID if idx == 0 else f"{PORTABLE_HEAD_UID}-{idx}"
        heads.append(h)
    m["heads"] = heads
    return clean


def sanitize_recipe(
    recipe_data: dict[str, Any], slug: str
) -> dict[str, Any]:
    """Make a recipe portable (machine- and head-agnostic) with a readable slug UID."""
    clean = dict(recipe_data)
    clean["uid"] = slug
    clean["target_machine_id"] = None
    new_settings = []
    for entry in recipe_data.get("setting_dicts") or []:
        s = dict(entry)
        if s.get("name") == "selected_head_uid":
            s["value"] = None
            s["recipe_apply"] = False
        new_settings.append(s)
    clean["setting_dicts"] = new_settings
    return clean


def sync_config_machine_dialect(
    config_dir: Path, dry_run: bool
) -> tuple[bool, bool, bool]:
    """Sync config.yaml, active machine YAML, and its dialect YAML."""
    synced_cfg = synced_machine = synced_dialect = False
    cfg_path = config_dir / "config.yaml"
    active_machine_id: str | None = None

    if cfg_path.is_file():
        cfg_data = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
        active_machine_id = cfg_data.get("machine")
        write_yaml(REPO_ROOT / "config" / "config.yaml", sanitize_config(cfg_data), dry_run)
        synced_cfg = True

    # Find active machine YAML
    machines_dir = config_dir / "machines"
    machine_file: Path | None = None
    if active_machine_id and (machines_dir / f"{active_machine_id}.yaml").is_file():
        machine_file = machines_dir / f"{active_machine_id}.yaml"
    elif machines_dir.is_dir():
        yamls = sorted(p for p in machines_dir.glob("*.yaml"))
        if yamls:
            machine_file = yamls[0]

    active_dialect_id: str | None = None
    if machine_file is not None:
        m_data = yaml.safe_load(machine_file.read_text(encoding="utf-8")) or {}
        active_dialect_id = (m_data.get("machine") or {}).get("dialect_uid")
        write_yaml(
            REPO_ROOT / "machine" / f"{PORTABLE_MACHINE_UID}.yaml",
            sanitize_machine(m_data),
            dry_run,
        )
        synced_machine = True

    # Find active dialect YAML
    dialects_dir = config_dir / "dialects"
    dialect_file: Path | None = None
    if active_dialect_id and (dialects_dir / f"{active_dialect_id}.yaml").is_file():
        dialect_file = dialects_dir / f"{active_dialect_id}.yaml"
    elif dialects_dir.is_dir():
        yamls = sorted(p for p in dialects_dir.glob("*.yaml"))
        if yamls:
            dialect_file = yamls[0]

    if dialect_file is not None:
        d_data = yaml.safe_load(dialect_file.read_text(encoding="utf-8")) or {}
        write_yaml(
            REPO_ROOT / "machine" / f"{PORTABLE_DIALECT_UID}.yaml",
            sanitize_dialect(d_data),
            dry_run,
        )
        synced_dialect = True

    return synced_cfg, synced_machine, synced_dialect


def sync_materials(config_dir: Path, dry_run: bool) -> int:
    """Sync all user material libraries from local Rayforge into materials/."""
    src_root = config_dir / "materials"
    dst_root = REPO_ROOT / "materials"
    if not src_root.is_dir():
        return 0

    total_files = 0
    written_dirs: set[str] = set()

    for lib_dir in sorted(p for p in src_root.iterdir() if p.is_dir()):
        meta_path = lib_dir / "__library__.yaml"
        lib_name = lib_dir.name
        if meta_path.is_file():
            meta = yaml.safe_load(meta_path.read_text(encoding="utf-8")) or {}
            lib_name = meta.get("name") or lib_dir.name
        folder_slug = slugify(lib_name)
        written_dirs.add(folder_slug)
        target_dir = dst_root / folder_slug

        # Write normalized library metadata
        write_yaml(
            target_dir / "__library__.yaml",
            {"name": lib_name, "id": folder_slug},
            dry_run,
        )

        kept_files = {"__library__.yaml"}
        for mat_file in sorted(lib_dir.glob("*.yaml")):
            if mat_file.name == "__library__.yaml":
                continue
            mat_data = yaml.safe_load(mat_file.read_text(encoding="utf-8"))
            if isinstance(mat_data, dict):
                write_yaml(target_dir / mat_file.name, mat_data, dry_run)
                kept_files.add(mat_file.name)
                total_files += 1

        # Remove deleted material files from repo copy
        if not dry_run and target_dir.is_dir():
            for existing in target_dir.glob("*.yaml"):
                if existing.name not in kept_files:
                    existing.unlink()

    # Remove deleted libraries
    if not dry_run and dst_root.is_dir():
        for existing_dir in dst_root.iterdir():
            if existing_dir.is_dir() and existing_dir.name not in written_dirs:
                shutil.rmtree(existing_dir)

    return total_files


def sync_recipes(config_dir: Path, dry_run: bool) -> int:
    """Sync all local Rayforge recipes into recipes/ as portable slug-named YAMLs."""
    src_dir = config_dir / "recipes"
    dst_dir = REPO_ROOT / "recipes"
    if not src_dir.is_dir():
        return 0

    raw_recipes: list[dict[str, Any]] = []
    for rec_file in sorted(src_dir.glob("*.yaml")):
        data = yaml.safe_load(rec_file.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("name"):
            raw_recipes.append(data)

    # Sort deterministically by recipe name so slugs stay stable
    raw_recipes.sort(key=lambda r: (str(r.get("name", "")).lower(), str(r.get("uid", ""))))

    used_slugs: set[str] = set()
    kept_files: set[str] = set()
    for data in raw_recipes:
        base_slug = slugify(str(data["name"]), prefix="custom")
        slug = base_slug
        counter = 2
        while slug in used_slugs:
            slug = f"{base_slug}-{counter}"
            counter += 1
        used_slugs.add(slug)

        portable = sanitize_recipe(data, slug)
        filename = f"{slug}.yaml"
        write_yaml(dst_dir / filename, portable, dry_run)
        kept_files.add(filename)

    if not dry_run and dst_dir.is_dir():
        for existing in dst_dir.glob("*.yaml"):
            if existing.name not in kept_files:
                print(f"  removed deleted recipe: {existing.name}")
                existing.unlink()

    return len(kept_files)


def git_commit_and_push(message: str | None) -> int:
    """Commit any repository changes and push to origin."""
    status = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "status", "--porcelain"],
        capture_output=True,
        text=True,
        check=True,
    )
    if not status.stdout.strip():
        print("\nNo changes detected — repository is already up to date with local Rayforge.")
        return 0

    print("\nChanges detected:")
    subprocess.run(["git", "-C", str(REPO_ROOT), "status", "--short"], check=True)

    commit_msg = message or (
        f"Backup Rayforge settings ({datetime.datetime.now().strftime('%Y-%m-%d %H:%M')})"
    )
    subprocess.run(["git", "-C", str(REPO_ROOT), "add", "-A"], check=True)

    # Ensure author identity is set even on systems without global ~/.gitconfig
    name_check = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "config", "user.name"],
        capture_output=True,
        text=True,
    )
    cmd = ["git", "-C", str(REPO_ROOT)]
    if name_check.returncode != 0 or not name_check.stdout.strip():
        cmd += [
            "-c",
            "user.name=pghpete",
            "-c",
            "user.email=pghpete@users.noreply.github.com",
        ]
    cmd += ["commit", "-m", commit_msg]
    subprocess.run(cmd, check=True)
    subprocess.run(["git", "-C", str(REPO_ROOT), "push"], check=True)
    print("\nBackup committed and pushed to GitHub!")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Back up local Rayforge config, machine, dialect, custom materials, "
            "and recipes into this repository."
        )
    )
    parser.add_argument(
        "--config-dir",
        type=Path,
        default=None,
        help="Path to local Rayforge config directory (auto-detected if omitted).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without modifying repository files.",
    )
    parser.add_argument(
        "--push",
        action="store_true",
        help="Commit changes and push to GitHub after syncing.",
    )
    parser.add_argument(
        "-m",
        "--message",
        default=None,
        help="Custom git commit message (used with --push).",
    )
    args = parser.parse_args()

    config_dir = args.config_dir or detect_rayforge_config_dir()
    if config_dir is None:
        print(
            "Could not auto-detect your local Rayforge config directory.\n"
            "Pass --config-dir /path/to/rayforge.",
            file=sys.stderr,
        )
        return 1

    print(f"Source Rayforge config directory: {config_dir}")
    synced_cfg, synced_machine, synced_dialect = sync_config_machine_dialect(
        config_dir, args.dry_run
    )
    n_mat = sync_materials(config_dir, args.dry_run)
    n_rec = sync_recipes(config_dir, args.dry_run)

    print(
        f"Synced: config.yaml={'yes' if synced_cfg else 'no'}, "
        f"machine={'yes' if synced_machine else 'no'}, "
        f"dialect={'yes' if synced_dialect else 'no'}, "
        f"materials={n_mat}, recipes={n_rec}"
    )

    if args.dry_run:
        print("\nDry run complete (no files modified).")
        return 0

    if args.push:
        return git_commit_and_push(args.message)

    print("\nReview changes with `git status` / `git diff`, or re-run with `--push` to commit and push.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
