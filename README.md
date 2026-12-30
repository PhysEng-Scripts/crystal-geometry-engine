# Crystal Geometry & Physical Properties Engine

A Python-based Materials Science toolkit designed to algorithmically calculate the Atomic Packing Factor (APF) and Theoretical Volume Density of pure metals, complete with 3D fractional-coordinate visualization.

## Core Capabilities
* **Data Pipeline:** Dynamically reads element parameters (Atomic Radius, Molar Mass, Structure) from a structured `.csv` database.
* **Mathematical Engine:** Computes theoretical density (g/cm³) and APF using dimensional analysis and Avogadro's constant.
* **3D Rendering:** Generates interactive 3D visualizations of FCC, BCC, HCP, and SC unit cells.

## Mathematical Architecture

Instead of hard-coding crystallographic coordinates, this engine uses mathematical logic to generate structures dynamically:

**Discrete Mathematics & Bitwise Logic**
To generate cubic unit cells (SC, BCC, FCC), the algorithm maps the 8 corners of a cube to binary coordinates (`000` to `111`). It uses bitwise right shift (`>>`) operators to extract spatial coordinates and mathematical filtering (`sum(a != b) == 1`) to guarantee edges are only drawn between corners that differ by a single spatial axis. 

**Continuous Mathematics & Trigonometry**
To generate Hexagonal Close-Packed (HCP) structures, the engine utilizes a unit circle. It divides the circle into 60-degree radian intervals and uses sine and cosine functions to calculate the exact fractional coordinates of the basal planes before projecting the interstitial atoms into the z = 0.5 plane.

## Database Schema
The engine relies on `pure_metals.csv` located in the root directory. The `pandas` pipeline requires the following exact headers to prevent `KeyError` exceptions:
* `Material`
* `Symbol`
* `Crystal Structure` (must be fcc, bcc, hcp, or sc)
* `Atomic Radius (Å)`
* `Molar Mass (g/mol)`

## Execution
**Dependencies:** 
See `requirements.txt` for external libraries (`pandas`, `matplotlib`). The script also leverages Python's built-in `math`, `itertools`, and `pathlib` libraries.

1. First, install the required third-party packages:
```bash
pip install -r requirements.txt
```
2. Run the script from the terminal:
```bash
python crystal_geometry.py
```
