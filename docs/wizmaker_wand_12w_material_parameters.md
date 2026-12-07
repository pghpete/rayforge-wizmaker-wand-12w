# Wizmaker Wand 12W Material Parameters (LightBurn Reference)

* **Laser Module:** 12W Blue-Light Diode (455 nm)
* **Default Line Interval (Bitmap):** `0.08 mm` (~318 DPI)
* **Default Image Mode:** `Jarvis` (dithered) unless noted (`Thresholds` for pebbles)

---

## 1. Engraving Parameters

| Material | Mode | Line Interval (mm) | Speed (mm/min) | Max Power | Image Mode | Blacken Surface? | Passes |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Basswood** | Bitmap | 0.08 | 10000 | 55% | Jarvis | No | 1 |
| **Basswood** | Vector Line | — | 1000 | 15% | Line | No | 1 |
| **Pine** | Bitmap | 0.08 | 10000 | 80% | Jarvis | No | 1 |
| **Pine** | Vector Line | — | 1000 | 50% | Line | No | 1 |
| **Birch** | Bitmap | 0.08 | 10000 | 50% | Jarvis | No | 1 |
| **Birch** | Vector Line | — | 1000 | 20% | Line | No | 1 |
| **Mahogany** | Bitmap | 0.08 | 10000 | 80% | Jarvis | No | 1 |
| **Mahogany** | Vector Line | — | 1000 | 40% | Line | No | 1 |
| **Paulownia Wood** | Bitmap | 0.08 | 10000 | 65% | Jarvis | No | 1 |
| **Paulownia Wood** | Vector Line | — | 1000 | 15% | Line | No | 1 |
| **Bamboo** | Bitmap | 0.08 | 9000 | 80% | Jarvis | No | 1 |
| **Bamboo** | Vector Line | — | 1000 | 45% | Line | No | 1 |
| **Leather** | Bitmap | 0.08 | 10000 | 20% | Jarvis | No | 1 |
| **Denim** | Bitmap | 0.08 | 10000 | 80% | Jarvis | No | 1 |
| **Ceramics** | Bitmap | 0.08 | 800 | 80% | Jarvis | Yes | 1 |
| **Ceramics** | Vector Line | — | 600 | 80% | Line | Yes | 1 |
| **Ceramic Tile** | Bitmap | 0.08 | 800 | 80% | Jarvis | Yes | 1 |
| **Ceramic Tile** | Vector Line | — | 600 | 80% | Line | Yes | 1 |
| **Alumina (Anodized)** | Bitmap | 0.08 | 3000 | 80% | Jarvis | No | 1 |
| **Alumina (Anodized)** | Vector Line | — | 1000 | 80% | Line | No | 1 |
| **Glass** | Bitmap | 0.08 | 3000 | 80% | Jarvis | Yes | 1 |
| **Glass** | Vector Line | — | 1000 | 80% | Line | Yes | 1 |
| **Black Acrylic** | Bitmap | 0.08 | 10000 | 70% | Jarvis | No | 1 |
| **Black Acrylic** | Vector Line | — | 1000 | 20% | Line | No | 1 |
| **Plastic** *(see safety note)* | Bitmap | 0.08 | 10000 | 80% | Jarvis | No | 1 |
| **Plastic** *(see safety note)* | Vector Line | — | 1000 | 20% | Line | No | 1 |
| **Kraft Paper** | Bitmap | 0.08 | 10000 | 80% | Jarvis | No | 1 |
| **Kraft Paper** | Vector Line | — | 1000 | 15% | Line | No | 1 |
| **Office Paper** | Bitmap | 0.08 | 10000 | 70% | Jarvis | No | 1 |
| **Carton / Cardboard** | Bitmap | 0.08 | 10000 | 60% | Jarvis | No | 1 |
| **Carton / Cardboard** | Vector Line | — | 1000 | 15% | Line | No | 1 |
| **MDF** | Bitmap | 0.08 | 10000 | 55% | Jarvis | No | 1 |
| **MDF** | Vector Line | — | 1000 | 15% | Line | No | 1 |
| **Stainless Steel** | Bitmap | 0.08 | 3000 | 80% | Jarvis | No | 1 |
| **Stainless Steel** | Vector Line | — | 500 | 80% | Line | No | 1 |
| **Peacetree Leaves** | Bitmap | 0.08 | 10000 | 70% | Jarvis | No | 1 |
| **Peacetree Leaves** | Vector Line | — | 1000 | 20% | Line | No | 1 |
| **Rubber** | Bitmap | 0.08 | 10000 | 40% | Jarvis | No | 1 |
| **Rubber** | Vector Line | — | 1000 | 10% | Line | No | 1 |
| **Felt Cloth** | Bitmap | 0.08 | 10000 | 80% | Jarvis | No | 1 |
| **Felt Cloth** | Vector Line | — | 1000 | 25% | Line | No | 1 |
| **Pebbles** | Bitmap | 0.08 | 800 | 80% | Thresholds | No | 1 |
| **Pebbles** | Vector Line | — | 500 | 100% | Line | No | 1 |
| **Mirrors (Back Coating)** | Bitmap | 0.08 | 10000 | 80% | Jarvis | Yes | 1 |
| **Mirrors (Back Coating)** | Vector Line | — | 1000 | 25% | Line | No | 1 |
| **Rock / Stone** | Bitmap | 0.08 | 10000 | 55% | Jarvis | No | 1 |
| **Rock / Stone** | Vector Line | — | 1000 | 25% | Line | No | 1 |
| **Galvanized Iron** | Bitmap | 0.08 | 800 | 80% | Jarvis | Yes | 1 |
| **Galvanized Iron** | Vector Line | — | 500 | 80% | Line | Yes | 1 |

---

## 2. Cutting Parameters

| Material | Pass Strategy | Thickness | Speed (mm/min) | Max Power | Passes |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Basswood** | Single Pass | 7 mm | 110 | 100% | 1 |
| **Basswood** | Multi-Pass | 8 mm | 500 | 100% | 10 |
| **Pine** | Single Pass | 5 mm | 150 | 100% | 1 |
| **Pine** | Multi-Pass | 9 mm | 400 | 100% | 8 |
| **Paulownia Wood** | Single Pass | 10 mm | 130 | 100% | 1 |
| **Paulownia Wood** | Multi-Pass | 12 mm | 500 | 100% | 10 |
| **Cork Wood** | Multi-Pass *(listed as "one pass" in header, 8 passes in column)* | 16 mm | 1000 | 100% | 8 |
| **Bamboo** | Single Pass | 5 mm | 120 | 100% | 1 |
| **Leather** | Single Pass | 1 mm | 700 | 100% | 1 |
| **Kraft Paper** | Single Pass | 0.6 mm | 1200 | 100% | 1 |
| **MDF** | Multi-Pass *(listed as "one pass" in header, 8 passes in column)* | 3 mm | 1000 | 100% | 8 |
| **Office Paper** | Single Pass | 0.1 mm | 2000 | 100% | 1 |
| **Denim** | Single Pass | 0.7 mm | 1000 | 100% | 1 |
| **Black Acrylic** | Single Pass | 4 mm | 100 | 100% | 1 |
| **Black Acrylic** | Multi-Pass | 10 mm | 300 | 100% | 10 |
| **Felt Cloth** | Single Pass | 3 mm | 300 | 100% | 1 |

---

## 3. Notes for Rayforge Recipe Conversion

* **1 mm Leather Alignment:** Wizmaker's official cut spec for **1 mm Leather** is `700 mm/min` at `100%` power (1 pass)—very close to the `600–800 mm/min` @ `80%–85%` starting point discussed earlier (testing `700 mm/min` @ `85%–95%` first avoids excess charring on yellow-ochre leather). Wizmaker's sheet omits a Vector Line entry for Leather and lists `10000 mm/min` @ `20%` for Bitmap engraving.
* **Generic "Plastic" Entry:** When generating Rayforge recipes, skip or rename the generic `Plastic` row (`10000 mm/min` @ `80%` bitmap, `1000 mm/min` @ `20%` vector) to safe laserable polymers only (such as Delrin/POM or laser-safe acrylic), and never cut or engrave PVC or vinyl.
* **Blacken Surface Flag:** Materials marked `Blacken Surface: Yes` (Ceramics, Ceramic Tile, Glass, Mirror backings, Galvanized Iron) require a sacrificial dark coating (tempera paint, dry-erase marker, or laser marking spray) so the 455 nm blue diode can absorb energy.