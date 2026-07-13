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
			

class CavernProfileData():
    def __init__(self, output_folder, scale=1):
        # Read results
        coords, time_list, u_field = read_node_vector(os.path.join(output_folder, "u", "u.xdmf"))
        self.time_list = time_list[1:]
        u_field = u_field[1:,:,:]

        # Cavern radius
        R = 30.48

        # Select points (indexes) along straight edge of cavern (x=0, y=0)
        straight_edge_mask = (coords[:,0] == R) & (coords[:,1] == 0.0) & (coords[:,2] <= -1402.08) & (coords[:,2] >= -1645.92)

        # Select points (indexes) along upper curved edge of cavern (x^2+z^2=R^2, y=0)
        C = -1402.08
        roof_curve_mask = (coords[:,0]**2 + (coords[:,2]-C)**2 - R**2 < 1e-3) & (coords[:,1] == 0.0)

        # Select points (indexes) along lower curved edge of cavern (x^2+z^2=R^2, y=0)
        C = -1645.92
        bottom_curve_mask = (coords[:,0]**2 + (coords[:,2]-C)**2 - R**2 < 1e-3) & (coords[:,1] == 0.0)

        # Combine all indexes
        cavern_edge_mask = straight_edge_mask | roof_curve_mask | bottom_curve_mask

        # Get coordinates of points along cavern profile
        self.cavern_profile_coords = coords[cavern_edge_mask]

        # Get displacements of points along cavern profile
        self.cavern_profile_disp = u_field[:,cavern_edge_mask,:]

        # Reorganize points according to their z-coordinate (from top to bottom)
        sorted_idx = np.argsort(self.cavern_profile_coords[:,2])
        self.cavern_profile_coords = self.cavern_profile_coords[sorted_idx]
        self.cavern_profile_disp = self.cavern_profile_disp[:,sorted_idx,:]

        # Calculate initial cavern shape
        self.scale = scale

        self.compute_volumes()

    def get_wall_coordinates(self, time_step: int):
        return self.cavern_profile_coords + self.scale*self.cavern_profile_disp[time_step,:]

    def compute_volumes(self):
        wall_t0 = self.get_wall_coordinates(time_step=0)
        vol_0 = self.__trapezoidal_volume(wall_t0[:,2], wall_t0[:,0])
        self.volumes = []
        self.closure = []
        for t_step in range(len(self.time_list)):
            wall_t = self.get_wall_coordinates(time_step=t_step)
            vol = self.__trapezoidal_volume(wall_t[:,2], wall_t[:,0])
            self.closure.append(100*abs(vol_0 - vol)/vol_0)
            self.volumes.append(vol)
        self.volume_rates = np.diff(self.volumes) / np.diff(self.time_list)
        self.closure_rates = np.diff(self.closure) / np.diff(self.time_list)
        self.time_mid = np.array([(self.time_list[i] + self.time_list[i-1])/2 for i in range(1, len(self.time_list))])

    def __trapezoidal_volume(self, x, y):
        """ This function calculates the volume of a solid of revolution (around y=0 axis) based on the trapezoidal rule. """
        volume = 0.0
        area = 0.0
        n = len(x)
        for i in range(1, n):
            R = 0.5*(y[i] + y[i-1])
            A = np.pi*R**2
            d = x[i] - x[i-1]
            area += R*d
            volume += A*d
        return volume
    


def save_csv(output_folder):
    cavern = CavernProfileData(output_folder, scale=1)

    n = len(cavern.time_list)
    closure_data = np.zeros((n, 2))
    closure_data[:,0] = cavern.time_list
    closure_data[:,1] = cavern.closure
    np.savetxt(os.path.join(output_folder, "closure.csv"), closure_data, delimiter=",", header="Time (s),Closure (%)", comments="")

    volume_data = np.zeros((n, 2))
    volume_data[:,0] = cavern.time_list
    volume_data[:,1] = cavern.volumes
    np.savetxt(os.path.join(output_folder, "volume.csv"), volume_data, delimiter=",", header="Time (s),Volume (m3)", comments="")

    
	
def plot_results(ax1, ax2, volume_data, closure_data, label_name, color_name):
    t_volume = volume_data[:, 0] / day
    volumes = volume_data[:, 1]
    t_closure = closure_data[:, 0] / day
    closure = closure_data[:, 1]

    ax1.plot(t_volume, volumes, ".-", color=color_name, label=label_name)
    ax1.set_xlabel("Time (days)", fontname="serif", size=12)
    ax1.set_ylabel("Volume (m3)", fontname="serif", size=12)
    ax1.legend(loc=0)

    ax2.plot(t_closure, closure, ".-", color=color_name, label=label_name)
    ax2.set_xlabel("Time (days)", fontname="serif", size=12)
    ax2.set_ylabel("Closure (%)", fontname="serif", size=12)
    ax2.legend(loc=0)
	
    # Extract 6 month time volume
    year = 3600*24*365
    six_month = 0.5*year
    V_6mo = np.interp(six_month, t_volume, volumes)
    V_1yr = volumes[-1]
	
    print(f"Cavern volume 6 months: {V_6mo:.6} m3")
    print(f"Cavern volume 1 year:   {V_1yr:.6} m3")


	
def main_0():
	# Initialize Maplotlib figure
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    fig.subplots_adjust(top=0.955, bottom=0.138, left=0.11, right=0.980, hspace=0.35, wspace=0.312)

    # Choose results folder
    output_folder = os.path.join("output", "case_0", "operation")

    # Save results in csv files
    save_csv(output_folder)

    # Plot results from csv files
    volume_data = np.genfromtxt(os.path.join(output_folder, "volume.csv"), delimiter=",", skip_header=1)
    closure_data = np.genfromtxt(os.path.join(output_folder, "closure.csv"), delimiter=",", skip_header=1)
    plot_results(ax1, ax2, volume_data, closure_data, "case_1", "steelblue")
	
    apply_grey_theme(fig, [ax1, ax2])

    plt.show()

if __name__ == "__main__":
	main_0()