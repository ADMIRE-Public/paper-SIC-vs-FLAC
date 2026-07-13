import safeincave as sf
from safeincave.Utils import hour, day, GPa, MPa, create_field_elems
import safeincave.MomentumBC as momBC
from petsc4py import PETSc
from dolfinx import fem, io
import torch as to
import numpy as np
import os

GRAVITY = -9.81


def interpolate_dg0_tensor_between_meshes(
    sigma_A: fem.Function,
    mesh_B,
    padding: float = 1.0e-8,
) -> fem.Function:
    """
    Interpolate a DG0 tensor-valued stress field from mesh A to mesh B.

    Parameters
    ----------
    sigma_A
        Stress field defined on mesh A, e.g. DG0 tensor field.
    mesh_B
        Target mesh.
    padding
        Bounding-box padding used when locating interpolation points from mesh B
        inside mesh A. Increase this slightly if the two geometries differ
        a little near the boundary.

    Returns
    -------
    sigma_B
        Interpolated stress field on mesh B.
    """

    V_A = sigma_A.function_space
    mesh_A = V_A.mesh

    gdim_A = mesh_A.geometry.dim
    gdim_B = mesh_B.geometry.dim

    if gdim_A != gdim_B:
        raise ValueError("mesh_A and mesh_B must have the same geometric dimension.")

    # Tensor-valued DG0 space on mesh B.
    # For a 3D stress tensor this gives shape=(3, 3).
    V_B = fem.functionspace(mesh_B, ("DG", 0, (gdim_B, gdim_B)))

    sigma_B = fem.Function(V_B)
    sigma_B.name = "sigma_B"

    # Cells of the target mesh B on this MPI rank, including ghosts.
    tdim_B = mesh_B.topology.dim
    cell_map_B = mesh_B.topology.index_map(tdim_B)
    num_cells_B = cell_map_B.size_local + cell_map_B.num_ghosts
    cells_B = np.arange(num_cells_B, dtype=np.int32)

    # Build data needed to evaluate sigma_A at interpolation points of V_B.
    interpolation_data = fem.create_interpolation_data(
        V_B,
        V_A,
        cells_B,
        padding=padding,
    )
    # Interpolate from mesh A to mesh B.
    sigma_B.interpolate_nonmatching(
        sigma_A,
        cells_B,
        interpolation_data,
    )
    sigma_B.x.scatter_forward()

    return sigma_B



def solve_initial_stress(case_name="case_0"):
    print()
    print(" SOLVING SETTLEMENT STAGE")
    print()
    # Define equilibrium time controller
    tc_eq = sf.TimeControllerParabolic(n_time_steps=2,
										initial_time=0.0,
										final_time=1,
										time_unit="year")
    
    # Read grid
    grid_path = os.path.join("grids", "grid_no_cavern")
    grid = sf.GridHandlerGMSH("geom", grid_path)

    # Define material properties
    mat = sf.Material(grid.n_elems)
    
    # Extract region indices
    ind_salt = grid.region_indices["SALT"]
    ind_cap = grid.region_indices["CAPROCK"]
    ind_ovb = grid.region_indices["OVERBURDEN"]

    # Set material density
    salt_density = 2169.11
    cap_density = 2568.01
    ovb_density = 2050.56
    rho = to.ones(grid.n_elems, dtype=to.float64)
    rho[ind_salt] = salt_density
    rho[ind_cap] = cap_density
    rho[ind_ovb] = ovb_density
    mat.set_density(rho)
    
    # Constitutive model
    E0 = to.ones(grid.n_elems, dtype=to.float64)
    E0[ind_salt] = 24.35 * GPa
    E0[ind_cap] = 40.90 * GPa
    E0[ind_ovb] = 7.38 * GPa
    nu0 = to.ones(grid.n_elems, dtype=to.float64)
    nu0[ind_salt] = 0.18
    nu0[ind_cap] = 0.33
    nu0[ind_ovb] = 0.24
    spring_0 = sf.Spring(E0, nu0, "spring")

    # Create constitutive model
    mat.add_to_elastic(spring_0)

    # --------------------------------
    # Equilibrium Boundary Conditions
    # --------------------------------
    bc_bottom = momBC.DirichletBC(
        boundary_name="BOTTOM",
        component=2,
        values=[0.0, 0.0],
        time_values=[0.0, tc_eq.t_final]
    )
    bc_outer_x = momBC.DirichletBC(
        boundary_name="OUTER",
        component=0,
        values=[0.0, 0.0],
        time_values=[0.0, tc_eq.t_final]
    )
    bc_outer_y = momBC.DirichletBC(
        boundary_name="OUTER",
        component=1,
        values=[0.0, 0.0],
        time_values=[0.0, tc_eq.t_final]
    )
    bc_side_x = momBC.DirichletBC(
        boundary_name="SIDE_X",
        component=0,
        values=[0.0, 0.0],
        time_values=[0.0, tc_eq.t_final]
    )
    bc_side_y = momBC.DirichletBC(
        boundary_name="SIDE_Y",
        component=1,
        values=[0.0, 0.0],
        time_values=[0.0, tc_eq.t_final]
    )
    bcs = momBC.BcHandler()
    bcs.add_boundary_condition(bc_bottom)
    bcs.add_boundary_condition(bc_outer_x)
    bcs.add_boundary_condition(bc_outer_y)
    bcs.add_boundary_condition(bc_side_x)
    bcs.add_boundary_condition(bc_side_y)


    # Define momentum equation
    # mom_eq = sf.LinearMomentum(grid, theta=0.0)
    mom_eq = sf.LinearMomentumMixed(grid, theta=0.0)

    # Define solver
    mom_solver = PETSc.KSP().create(grid.mesh.comm)
    mom_solver.setType("gmres")
    mom_solver.getPC().setType("asm")
    mom_solver.setTolerances(rtol=1e-12, max_it=100)
    mom_eq.set_solver(mom_solver)

    # Set constitutive model
    mom_eq.set_material(mat)

    # Set body forces
    g_vec = [0.0, 0.0, GRAVITY]
    mom_eq.build_body_force(g_vec)

    # Set initial temperature field
    T0_field = 326 * to.ones(mom_eq.n_elems)
    mom_eq.set_T0(T0_field)
    mom_eq.set_T(T0_field)

    # Set boundary conditions
    mom_eq.set_boundary_conditions(bcs)

    # Define output folder
    output_folder = os.path.join("output", case_name)

    # Output (equilibrium)
    output_mom = sf.SaveFields(mom_eq)
    output_mom.set_output_folder(os.path.join(output_folder, "equilibrium"))
    output_mom.add_output_field("u", "Displacement (m)")
    output_mom.add_output_field("eps_tot", "Total strain (-)")
    output_mom.add_output_field("sig", "Stress (Pa)")
    output_mom.add_output_field("p_elems", "Mean stress (Pa)")
    output_mom.add_output_field("q_elems", "Von Mises stress (Pa)")
    outputs = [output_mom]

    sim = sf.Simulator_M(mom_eq, tc_eq, outputs, compute_elastic_response=True)
    sim.run()
    
    return mom_eq.sig




def solve_operation(case_name, stress_settlement_0):
    print()
    print(" SOLVING OPERATION STAGE")
    print()
    # Time settings
    tc_op = sf.TimeControllerParabolic(n_time_steps=20,
                                                initial_time=0.0,
                                                final_time=1,
                                                time_unit="year")

    # Read grid
    grid_path = os.path.join("grids", "grid_with_cavern")
    grid = sf.GridHandlerGMSH("geom", grid_path)
    
    # Extract region indices
    ind_salt = grid.region_indices["SALT"]
    ind_cap = grid.region_indices["CAPROCK"]
    ind_ovb = grid.region_indices["OVERBURDEN"]

    # Define material properties
    mat = sf.Material(grid.n_elems)

    # Set material density
    salt_density = 2169.11
    cap_density = 2568.01
    ovb_density = 2050.56
    rho = to.ones(grid.n_elems, dtype=to.float64)
    rho[ind_salt] = salt_density
    rho[ind_cap] = cap_density
    rho[ind_ovb] = ovb_density
    mat.set_density(rho)
    
    # Constitutive model
    E0 = to.ones(grid.n_elems, dtype=to.float64)
    E0[ind_salt] = 24.35 * GPa
    E0[ind_cap] = 40.90 * GPa
    E0[ind_ovb] = 7.38 * GPa
    nu0 = to.ones(grid.n_elems, dtype=to.float64)
    nu0[ind_salt] = 0.18
    nu0[ind_cap] = 0.33
    nu0[ind_ovb] = 0.24
    spring_0 = sf.Spring(E0, nu0, "spring")

    # Create constitutive model
    mat.add_to_elastic(spring_0)

    # Add creep to the momentum equation
    A = to.zeros(grid.n_elems, dtype=to.float64)
    A[ind_salt] = 4.51e-33
    Q = 104747.93 * to.ones(grid.n_elems, dtype=to.float64)                                             
    n = 5.5 * to.ones(grid.n_elems, dtype=to.float64)
    creep_0 = sf.DislocationCreep(A, Q, n, "creep_0")
    mat.add_to_non_elastic(creep_0)

    # --------------------------------
    # Equilibrium Boundary Conditions
    # --------------------------------
    bc_bottom = momBC.DirichletBC(
        boundary_name="BOTTOM",
        component=2,
        values=[0.0, 0.0],
        time_values=[0.0, tc_op.t_final]
    )
    bc_outer_x = momBC.DirichletBC(
        boundary_name="OUTER",
        component=0,
        values=[0.0, 0.0],
        time_values=[0.0, tc_op.t_final]
    )
    bc_outer_y = momBC.DirichletBC(
        boundary_name="OUTER",
        component=1,
        values=[0.0, 0.0],
        time_values=[0.0, tc_op.t_final]
    )
    bc_side_x = momBC.DirichletBC(
        boundary_name="SIDE_X",
        component=0,
        values=[0.0, 0.0],
        time_values=[0.0, tc_op.t_final]
    )
    bc_side_y = momBC.DirichletBC(
        boundary_name="SIDE_Y",
        component=1,
        values=[0.0, 0.0],
        time_values=[0.0, tc_op.t_final]
    )
    # Define cavern pressure (3420 psi)
    psi = 6894.757
    P_psi = 3420*psi
    bc_cavwall = momBC.NeumannBC(
        boundary_name="CAVWALL",
        direction=2,
        density=0.0,
        ref_pos=0.0,
        values=[P_psi, P_psi],
        time_values=[0.0, tc_op.t_final],
        g=GRAVITY
    )
    bcs = momBC.BcHandler()
    bcs.add_boundary_condition(bc_bottom)
    bcs.add_boundary_condition(bc_outer_x)
    bcs.add_boundary_condition(bc_outer_y)
    bcs.add_boundary_condition(bc_side_x)
    bcs.add_boundary_condition(bc_side_y)
    bcs.add_boundary_condition(bc_cavwall)

    # Define momentum equation
    # mom_eq = sf.LinearMomentum(grid, theta=0.0)
    mom_eq = sf.LinearMomentumMixed(grid, theta=0.0, stab_scaling=1.0)

    # Define solver
    mom_solver = PETSc.KSP().create(grid.mesh.comm)
    mom_solver.setType("gmres")
    mom_solver.getPC().setType("asm")
    mom_solver.setTolerances(rtol=1e-12, max_it=100)
    mom_eq.set_solver(mom_solver)


    # Set constitutive model
    mom_eq.set_material(mat)

    # Set body forces
    g = -9.81
    g_vec = [0.0, 0.0, g]
    mom_eq.build_body_force(g_vec)

    # Set initial temperature field
    T0_field = 326 * to.ones(mom_eq.n_elems)
    mom_eq.set_T0(T0_field)
    mom_eq.set_T(T0_field)

    # Set boundary conditions
    mom_eq.set_boundary_conditions(bcs)

    # Set initial stress
    stress_0 = interpolate_dg0_tensor_between_meshes(
        sigma_A = stress_settlement_0,
        mesh_B = grid.mesh,
        padding = 1e-7
    )
    stress_0_np = stress_0.x.array[:].reshape((-1, 3, 3))
    stress_0_to = to.Tensor(stress_0_np)
    
    stress_0_to[ind_salt,0,0] = stress_0_to[ind_salt,2,2]
    stress_0_to[ind_salt,1,1] = stress_0_to[ind_salt,2,2]
    stress_0_to[ind_salt,0,1] = 0.0
    stress_0_to[ind_salt,0,2] = 0.0
    stress_0_to[ind_salt,1,2] = 0.0
    stress_0_to[ind_salt,1,0] = 0.0
    stress_0_to[ind_salt,2,0] = 0.0
    stress_0_to[ind_salt,2,1] = 0.0

    mom_eq.apply_initial_stress(stress_0_to)

    # Output (equilibrium)
    output_mom = sf.SaveFields(mom_eq)
    output_mom.set_output_folder(os.path.join("output", case_name, "operation"))
    output_mom.add_output_field("u", "Displacement (m)")
    output_mom.add_output_field("eps_tot", "Total strain (-)")
    output_mom.add_output_field("sig", "Stress (Pa)")
    output_mom.add_output_field("p_elems", "Mean stress (Pa)")
    output_mom.add_output_field("q_elems", "Von Mises stress (Pa)")
    outputs = [output_mom]

    sim = sf.Simulator_M(mom_eq, tc_op, outputs, compute_elastic_response=True)
    sim.run()







def main():
    case_name = "case_0"
    sigma_0 = solve_initial_stress(case_name)
    solve_operation(case_name, sigma_0)
    


if __name__ == '__main__':
    main()