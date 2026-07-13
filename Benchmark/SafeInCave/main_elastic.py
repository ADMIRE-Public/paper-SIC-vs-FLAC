import safeincave as sf
from safeincave.Utils import day, hour, GPa, MPa, create_field_elems
import safeincave.MomentumBC as momBC
from mpi4py import MPI
from petsc4py import PETSc
import torch as to
import os
import sys


def main():
    # Read grid
    grid_path = os.path.join("grids")
    grid = sf.GridHandlerGMSH("geom", grid_path)

    # Define output folder
    output_folder = os.path.join("output", "case_0")

    # Define momentum equation
    mom_eq = sf.LinearMomentum(grid, theta=0.0)

    # Define solver
    mom_solver = PETSc.KSP().create(grid.mesh.comm)
    mom_solver.setType("cg")
    mom_solver.getPC().setType("asm")
    mom_solver.setTolerances(rtol=1e-12, max_it=100)
    mom_eq.set_solver(mom_solver)

    # Define material properties
    mat = sf.Material(mom_eq.n_elems)

    # Set material density
    rho = 0.0 * to.ones(mom_eq.n_elems, dtype=to.float64)
    mat.set_density(rho)

    # Constitutive model
    E0 = 34.474 * GPa * to.ones(mom_eq.n_elems, dtype=to.float64)
    nu0 = 0.18 * to.ones(mom_eq.n_elems, dtype=to.float64)
    spring_0 = sf.Spring(E0, nu0, "spring")

    # Create constitutive model
    mat.add_to_elastic(spring_0)

    # Set constitutive model
    mom_eq.set_material(mat)

    # Set body forces
    g = -0
    g_vec = [0.0, 0.0, g]
    mom_eq.build_body_force(g_vec)

    # Set initial temperature field
    T0_field = 298 * to.ones(mom_eq.n_elems)
    mom_eq.set_T0(T0_field)
    mom_eq.set_T(T0_field)

    # Time settings for equilibrium stage
    t_control = sf.TimeController(
        dt=0.1,
        initial_time=0.0,
        final_time=1,
        time_unit="hour"
    )

    # Boundary conditions
    bc_bottom = momBC.DirichletBC(
        boundary_name="BOTTOM",
        component=2,
        values=[0.0, 0.0],
        time_values=[0.0, t_control.t_final]
    )

    bc_top = momBC.DirichletBC(
        boundary_name="TOP",
        component=2,
        values=[0.0, 0.0],
        time_values=[0.0, t_control.t_final]
    )

    bc_side_x = momBC.DirichletBC(
        boundary_name="SIDE_X",
        component=0,
        values=[0.0, 0.0],
        time_values=[0.0, t_control.t_final]
    )

    bc_side_y = momBC.DirichletBC(
        boundary_name="SIDE_Y",
        component=1,
        values=[0.0, 0.0],
        time_values=[0.0, t_control.t_final]
    )

    bc_outer = momBC.NeumannBC(
        boundary_name="OUTER",
        direction=0,
        density=0.0,
        ref_pos=0.0,
        values=[6.89 * MPa, 6.89 * MPa],
        time_values=[0.0, t_control.t_final],
        g=g_vec[2]
    )

    bc_holewall = momBC.NeumannBC(
        boundary_name="HOLEWALL",
        direction=0,
        density=0.0,
        ref_pos=0.0,
        values=[3.45 * MPa, 3.45 * MPa],
        time_values=[0.0, t_control.t_final],
        g=g_vec[2]
    )

    bc_handler = momBC.BcHandler(mom_eq)
    bc_handler.add_boundary_condition(bc_bottom)
    bc_handler.add_boundary_condition(bc_top)
    bc_handler.add_boundary_condition(bc_side_x)
    bc_handler.add_boundary_condition(bc_side_y)
    bc_handler.add_boundary_condition(bc_outer)
    bc_handler.add_boundary_condition(bc_holewall)

    # Set boundary conditions
    mom_eq.set_boundary_conditions(bc_handler)

    # Create output handlers
    output_mom = sf.SaveFields(mom_eq)
    output_mom.set_output_folder(output_folder)
    output_mom.add_output_field("u", "Displacement (m)")
    output_mom.add_output_field("eps_tot", "Total strain (-)")
    output_mom.add_output_field("sig", "Stress (Pa)")
    output_mom.add_output_field("p_elems", "Mean stress (Pa)")
    output_mom.add_output_field("q_elems", "Von Mises stress (Pa)")
    outputs = [output_mom]

    # Print output folder
    if MPI.COMM_WORLD.rank == 0:
        print(output_folder)

    # Define simulator
    sim = sf.Simulator_M(mom_eq, t_control, outputs, compute_elastic_response=True)
    sim.run()


if __name__ == '__main__':
    main()