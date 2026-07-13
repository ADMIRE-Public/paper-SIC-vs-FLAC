import safeincave as sf
from safeincave.Utils import hour, day, GPa, MPa, create_field_elems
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
    output_folder = os.path.join("output", "case_creep")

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

    # Create creep (A,n)
    A = 4.51e-33 * to.ones(mom_eq.n_elems, dtype=to.float64)
    Q = 104747.93 * to.ones(mom_eq.n_elems, dtype=to.float64)                                             
    n = 5.5 * to.ones(mom_eq.n_elems, dtype=to.float64)                       
    R = 8.32
    T = 298
    A_bar = A*to.exp(-Q/R/T)
    print(A_bar[0], to.exp(-Q/R/T)[0])                                     
    creep_0 = sf.DislocationCreep(A, Q, n, "creep")

    # Create constitutive model
    mat.add_to_elastic(spring_0)
    mat.add_to_non_elastic(creep_0)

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
    # tc_eq = sf.TimeController(
    #    dt=50,
    #    initial_time=0.0,
    #    final_time=2400,
    #    time_unit="day"
    #)
    tc_eq = sf.TimeController(
        dt=0.1,
        initial_time=0.0,
        final_time=3,
        time_unit="hour"
    )

    # -------------------------
    # Equilibrium Boundary Conditions
    # -------------------------

    bc_bottom = momBC.DirichletBC(
        boundary_name="BOTTOM",
        component=2,
        values=[0.0, 0.0],
        time_values=[0.0, tc_eq.t_final]
    )

    bc_top = momBC.DirichletBC(
        boundary_name="TOP",
        component=2,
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

    bc_outer = momBC.NeumannBC(
        boundary_name="OUTER",
        direction=0,
        density=0.0,
        ref_pos=0.0,
        values=[20.68 * MPa, 20.68 * MPa],
        time_values=[0.0, tc_eq.t_final],
        g=g_vec[2]
    )

    bc_holewall = momBC.NeumannBC(
        boundary_name="HOLEWALL",
        direction=0,
        density=0.0,
        ref_pos=0.0,
        values=[0.69 * MPa, 0.69 * MPa],
        time_values=[0.0, tc_eq.t_final],
        g=g_vec[2]
    )

    bc_equilibrium = momBC.BcHandler(mom_eq)
    bc_equilibrium.add_boundary_condition(bc_bottom)
    bc_equilibrium.add_boundary_condition(bc_top)
    bc_equilibrium.add_boundary_condition(bc_side_x)
    bc_equilibrium.add_boundary_condition(bc_side_y)
    bc_equilibrium.add_boundary_condition(bc_outer)
    bc_equilibrium.add_boundary_condition(bc_holewall)

    mom_eq.set_boundary_conditions(bc_equilibrium)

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

if __name__ == '__main__':
    main()