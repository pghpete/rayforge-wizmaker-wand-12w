# Rayforge Configuration & Material Recipes for Wizmaker Wand 12W

Complete [Rayforge](https://github.com/barebaric/rayforge) machine profile, continuous-laser GRBL dialect, custom material library, and **70 ready-to-use material recipes** tuned specifically for the **Wizmaker Wand 12W** diode laser engraver.

> [!WARNING]
> **USE AT YOUR OWN RISK:** This is an unofficial, community-maintained project and is not affiliated with, endorsed by, or supported by Wizmaker or Rayforge. All machine settings, G-code dialects, and material recipes are provided **"AS IS"** without warranty of any kind. Laser engraving and cutting carry serious risks of **fire, toxic fumes, permanent eye injury, and equipment damage**—especially on a laser without air assist. Always verify material safety, wear certified `455 nm` laser safety goggles, run small test cuts on scrap material first, use adequate exhaust ventilation, and **never leave a running laser unattended**. You assume full responsibility for verifying and safely operating your machine.

---

## Hardware Profile

| Property | Value |
| :--- | :--- |
| **Laser Module** | 12W Blue-Light Diode (`455 nm`, `0.04 mm × 0.04 mm` spot size) |
| **Controller** | ESP32 GRBL (`AAS11B0081-CO_V1.01`) |
| **USB Interface** | CH340 USB-to-Serial (`1a86:7523`) @ **`460800` baud** |
| **Work Area** | `300 mm × 300 mm`, `bottom_left` origin |
| **Axes** | X / Y only (fixed-Z manual focus; `has_z: false`) |
| **Air Assist** | None (`air_assist: false` enforced on all recipes) |
| **Power & Motion** | `max_power: 1000`, up to `10000 mm/min`, `continuous_laser_mode: true` (`M4 S0` inline power) |

> **Upstream Device Profile:** The upstream Rayforge device profile (`device/device.yaml` and `device/dialect.yaml`) was also submitted in [`barebaric/rayforge` PR #903](https://github.com/barebaric/rayforge/pull/903). Once your installed version of Rayforge includes that PR, you can select **Wizmaker Wand 12W** directly in Rayforge's device wizard and only install the `materials/` and `recipes/` from this repo.

---

## Repository Contents

```text
rayforge-wizmaker-wand-12w/
├── config/
│   └── config.yaml                         # Sanitized Rayforge app preferences (theme, units, layout)
├── device/
│   ├── device.yaml                         # Upstream Rayforge device definition (PR #903)
│   └── dialect.yaml                        # Upstream Rayforge continuous-laser M4 dialect (PR #903)
├── machine/
│   ├── wizmaker-wand-12w.yaml              # Ready-to-use Rayforge user machine config
│   └── wizmaker-wand-12w-dialect.yaml      # Ready-to-use Rayforge custom dialect config
├── materials/
│   └── wizmaker-wand-12w/                  # Custom Rayforge Material Library (7 materials)
│       ├── __library__.yaml
│       ├── basswood.yaml
│       ├── delrin_pom.yaml
│       ├── kraft_paper.yaml
│       ├── mirror.yaml
│       ├── paulownia.yaml
│       ├── peacetree_leaves.yaml
│       └── pebbles.yaml
├── recipes/                                # Portable Rayforge recipes (Engrave, Vector Line, Cut)
├── docs/
│   └── wizmaker_wand_12w_material_parameters.md
├── backup.py                               # Sync & sanitize local Rayforge settings back to this repo
└── install.py                              # One-command installer / full new-system deployer (stdlib only)
```

---

## Quick Install / Deploy to a New System

Close Rayforge before deploying so it loads the new files cleanly on next launch.

```bash
git clone https://github.com/pghpete/rayforge-wizmaker-wand-12w.git
cd rayforge-wizmaker-wand-12w
```

Choose the deployment mode that fits your system:

```bash
# 1. Brand-new Linux system: install Rayforge (Flatpak) + restore full setup
#    (app preferences, machine, dialect, custom materials, and all recipes)
python3 install.py --install-app --full

# 2. Existing Rayforge install: restore full setup (machine + dialect + app config + materials + recipes)
python3 install.py --full

# 3. Materials & recipes only (keep your existing Rayforge machine & app preferences)
python3 install.py

# Preview any command without modifying files:
python3 install.py --full --dry-run
```

You can also target a specific Rayforge config folder manually:

```bash
python3 install.py --full --config-dir ~/.var/app/org.rayforge.rayforge/config/rayforge
```

*(When restoring `config.yaml`, `install.py` automatically saves any existing file to `config.yaml.pre-install.bak` first. `--install-app` uses Flatpak `--user` scope by default so no root/Polkit permissions are needed; pass `--flatpak-scope system` if you prefer a system-wide Flatpak install.)*

### Uninstall / Reset for Fresh Testing

Close Rayforge first, then remove either just the Wizmaker Wand 12W deployment or everything including the Flatpak app:

```bash
# Uninstall everything deployed by this repo (materials, recipes, machine, dialect, config),
# keeping the Rayforge app installed (restores config.yaml.pre-install.bak if present):
python3 install.py --uninstall

# Uninstall everything INCLUDING the Rayforge Flatpak app and ~/.var/app/org.rayforge.rayforge:
python3 install.py --uninstall-all

# Preview what would be removed without deleting anything:
python3 install.py --uninstall-all --dry-run
```

---

## Backing Up Your Local Rayforge Changes to GitHub

Whenever you tweak recipes, add custom materials, or change machine/app settings inside Rayforge, you can sync them straight back into this repository with `backup.py`:

> **Tip:** In Rayforge, make sure you click **Update** (or **Save** in the Recipe editor) after changing a recipe's settings so Rayforge writes your changes to disk before running `backup.py`.

```bash
cd rayforge-wizmaker-wand-12w

# Preview what will be synced (no files modified)
python3 backup.py --dry-run

# Sync local Rayforge settings into the repo (review with `git diff` before pushing)
python3 backup.py

# Or sync, commit, and push to GitHub in one command:
python3 backup.py --push -m "Update tuned birch and leather recipes"
```

### What `backup.py` Syncs & Sanitizes Automatically
- **App Preferences (`config/config.yaml`):** Backs up UI layout, units, canvas view options, DPI, and defaults while stripping local file paths (`last_opened_project`, `startup_project_path`) and consent timestamps, and pointing `machine` to `wizmaker-wand-12w`.
- **Machine & Dialect (`machine/`):** Backs up your active machine profile and dialect (speeds, acceleration, spot size, macros, WCS offsets, bidir offsets, etc.) while resetting runtime `machine_hours` to `0.0` and normalizing internal UIDs so they stay portable across machines.
- **Custom Materials (`materials/`):** Syncs all user material libraries and removes materials you deleted locally.
- **Recipes (`recipes/`):** Exports every local recipe with readable filenames (`*.yaml`), removes deleted recipes, and clears machine/head UUIDs so every recipe works cleanly on any new system.

---

## Manual Installation

### 1. Locate Your Rayforge Configuration Directory

| Platform / Package | Config Directory |
| :--- | :--- |
| **Linux (Flatpak — `org.rayforge.rayforge`)** | `~/.var/app/org.rayforge.rayforge/config/rayforge/` |
| **Linux (Native / AppImage)** | `~/.config/rayforge/` |
| **macOS** | `~/Library/Application Support/rayforge/` |
| **Windows** | `%APPDATA%\rayforge\` |

### 2. Copy the Files (with Rayforge closed)

1. **Custom Materials Library:** Copy the entire `materials/wizmaker-wand-12w/` folder into `<rayforge-config>/materials/wizmaker-wand-12w/`.
   > **Important:** Rayforge loads user materials from **subdirectories** inside `materials/` (each containing a `__library__.yaml` file). Keep the `wizmaker-wand-12w/` folder intact.
2. **Recipes:** Copy all `*.yaml` files from `recipes/` into `<rayforge-config>/recipes/`.
   > Recipes in this repo are **machine-agnostic** (`target_machine_id: null`), so they work immediately regardless of your local machine UUID.
3. **Machine & Dialect (optional, if not using built-in device wizard):**
   - Copy `machine/wizmaker-wand-12w-dialect.yaml` into `<rayforge-config>/dialects/`
   - Copy `machine/wizmaker-wand-12w.yaml` into `<rayforge-config>/machines/`

---

## Configuring Rayforge for the Wizmaker Wand 12W

### 1. Serial Port & Permissions

The Wizmaker Wand 12W uses a **CH340** USB-to-Serial chip (`1a86:7523`) at **`460800` baud**.

- **Linux:** Your user must have permission to open `/dev/ttyUSB0` (add your user to the `dialout` group on Fedora/Ubuntu/Debian or `uucp` on Arch, then log out and back in):
  ```bash
  sudo usermod -aG dialout "$USER"
  ```
- **Flatpak on Linux:** Ensure the Flatpak has serial device access (`--device=all`, which is enabled by default in `org.rayforge.rayforge`).
- **Windows / macOS:** Open **Machine Settings → Connection**, pick your `COMx` or `/dev/cu.usbserial-*` port, and verify baud rate is **`460800`**.

### 2. Verify Machine & Dialect Settings

In Rayforge **Preferences → Machines → Wizmaker Wand 12W**:
- **Driver:** `GrblSerialDriver`, baud `460800`, `poll_status_while_running: false`
- **Work Area:** `300 mm × 300 mm`, origin `Bottom Left`, home on start enabled
- **Laser Head:** `12 W`, `455 nm` diode, `0.04 mm × 0.04 mm` spot size, `max_power: 1000`
- **Dialect:** `Wizmaker Wand 12W` with `continuous_laser_mode: true`, `laser_on: M4 S0`, and inline `{s_command}` across `G0`/`G1`/`G2`/`G3`. This prevents GRBL motion-planner pauses and dark edge burns during fast raster engraving.

### 3. Using Recipes with Stock ("Show only compatible recipes")

When you click **Choose...** on a step in Rayforge, **"Show only compatible recipes"** is enabled by default and filters recipes by:
1. **Step Type** (`Engrave` for bitmap recipes; `Contour` / `Frame` / `Shrink Wrap` for vector line and cutting recipes)
2. **Stock Material** (matches the material assigned to a Stock item in your project)
3. **Stock Thickness** (cutting recipes match within their thickness range; engraving recipes match any thickness)

**To see compatible recipes automatically:**
1. Add a **Stock** item in your project.
2. Assign its **Material** (e.g., `Birch`, `Plywood`, `Leather`, or any of the 7 materials in the **Wizmaker Wand 12W** library such as `Basswood`, `Paulownia Wood`, `Kraft Paper`, etc.).
3. Set its **Thickness** (e.g., `3.0 mm` for 3 mm birch plywood, `1.0 mm` for 1 mm leather).
4. Open any step's settings and click **Recipe → Choose...** — only the matching Wand 12W recipes for that material, thickness, and operation will appear.

---

## How These Recipes Are Tuned for the Wand 12W

Based on Wizmaker's official 12W LightBurn parameter sheet ([docs/wizmaker_wand_12w_material_parameters.md](docs/wizmaker_wand_12w_material_parameters.md)) and adapted for Rayforge 1.14+:

- **M4 Dynamic Power (`power_mode: DYNAMIC`):** Scales laser power smoothly with head speed during acceleration and corners, pairing cleanly with `continuous_laser_mode: true`.
- **Speed-Matched Overscan:** Bitmap engraving (`EngraveStep`) uses explicit `OverscanTransformer` distances (`5.0 mm` at `10000 mm/min`, `4.5 mm` at `9000 mm/min`, `2.0 mm` at `3000 mm/min`, `1.0 mm` at `800 mm/min`) to keep scanline edges crisp at full speed.
- **Jarvis Dithering @ `0.08 mm`:** Bitmap recipes use `line_interval_mm: 0.08`, `sample_interval_mm: 0.08`, and `JARVIS_JUDICE_NINKE` serpentine dithering (~318 DPI), except **Pebbles** which uses `CONSTANT_POWER` threshold mode per Wizmaker's sheet.
- **No Motorized Z / No Air Assist:** Every multi-pass cut uses `z_step_down: 0.0`, and every recipe enforces `air_assist: false`.
- **Extra Practical Presets Included:**
  - **3 mm Birch Plywood** (available under both `Birch` and `Plywood` materials): Bitmap Engrave (`10000 mm/min @ 50%`), Vector Line (`1000 mm/min @ 20%`), and 3 mm Multi-Pass Cut (`400 mm/min @ 100%`, 3 passes for cleaner cuts through glue layers without air assist).
  - **1 mm Leather Workflow:** Surface Score (`3000 mm/min @ 18%`), Fine Line Vector Engrave (`3500 mm/min @ 25%`), Standard Vector Engrave (`2500 mm/min @ 32%`), and 1 mm Leather Cut (`700 mm/min @ 90%` to minimize edge charring compared to 100%).

---

## Material Coverage Summary (70 Recipes)

### Engraving (52 recipes — 26 Bitmap + 26 Vector Line / Score)
- **Woods:** Basswood, Pine, Birch, Plywood (Birch), Mahogany, Paulownia Wood, Bamboo, MDF
- **Paper & Organic:** Leather (Bitmap + 3 tuned Vector/Score presets), Denim, Felt Cloth, Kraft Paper, Office Paper, Carton / Cardboard, Peacetree Leaves, Rubber *(laser-safe only)*
- **Plastics:** Black Acrylic (Opaque PMMA), Delrin / POM *(laser-safe polymer — mapped from vendor's generic Plastic row)*
- **Metals, Glass & Stone:** Anodized Aluminum, Stainless Steel, Galvanized Iron / Steel `[Blacken Surface]`, Ceramics / Ceramic Tile `[Blacken Surface]`, Glass `[Blacken Surface]`, Mirror (Back Coating) `[Blacken Surface]`, Pebbles, Rock / Stone

### Cutting (18 recipes — Single-Pass & Multi-Pass)
- **Woods:** Basswood (`7 mm` 1-pass, `8 mm` 10-pass), Pine (`5 mm` 1-pass, `9 mm` 8-pass), Birch / Plywood (`3 mm` 3-pass), Paulownia Wood (`10 mm` 1-pass, `12 mm` 10-pass), Cork Wood (`16 mm` 8-pass), Bamboo (`5 mm` 1-pass), MDF (`3 mm` 8-pass)
- **Paper, Fabric & Leather:** Leather (`1 mm` 1-pass), Kraft Paper (`0.6 mm` 1-pass), Office Paper (`0.1 mm` 1-pass), Denim (`0.7 mm` 1-pass), Felt Cloth (`3 mm` 1-pass)
- **Plastics:** Black Acrylic / Opaque PMMA (`4 mm` 1-pass, `10 mm` 10-pass)

---

## Safety Notes

- **NEVER laser toxic or chlorinated/fluorinated plastics:** Do **not** cut or engrave **PVC, vinyl, faux leather containing PVC, ABS, polycarbonate, fiberglass, carbon fiber, or PTFE/Teflon**. Doing so releases corrosive hydrogen chloride / toxic fumes that endanger health and permanently destroy laser optics and rails.
- **Use laser-safe rubber only:** Only engrave natural or certified laser-safe stamp rubber — never chlorinated/neoprene/PVC rubber.
- **Ventilation required:** Always use active exhaust ventilation, especially for **Galvanized Iron/Steel** (zinc oxide fumes), **MDF**, **leather**, **acrylic**, and **rubber**.
- **`[Blacken Surface]` materials:** Ceramics, Ceramic Tile, Glass, Mirror backings, and Galvanized Iron require a sacrificial dark coating (e.g., black tempera paint, dry-erase marker, or laser marking spray) so the `455 nm` blue diode beam can absorb energy instead of reflecting or passing through.
- **No Air Assist:** Because the Wizmaker Wand 12W has no built-in air assist, never leave cutting jobs unattended, keep a fire-safe work surface under cutting pieces, and test on scrap first — faster multi-pass cuts often yield cleaner, less charred edges than slow single-pass cuts.
- **Eye Protection:** Always wear certified **`455 nm` (OD 6+)** laser safety goggles whenever the laser is powered on.

---

## License

MIT — see [LICENSE](LICENSE).
