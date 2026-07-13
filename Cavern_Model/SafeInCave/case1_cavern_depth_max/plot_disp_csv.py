from safeincave.Utils import day, hour, year, GPa, MPa
from safeincave.PostProcessingTools import read_node_vector
import numpy as np
import matplotlib.pyplot as plt
import os

cm = 1e2

def apply_grey_theme(fig, axes, transparent=True, grid_color="0.92", back_color='0.85'):
	fig.patch.set_facecolor("#212121ff")
	if transparent:
		fig.patch.set_alpha(0.0)
	for ax in axes:
		if ax != None:
			ax.grid(True, color=grid_color)
			ax.set_axisbelow(True)
			ax.spines['bottom'].set_color('black')
			ax.spines['top'].set_color('black')
			ax.spines['right'].set_color('black')
			ax.spines['left'].set_color('black')
			ax.tick_params(axis='x', colors='black', which='both')
			ax.tick_params(axis='y', colors='black', which='both')
			ax.yaxis.label.set_color('black')
			ax.xaxis.label.set_color('black')
			ax.set_facecolor(back_color)



def save_csv(output_folder):
    coords, time_list, u_field = read_node_vector(os.path.join(output_folder, "u", "u.xdmf"))
    time_list = time_list[1:]
    u_field = u_field[1:,:,:]

    # Select points (indexes) along straight edge of cavern (x=0, y=0)
    R = 30.48
    straight_edge_mask = (coords[:,0] == R) & (coords[:,1] == 0.0) & (coords[:,2] <= -1402.08) & (coords[:,2] >= -1645.92)

    # Get coordinates of points along cavern profile
    cavern_edge_coords = coords[straight_edge_mask]
    z = cavern_edge_coords[:,2]

    # Get displacements of points along cavern profile
    cavern_edge_disp = u_field[:,straight_edge_mask,:]

    # Extract x-displacement
    ux = cavern_edge_disp[:,:,0]

    # Extract z-displacement
    uz = cavern_edge_disp[:,:,2]

    # Reorganize points according to their z-coordinate (from top to bottom)
    sorted_idx = np.argsort(z)
    z = z[sorted_idx]
    ux = ux[:,sorted_idx]
    uz = uz[:,sorted_idx]

    # Displacement at 1 year
    ux_1yr = ux[-1,:]
    uz_1yr = uz[-1,:]

    # Displacement at 6 months
    year = 3600*24*365
    six_month = 0.5*year
    ux_6mo = []
    uz_6mo = []
    _, n = ux.shape
    for i in range(n):
        ux_i = np.interp(six_month, time_list, ux[:,i])
        uz_i = np.interp(six_month, time_list, uz[:,i])
        ux_6mo.append(ux_i)
        uz_6mo.append(uz_i)
    ux_6mo = np.array(ux_6mo)
    uz_6mo = np.array(uz_6mo)

    # Save results in a csv file
    # 1st column: z (m)
    # 2nd column: ux at 6 months (m)
    # 3rd column: ux at 1 year (m)
    n = len(z)
    u_data = np.zeros((n, 5))
    u_data[:,0] = z
    u_data[:,1] = ux_6mo
    u_data[:,2] = ux_1yr
    u_data[:,3] = uz_6mo
    u_data[:,4] = uz_1yr
    np.savetxt(os.path.join(output_folder, "u_data.csv"), u_data, delimiter=",", header="z (m),ux 6mo (m),ux 1yr (m),uz 6mo (m), uz 1yr (m)", comments="")



def plot_results(ax, u_data):
    z = u_data[:, 0]
    ux_6mo = u_data[:, 1]
    ux_1yr = u_data[:, 2]
    uz_6mo = u_data[:, 3]
    uz_1yr = u_data[:, 4]
	
    ax[0].plot(ux_6mo, z, ".-", color="steelblue", label="6 months")
    ax[0].plot(ux_1yr, z, ".-", color="lightcoral", label="1 year")
    ax[0].set_ylabel("z (m)", fontname="serif", size=12)
    ax[0].set_xlabel("X-displacement (m)", fontname="serif", size=12)
    ax[0].legend(loc=0)
	
    ax[1].plot(uz_6mo, z, ".-", color="steelblue", label="6 months")
    ax[1].plot(uz_1yr, z, ".-", color="lightcoral", label="1 year")
    ax[1].set_ylabel("z (m)", fontname="serif", size=12)
    ax[1].set_xlabel("Z-displacement (m)", fontname="serif", size=12)
    ax[1].legend(loc=0)
	
    i_6mo_max = np.argmax(abs(ux_6mo))
    i_1yr_max = np.argmax(abs(ux_1yr))
    max_ux_6mo = ux_6mo[i_6mo_max]
    max_ux_1yr = ux_1yr[i_1yr_max]
    max_z_6mo = z[i_6mo_max]
    max_z_1yr = z[i_1yr_max]
    print(f"Max. absolute X-Disp. 6 months: {max_ux_6mo:.3} m at z={max_z_6mo} m")
    print(f"Max. absolute X-Disp. 1 year:   {max_ux_1yr:.4} m at z={max_z_1yr} m")
      


def main_0():
	# Initialize Maplotlib figure
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    fig.subplots_adjust(top=0.955, bottom=0.14, left=0.174, right=0.980, hspace=0.35, wspace=0.312)

    # Choose results folder
    output_folder = os.path.join("output", "case_0", "operation")
    # output_folder = os.path.join("output", "case_0", "equilibrium")
	
    # Save results to a csv file
    save_csv(output_folder)

    # Read results from csv file
    u_data = np.genfromtxt(os.path.join(output_folder, "u_data.csv"), delimiter=",", skip_header=1)

    # Plot from csv file
    plot_results(ax, u_data)
	
    apply_grey_theme(fig, ax.flatten())

    plt.show()

if __name__ == "__main__":
	main_0()