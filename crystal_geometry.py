# Crystal Geometry Calculations
# This module provides functions to calculate various geometric properties of crystals, including lattice parameters, angles, and volume.
# It will also include functions to convert between different crystal systems and to visualize crystal structures.
# It will have two main inputs: the radius of the atoms and the type of crystal structure (e.g., face-centered cubic (fcc), body-centered cubic (bcc), hexagonal close-packed (hcp), simple cubic (sc)).

# IMPORT LIBRARIES
import matplotlib.pyplot as plt
import math
import pandas as pd
from pathlib import Path
from itertools import combinations


# VARIABLES AND CONSTANTS
N_A = 6.022e23 # Avogadro's number in atoms/mol
possible_structures = ["fcc", "bcc", "hcp", "sc"]
physics = {
    "fcc": {"atoms": 4, "coordination": 12},
    "bcc": {"atoms": 2, "coordination": 8},
    "hcp": {"atoms": 6, "coordination": 12},
    "sc": {"atoms": 1, "coordination": 6}
}

# FUNCTIONS

##############################################################################################################################################
# The following function calculates the atomic packing factor (APF) based on the crystal structure and the radius of the atoms. The APF is a measure of how efficiently the atoms are packed in the crystal structure.
###############################################################################################################################################

def calculate_crystal_properties(material: str, radius: float, structure_type: str, df: pd.DataFrame, physics_of_structures: dict = physics):
    '''
    INPUT: radius of the atoms (in angstroms), type of crystal structure (fcc, bcc, hcp, sc), df
    FUNCTIONALITY: Calculates the atomic packing factor (APF) based on the crystal structure and radius of the atoms, and if a material is provided, calculates the theoretical density of the material.
    OUTPUT: APF value (dimensionless), theoretical density (g/cm^3) if material is provided, otherwise None
    '''
    # Implementation for calculating atomic packing factor (apf) based on the crystal structure and radius of the atoms
    # The APF is calculated as the ratio of the volume occupied by atoms in the unit cell to the total volume of the unit cell.
    # All calculations are based on the geometry of the crystal structure and the radius of the atoms.
    # The radius is assumed to be in angstroms, and the output APF is dimensionless.
    # So the volume in angstroms^3 must be converted to cm^3 for density calculations afterwards.
    if structure_type in physics_of_structures:
        atoms = physics_of_structures[structure_type]["atoms"]
        atom_volume = (4/3) * math.pi * (radius ** 3)
        if structure_type == "hcp":
            # For hcp, the volume of the unit cell is calculated differently
            a = 2 * radius  # lattice parameter a
            c = (2*math.sqrt(6)/3)*a  # lattice parameter c for ideal hcp
            unit_cell_volume = (3 * math.sqrt(3) / 2) * (a ** 2) * c
        elif structure_type == "fcc" or structure_type == "bcc" or structure_type == "sc":
            if structure_type == "fcc":
                a = 2 * math.sqrt(2) * radius  # lattice parameter a for fcc
            elif structure_type == "bcc":
                a = (4 / math.sqrt(3)) * radius  # lattice parameter a for bcc
            elif structure_type == "sc":
                a = 2 * radius  # lattice parameter a for sc
            unit_cell_volume = a ** 3
        apf = (atoms * atom_volume) / unit_cell_volume
        
    ## If material is provided, calculate theoretical density
    if material is not None:
        # Assuming the material is in the dataset and has a molar mass
        molar_mass = df.loc[df["Material"] == material, "Molar Mass (g/mol)"].values[0]
        volume_density = (atoms * molar_mass) / (N_A * unit_cell_volume * 1e-24)  # Convert to g/cm^3
        return apf, volume_density
    else:
        return apf, None


#############################################################################################################################################
# The following functions are used to define the geometry of the crystal structures, including the edges of a cube and the geometry of a hexagonal prism. These functions are used in the visualization of the crystal structures.
#############################################################################################################################################

def _cube_edges():
    """Return the twelve edges of a unit cube as pairs of corner indexes."""
    edges = []
    for first, second in combinations(range(8), 2):
        first_bits = [(first >> axis) & 1 for axis in range(3)]
        second_bits = [(second >> axis) & 1 for axis in range(3)]
        if sum(a != b for a, b in zip(first_bits, second_bits)) == 1:
            edges.append((first, second))
    return edges


def _hexagonal_prism_geometry():
    """Return points, vertex indexes, and edges for a hexagonal prism."""
    angles = [math.radians(60 * index) for index in range(6)]
    bottom = [(math.cos(angle), math.sin(angle), 0) for angle in angles]
    top = [(x, y, 1) for x, y, _ in bottom]
    points = bottom + top
    edges = [(index, (index + 1) % 6) for index in range(6)]
    edges += [(index + 6, ((index + 1) % 6) + 6) for index in range(6)]
    edges += [(index, index + 6) for index in range(6)]
    return points, list(range(12)), edges


def get_crystal_geometry(structure_type: str):
    """
    Return the fractional-coordinate points, cell vertices, and cell edges.

    The returned coordinates are normalized to a unit cubic cell for SC, BCC,
    and FCC. HCP uses a regular hexagonal prism with unit height.
    """
    structure_type = structure_type.strip().lower()
    if structure_type not in possible_structures:
        raise ValueError(
            f"Unknown crystal structure '{structure_type}'. "
            f"Expected one of: {', '.join(possible_structures)}."
        )

    cube_vertices = [
        (x, y, z) for z in (0, 1) for y in (0, 1) for x in (0, 1)
    ]
    cube_edges = _cube_edges()

    if structure_type == "sc":
        points = cube_vertices
        vertex_indexes = list(range(8))
        edges = cube_edges
    elif structure_type == "bcc":
        points = cube_vertices + [(0.5, 0.5, 0.5)]
        vertex_indexes = list(range(8))
        edges = cube_edges
    elif structure_type == "fcc":
        face_centers = [
            (0.5, 0.5, 0),
            (0.5, 0.5, 1),
            (0.5, 0, 0.5),
            (0.5, 1, 0.5),
            (0, 0.5, 0.5),
            (1, 0.5, 0.5),
        ]
        points = cube_vertices + face_centers
        vertex_indexes = list(range(8))
        edges = cube_edges
    else:
        points, vertex_indexes, edges = _hexagonal_prism_geometry()
        # Three atoms in the middle layer complete the conventional HCP cell.
        points += [
            (0, 0, 0.5),
            (math.sqrt(3) / 2, 0.5, 0.5),
            (-math.sqrt(3) / 2, 0.5, 0.5),
        ]

    return points, vertex_indexes, edges


def visualize_crystal_structure(structure_type: str):
    '''
    INPUT: type of crystal structure (fcc, bcc, hcp, sc)
    FUNCTIONALITY: Visualizes the crystal structure using matplotlib
    OUTPUT: None (displays a plot)
    '''
    points, vertex_indexes, edges = get_crystal_geometry(structure_type)
    fig = plt.figure()
    ax = fig.add_subplot(111, projection="3d")

    vertex_set = set(vertex_indexes)
    lattice_points = [
        point for index, point in enumerate(points) if index not in vertex_set
    ]
    if lattice_points:
        ax.scatter(
            *zip(*lattice_points),
            color="tab:blue",
            edgecolors="white",
            linewidths=0.8,
            s=90,
            label="Lattice points",
        )

    vertices = [points[index] for index in vertex_indexes]
    ax.scatter(
        *zip(*vertices),
        color="gold",
        edgecolors="black",
        linewidths=1.2,
        s=130,
        depthshade=False,
        label="Cell vertices",
        zorder=3,
    )

    for start, end in edges:
        ax.plot(
            [points[start][0], points[end][0]],
            [points[start][1], points[end][1]],
            [points[start][2], points[end][2]],
            color="dimgray",
            linewidth=1.2,
            alpha=0.85,
        )

    structure_type = structure_type.strip().lower()
    ax.set_title(f"{structure_type.upper()} Crystal Structure")
    ax.set_xlabel("X-axis")
    ax.set_ylabel("Y-axis")
    ax.set_zlabel("Z-axis")
    ax.set_box_aspect((1, 1, 1))
    ax.legend(loc="upper left")
    plt.show()

#############################################################################################################################################
# The following functions are used to get user input for the material, atom radius, and crystal structure. The user can choose to enter the atom radius and crystal structure manually or select a material from a predefined dataset. The functions validate the inputs and return the necessary values for further calculations.
#############################################################################################################################################


def get_user_input(df: pd.DataFrame):
    '''
    INPUT: None
    FUNCTIONALITY: Prompts the user for material, atom radius, and crystal structure
    OUTPUT: material (str), atom_radius (float), crystal_structure (str)
    '''

    while True:
        try:
            manual_inputs = input("Do you want to enter the atom radius and crystal structure manually? (yes/no): ").strip().lower()
            if manual_inputs not in ["yes", "no"]:
                print("Invalid input. Please enter 'yes' or 'no'.")
                continue
            if manual_inputs == "no":
                material = input("Enter the material name: ")
                if material.strip() == "":
                    print("Material name cannot be empty. Please enter a valid material name.")
                    continue
                if material not in df["Material"].values:
                    print(f"Material '{material}' not found in the dataset. Please enter a valid material name.")
                    continue
                else:
                    atom_radius = df.loc[df["Material"] == material, "Atomic Radius (Å)"].values[0]
                    crystal_structure = df.loc[df["Material"] == material, "Crystal Structure"].values[0].strip().lower()
                    if crystal_structure not in possible_structures:
                        print(f"Invalid crystal structure type for {material}. Please check the dataset.")
                        continue
                    else:
                        return material, atom_radius, crystal_structure
            else:
                atom_radius = float(input("Enter the radius of the atoms (in angstroms): "))
                crystal_structure = input("Enter the type of crystal structure (fcc, bcc, hcp, sc): ").strip().lower()
                if crystal_structure not in possible_structures:
                    print("Invalid crystal structure type. Please enter a valid structure type.")
                    continue
                else:
                    return None, atom_radius, crystal_structure

        except ValueError:
            print("Invalid input. Please enter numeric values for the atom radius and valid strings for the crystal structure or the material.")


##############################################################################################################################################
# The following function is the main entry point of the program. It reads the dataset of pure metals, prompts the user for input, calculates the atomic packing factor (APF), and visualizes the crystal structure.
##############################################################################################################################################

def main():
    current_dir = Path(__file__).parent
    csv_path = current_dir / "pure_metals.csv"
    df = pd.read_csv(csv_path)
    material, atom_radius, crystal_structure = get_user_input(df)
    calculated_apf, calculated_density = calculate_crystal_properties(material, atom_radius, crystal_structure, df)
    if calculated_apf is not None:
        print(f"The atomic packing factor (APF) for {crystal_structure.upper()} structure with atom radius {atom_radius} Å is: {calculated_apf:.4f}")
        if calculated_density is not None:
            print(f"The density for {crystal_structure.upper()} structure with atom radius {atom_radius} Å is: {calculated_density:.20f} g/cm^3")
        visualize_crystal_structure(crystal_structure)
    else:
        print("Could not calculate APF. Please check the inputs.")



##############################################################################################################################################################
# MAIN PROGRAM
###############################################################################################################################################################

if __name__ == "__main__":
    main()
    
    