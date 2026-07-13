# paper-SIC-vs-FLAC
Input files and post-processing scripts for the paper **"Numerical Evaluation of Salt Cavern Closure under Varying Depth, Geometry, and Cavern Pressure: FLAC vs. SafeInCave"**.

The repository collects the FLAC2D and SafeInCave (SIC) models used to compare salt-cavern closure predictions for a base cavern and three parameter variations: cavern depth, cavern radius/geometry, and cavern pressure. It also includes a smaller cylindrical-hole benchmark used to compare elastic and creep responses before running the cavern-scale cases.

## Repository layout

```text
.
|-- Benchmark/
|   |-- FLAC2D/        # Cylindrical-hole elastic and creep benchmark inputs
|   `-- SafeInCave/    # Matching SIC benchmark scripts and Gmsh mesh
`-- Cavern_Model/
    |-- FLAC2D/        # FLAC2D cavern models for the base and sensitivity cases
    `-- SafeInCave/    # SIC cavern models, meshes, and post-processing scripts
```

## Cases

| Case | FLAC2D input | SafeInCave folder | Main variation |
| --- | --- | --- | --- |
| Benchmark elastic | `Benchmark/FLAC2D/cylindrical_hole_Elastic_SI_unit.dat` | `Benchmark/SafeInCave/main_elastic.py` | Elastic cylindrical-hole response |
| Benchmark creep | `Benchmark/FLAC2D/cylindrical_hole_Creep.dat` | `Benchmark/SafeInCave/main_creep.py` | Creep cylindrical-hole response |
| Base cavern | `Cavern_Model/FLAC2D/base_cav_3parts.dat` | `Cavern_Model/SafeInCave/base_cavern/` | Reference cavern geometry and pressure |
| Case 1 | `Cavern_Model/FLAC2D/case1_cav_3parts_depth_max.dat` | `Cavern_Model/SafeInCave/case1_cavern_depth_max/` | Deeper cavern |
| Case 2 | `Cavern_Model/FLAC2D/case2_cav_3parts_radius_max.dat` | `Cavern_Model/SafeInCave/case2_cavern_radius_max/` | Larger-radius cavern geometry |
| Case 3 | `Cavern_Model/FLAC2D/case3_cav_3parts_P0_max.dat` | `Cavern_Model/SafeInCave/case3_cavern_P0_max/` | Higher cavern pressure |

The cavern models represent an axisymmetric three-layer system with overburden, caprock, and salt. In the SIC cases, each cavern folder contains two Gmsh meshes:

- `grids/grid_no_cavern/`: intact domain used for the initial stress/settlement stage.
- `grids/grid_with_cavern/`: excavated cavern domain used for the operation/creep stage.

## Model summary

The cavern-scale workflows follow the same broad sequence in both tools:

1. Build or load an axisymmetric cavern model with overburden, caprock, and salt regions.
2. Assign elastic properties to all regions and creep properties to the salt.
3. Establish the initial geostatic stress state under gravity.
4. Excavate the cavern and apply internal cavern pressure.
5. Run the creep/operation stage and track cavern closure.

The SIC cavern scripts solve an initial-stress stage on the intact mesh, interpolate the resulting stress field to the cavern mesh, then run a one-year operation stage. The scripts write displacement, strain, stress, mean stress, and von Mises stress fields under each case's `output/` directory.

The FLAC2D cavern inputs save intermediate model states and export cavern-closure histories as CSV files, for example `CavernsClosure_Base.csv`, `CavernsClosure_Depth.csv`, `CavernsClosure_Radius.csv`, and `CavernsClosure_P0.csv`.

## Running the SafeInCave cases

Run each SIC case from its own directory so relative paths to `grids/` and `output/` resolve correctly:

```bash
cd Cavern_Model/SafeInCave/base_cavern
python main.py

cd ../case1_cavern_depth_max
python main.py
```

Repeat the same pattern for `case2_cavern_radius_max` and `case3_cavern_P0_max`.

After a SIC cavern run, the plotting scripts can extract CSV data and generate quick comparison plots:

```bash
python plot_closure_csv.py
python plot_disp_csv.py
```

These scripts read XDMF output from `output/case_0/operation/` and write derived files such as:

- `closure.csv`
- `volume.csv`
- `u_data.csv`

## Running the FLAC2D cases

The FLAC2D inputs are standalone `.dat` files intended to be opened and run in FLAC2D:

```text
Cavern_Model/FLAC2D/base_cav_3parts.dat
Cavern_Model/FLAC2D/case1_cav_3parts_depth_max.dat
Cavern_Model/FLAC2D/case2_cav_3parts_radius_max.dat
Cavern_Model/FLAC2D/case3_cav_3parts_P0_max.dat
```

The scripts configure axisymmetric mechanical/creep models, assign the rock properties, solve the initial elastic equilibrium, excavate the cavern, apply the selected cavern pressure, activate creep, and export closure histories.

## Dependencies

The FLAC2D cases require a working FLAC2D installation.

The SIC cases require SafeInCave and its Python/FEniCSx stack. The scripts import:

- `safeincave`
- `dolfinx`
- `petsc4py`
- `mpi4py`
- `torch`
- `numpy`
- `matplotlib` for post-processing plots

The provided `.msh` files are committed, so Gmsh is not required unless the geometries are changed and the meshes need to be regenerated.

## Notes

- Output folders and generated solver files are intentionally not part of the repository.
- The case folders use relative paths; run scripts from the folder where each `main.py` or plotting script lives.
- Some plotting scripts currently assume the SIC case output path `output/case_0/operation/`.
- The README describes the scripts as provided in this repository; check the manuscript for the final paper figures, discussion, and citation details.
