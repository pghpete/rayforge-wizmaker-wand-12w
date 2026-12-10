#!/usr/bin/env python3
"""Deploy Rayforge and Wizmaker Wand 12W settings, materials, and recipes to a system.

Works with both Flatpak Rayforge (Linux) and native Rayforge installs (Linux/macOS/Windows)
using only the Python standard library.

Examples:
  # Install materials + recipes into an existing Rayforge setup:
  python3 install.py

  # Full deploy (machine + dialect + app preferences + materials + recipes):
  python3 install.py --full

  # Brand-new Linux system (installs Rayforge Flatpak + deploys full backup):
  python3 install.py --install-app --full

  # Uninstall Wizmaker Wand 12W settings/materials/recipes (keep Rayforge app):
  python3 install.py --uninstall

  # Uninstall everything including the Rayforge Flatpak app & its data:
  python3 install.py --uninstall-all
"""

from __future__ import annotations

import argparse
import grp
import os
import platform
import pwd
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
FLATPAK_APP_ID = "org.rayforge.rayforge"
FLATPAK_APP_DATA_DIR = Path.home() / ".var/app/org.rayforge.rayforge"
FLATPAK_CONFIG_DIR = FLATPAK_APP_DATA_DIR / "config/rayforge"


def detect_rayforge_config_dir(prefer_flatpak: bool = False) -> Path | None:
    """Locate the active Rayforge configuration directory."""
    system = platform.system()
    candidates: list[Path] = []

    if system == "Linux":
        xdg = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        native_dir = xdg / "rayforge"
        if prefer_flatpak:
            return FLATPAK_CONFIG_DIR
        existing = [p for p in (FLATPAK_CONFIG_DIR, native_dir) if p.is_dir()]
        if existing:
            return max(existing, key=lambda p: p.stat().st_mtime)
        # If Flatpak Rayforge is installed but never launched yet, target its config dir
        if shutil.which("flatpak"):
            chk = subprocess.run(
                ["flatpak", "info", FLATPAK_APP_ID],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            if chk.returncode == 0:
                return FLATPAK_CONFIG_DIR
        candidates.extend([FLATPAK_CONFIG_DIR, native_dir])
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


def install_flatpak_app(dry_run: bool, scope: str = "user") -> bool:
    """Install Rayforge via Flatpak on Linux if not already present."""
    if platform.system() != "Linux":
        print(
            "--install-app currently supports Linux Flatpak only. "
            "Install Rayforge from https://github.com/barebaric/rayforge/releases first.",
            file=sys.stderr,
        )
        return False

    if not shutil.which("flatpak"):
        print(
            "Flatpak is not installed on this system. Install flatpak first "
            "(e.g., `sudo apt install flatpak` or `sudo dnf install flatpak`).",
            file=sys.stderr,
        )
        return False

    scope_flag = f"--{scope}"
    remote_cmd = [
        "flatpak",
        "remote-add",
        scope_flag,
        "--if-not-exists",
        "flathub",
        "https://dl.flathub.org/repo/flathub.flatpakrepo",
    ]
    install_cmd = [
        "flatpak",
        "install",
        scope_flag,
        "-y",
        "flathub",
        FLATPAK_APP_ID,
    ]

    already = subprocess.run(
        ["flatpak", "info", FLATPAK_APP_ID],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if already.returncode == 0:
        print(f"Rayforge Flatpak ({FLATPAK_APP_ID}) is already installed.")
    elif dry_run:
        print(f"  [dry-run] {' '.join(remote_cmd)}")
        print(f"  [dry-run] {' '.join(install_cmd)}")
    else:
        try:
            print(f"Ensuring Flathub remote is configured ({scope})...")
            subprocess.run(remote_cmd, check=True)
            print(f"Installing {FLATPAK_APP_ID} from Flathub ({scope})...")
            subprocess.run(install_cmd, check=True)
        except subprocess.CalledProcessError as exc:
            print(
                f"\nFlatpak command failed (exit code {exc.returncode}): {' '.join(exc.cmd)}",
                file=sys.stderr,
            )
            if scope == "system":
                print(
                    "System-wide Flatpak installs require Polkit/root privileges (often denied over SSH).\n"
                    "Re-run with `--flatpak-scope user` (default, no root required), or run:\n"
                    f"  sudo flatpak install -y flathub {FLATPAK_APP_ID}\n"
                    "  python3 install.py --full",
                    file=sys.stderr,
                )
            return False

    check_linux_serial_groups()
    return True


def check_linux_serial_groups() -> None:
    """Warn if current Linux user is not in dialout/uucp for USB serial access."""
    if platform.system() != "Linux":
        return
    try:
        user = pwd.getpwuid(os.getuid()).pw_name
        user_groups = {
            g.gr_name for g in grp.getgrall() if user in g.gr_mem
        }
        primary = grp.getgrgid(os.getgid()).gr_name
        user_groups.add(primary)
        existing_serial_groups = []
        for candidate in ("dialout", "uucp"):
            try:
                grp.getgrnam(candidate)
                existing_serial_groups.append(candidate)
            except KeyError:
                pass
        if existing_serial_groups and not (user_groups & set(existing_serial_groups)):
            target_grp = existing_serial_groups[0]
            print(
                f"\n[!] Note: User '{user}' is not in the '{target_grp}' group. "
                f"To allow USB serial access (/dev/ttyUSB0), run:\n"
                f"      sudo usermod -aG {target_grp} {user}\n"
                f"    Then log out and back in."
            )
    except Exception:
        pass


def copy_yaml_files(src: Path, dst: Path, dry_run: bool) -> int:
    count = 0
    for item in sorted(src.glob("*.yaml")):
        target = dst / item.name
        if dry_run:
            print(f"  [dry-run] copy {item.relative_to(REPO_ROOT)} -> {target}")
        else:
            dst.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)
        count += 1
    return count


def copy_single_file(src: Path, dst: Path, dry_run: bool, backup_existing: bool = False) -> None:
    if dry_run:
        if backup_existing and dst.is_file():
            print(f"  [dry-run] backup {dst} -> {dst}.pre-install.bak")
        print(f"  [dry-run] copy {src.relative_to(REPO_ROOT)} -> {dst}")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    if backup_existing and dst.is_file():
        shutil.copy2(dst, Path(f"{dst}.pre-install.bak"))
    shutil.copy2(src, dst)


def prune_empty_dir(path: Path, dry_run: bool) -> None:
    """Remove a directory if it exists and is empty."""
    if dry_run or not path.is_dir():
        return
    try:
        if not any(path.iterdir()):
            path.rmdir()
    except OSError:
        pass


def remove_yaml_files(src: Path, dst: Path, dry_run: bool) -> int:
    count = 0
    if not dst.is_dir():
        return 0
    for item in sorted(src.glob("*.yaml")):
        target = dst / item.name
        if target.is_file():
            if dry_run:
                print(f"  [dry-run] remove {target}")
            else:
                target.unlink()
            count += 1
    prune_empty_dir(dst, dry_run)
    return count


def remove_single_file(dst: Path, dry_run: bool) -> bool:
    if not dst.is_file():
        return False
    if dry_run:
        print(f"  [dry-run] remove {dst}")
    else:
        dst.unlink()
    return True


def uninstall_flatpak_app(dry_run: bool) -> bool:
    """Uninstall Rayforge Flatpak (user and/or system) and remove its app data directory."""
    if platform.system() != "Linux":
        print(
            "--uninstall-app / --uninstall-all currently supports Linux Flatpak only. "
            "Uninstall the native Rayforge app manually on macOS/Windows.",
            file=sys.stderr,
        )
        return False

    if shutil.which("flatpak"):
        found_any = False
        for scope in ("user", "system"):
            scope_flag = f"--{scope}"
            chk = subprocess.run(
                ["flatpak", "info", scope_flag, FLATPAK_APP_ID],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            if chk.returncode != 0:
                continue
            found_any = True
            cmd = [
                "flatpak",
                "uninstall",
                scope_flag,
                "-y",
                "--delete-data",
                FLATPAK_APP_ID,
            ]
            if dry_run:
                print(f"  [dry-run] {' '.join(cmd)}")
            else:
                try:
                    print(f"Uninstalling {FLATPAK_APP_ID} Flatpak ({scope})...")
                    subprocess.run(cmd, check=True)
                except subprocess.CalledProcessError as exc:
                    print(
                        f"\nFlatpak uninstall failed (exit code {exc.returncode}): {' '.join(exc.cmd)}",
                        file=sys.stderr,
                    )
                    if scope == "system":
                        print(
                            "System-wide Flatpak uninstalls require Polkit/root privileges.\n"
                            "Run manually:\n"
                            f"  sudo flatpak uninstall -y --delete-data {FLATPAK_APP_ID}",
                            file=sys.stderr,
                        )
                    return False
        if not found_any:
            print(f"Rayforge Flatpak ({FLATPAK_APP_ID}) is not installed.")
    else:
        print("Flatpak is not installed on this system; skipping Flatpak app removal.")

    if FLATPAK_APP_DATA_DIR.exists():
        if dry_run:
            print(f"  [dry-run] remove directory {FLATPAK_APP_DATA_DIR}")
        else:
            shutil.rmtree(FLATPAK_APP_DATA_DIR)
            print(f"Removed Flatpak app data directory: {FLATPAK_APP_DATA_DIR}")

    return True


def run_uninstall(config_dir: Path | None, include_app: bool, dry_run: bool) -> int:
    """Remove deployed Wizmaker Wand 12W files, and optionally the Rayforge Flatpak app."""
    if config_dir is not None and config_dir.is_dir():
        print(f"Target Rayforge config directory: {config_dir}")

        # 1. Custom material libraries installed from materials/*/
        mat_root = REPO_ROOT / "materials"
        total_mat_removed = 0
        if mat_root.is_dir():
            for lib_dir in sorted(p for p in mat_root.iterdir() if p.is_dir()):
                dst_lib = config_dir / "materials" / lib_dir.name
                total_mat_removed += remove_yaml_files(lib_dir, dst_lib, dry_run)
        prune_empty_dir(config_dir / "materials", dry_run)
        print(f"Materials: {total_mat_removed} file(s) removed")

        # 2. Recipes installed from recipes/*.yaml
        rec_src = REPO_ROOT / "recipes"
        rec_dst = config_dir / "recipes"
        n_rec_removed = remove_yaml_files(rec_src, rec_dst, dry_run)
        print(f"Recipes:   {n_rec_removed} file(s) removed")

        # 3. Machine & dialect
        dialect_dst = config_dir / "dialects" / "wizmaker-wand-12w-dialect.yaml"
        machine_dst = config_dir / "machines" / "wizmaker-wand-12w.yaml"
        if remove_single_file(dialect_dst, dry_run):
            print(f"Dialect:   removed {dialect_dst}")
        else:
            print("Dialect:   not present")
        prune_empty_dir(dialect_dst.parent, dry_run)

        if remove_single_file(machine_dst, dry_run):
            print(f"Machine:   removed {machine_dst}")
        else:
            print("Machine:   not present")
        prune_empty_dir(machine_dst.parent, dry_run)

        # 4. App preferences (config.yaml): restore pre-install backup unless wiping app data
        cfg_dst = config_dir / "config.yaml"
        cfg_bak = Path(f"{cfg_dst}.pre-install.bak")
        wiping_this_dir = include_app and (
            config_dir == FLATPAK_CONFIG_DIR
            or FLATPAK_APP_DATA_DIR in config_dir.parents
        )
        if cfg_bak.is_file() and not wiping_this_dir:
            if dry_run:
                print(f"  [dry-run] restore {cfg_bak} -> {cfg_dst}")
            else:
                shutil.move(str(cfg_bak), str(cfg_dst))
            print(f"Config:    restored original config from {cfg_bak.name}")
        else:
            removed_cfg = remove_single_file(cfg_dst, dry_run)
            removed_bak = remove_single_file(cfg_bak, dry_run) if wiping_this_dir else False
            if removed_cfg or removed_bak:
                print(f"Config:    removed {cfg_dst}")
            else:
                print("Config:    not present")

        prune_empty_dir(config_dir, dry_run)
    else:
        print("No existing Rayforge config directory found; skipping config/recipe removal.")

    if include_app:
        if not uninstall_flatpak_app(dry_run):
            return 1

    if dry_run:
        print("\nDry run complete (no files or apps modified).")
    elif include_app:
        print("\nFull uninstall complete (settings and Rayforge Flatpak removed).")
    else:
        print(
            "\nUninstall complete (Wizmaker Wand 12W settings removed; Rayforge app kept)."
        )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Deploy Wizmaker Wand 12W materials, recipes, machine/dialect, and app "
            "preferences into Rayforge."
        )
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
        help="Also install the Wizmaker Wand 12W machine & dialect YAML files.",
    )
    parser.add_argument(
        "--with-config",
        action="store_true",
        help="Also restore sanitized Rayforge app preferences (config/config.yaml).",
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="Full deployment: shorthand for --with-machine --with-config plus all materials and recipes.",
    )
    parser.add_argument(
        "--install-app",
        action="store_true",
        help="On Linux, install the Rayforge Flatpak (org.rayforge.rayforge) before deploying settings.",
    )
    parser.add_argument(
        "--flatpak-scope",
        choices=("user", "system"),
        default="user",
        help="Flatpak installation scope for --install-app (default: user, no root/Polkit needed).",
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help=(
            "Remove deployed Wizmaker Wand 12W materials, recipes, machine, dialect, and "
            "app config (restoring config.yaml.pre-install.bak if present), keeping Rayforge installed."
        ),
    )
    parser.add_argument(
        "--uninstall-app",
        action="store_true",
        help="On Linux, also uninstall the Rayforge Flatpak and delete its ~/.var/app data directory.",
    )
    parser.add_argument(
        "--uninstall-all",
        action="store_true",
        help="Full uninstall: shorthand for --uninstall --uninstall-app (removes everything including the Rayforge app).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview what would be done without modifying any files.",
    )
    args = parser.parse_args()

    is_uninstall = args.uninstall or args.uninstall_app or args.uninstall_all
    has_install_flags = args.install_app or args.full or args.with_machine or args.with_config
    if is_uninstall and has_install_flags:
        parser.error(
            "Cannot combine install flags (--install-app, --full, --with-machine, --with-config) "
            "with uninstall flags (--uninstall, --uninstall-app, --uninstall-all)."
        )

    if (
        hasattr(os, "geteuid")
        and os.geteuid() == 0
        and os.environ.get("SUDO_USER")
        and args.config_dir is None
    ):
        print(
            "Do not run install.py with sudo — Rayforge configs and user Flatpaks belong "
            "in your user account, not /root.\n"
            "Re-run without sudo (or pass --config-dir explicitly if you intend to target another path).",
            file=sys.stderr,
        )
        return 1

    if is_uninstall:
        include_app = args.uninstall_app or args.uninstall_all
        config_dir = args.config_dir or detect_rayforge_config_dir()
        return run_uninstall(config_dir, include_app=include_app, dry_run=args.dry_run)

    if args.full:
        args.with_machine = True
        args.with_config = True

    if args.install_app:
        if not install_flatpak_app(args.dry_run, scope=args.flatpak_scope):
            return 1

    config_dir = args.config_dir or detect_rayforge_config_dir(
        prefer_flatpak=args.install_app
    )
    if config_dir is None:
        print(
            "Could not auto-detect your Rayforge config directory.\n"
            "Launch Rayforge once first, use --install-app on Linux, "
            "or pass --config-dir /path/to/rayforge.",
            file=sys.stderr,
        )
        return 1

    print(f"Target Rayforge config directory: {config_dir}")

    # 1. All custom material libraries under materials/*/
    mat_root = REPO_ROOT / "materials"
    total_mat_files = 0
    lib_count = 0
    if mat_root.is_dir():
        for lib_dir in sorted(p for p in mat_root.iterdir() if p.is_dir()):
            dst_lib = config_dir / "materials" / lib_dir.name
            total_mat_files += copy_yaml_files(lib_dir, dst_lib, args.dry_run)
            lib_count += 1
    print(f"Materials: {total_mat_files} files across {lib_count} library(ies)")

    # 2. All recipes
    rec_src = REPO_ROOT / "recipes"
    rec_dst = config_dir / "recipes"
    n_rec = copy_yaml_files(rec_src, rec_dst, args.dry_run)
    print(f"Recipes:   {n_rec} files -> {rec_dst}")

    # 3. Optional machine & dialect
    if args.with_machine:
        dialect_src = REPO_ROOT / "machine" / "wizmaker-wand-12w-dialect.yaml"
        machine_src = REPO_ROOT / "machine" / "wizmaker-wand-12w.yaml"
        dialect_dst = config_dir / "dialects" / dialect_src.name
        machine_dst = config_dir / "machines" / machine_src.name
        copy_single_file(dialect_src, dialect_dst, args.dry_run)
        copy_single_file(machine_src, machine_dst, args.dry_run)
        print(f"Dialect:   installed -> {dialect_dst}")
        print(f"Machine:   installed -> {machine_dst}")
        print(
            "Note: Update the serial port in Rayforge Machine Settings if your laser is not on /dev/ttyUSB0."
        )

    # 4. Optional app preferences (config.yaml)
    if args.with_config:
        cfg_src = REPO_ROOT / "config" / "config.yaml"
        cfg_dst = config_dir / "config.yaml"
        if cfg_src.is_file():
            copy_single_file(cfg_src, cfg_dst, args.dry_run, backup_existing=True)
            print(f"Config:    installed -> {cfg_dst}")
        else:
            print(
                "Config:    skipped (no config/config.yaml in repo; run backup.py first).",
                file=sys.stderr,
            )

    if args.dry_run:
        print("\nDry run complete (no files modified).")
    else:
        print(
            "\nDeployment complete! Launch (or restart) Rayforge to load all settings and recipes."
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
