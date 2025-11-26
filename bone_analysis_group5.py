import pandas as pd
import numpy as np
import matplotlib
# matplotlib.use('TkAgg')  # Commented out to allow default backend selection or user config
import matplotlib.pyplot as plt
import seaborn as sns

# --- Configuration ---
INTERACTIVE_MODE = True  # Set to False to use cached values below
INTERACTIVE_YIELD = True # Set to True to interactively select yield points

CACHED_START_INDICES = {
    'Bleach': None,  # Replace None with integer index after interactive run
    'Vinegar': None,
    'Water': None
}

CACHED_YIELD_STRAINS = {
    'Bleach': None,  # Replace None with strain value after interactive run (or leave None to use 0.2% offset)
    'Vinegar': None,
    'Water': None
}

# --- Constants & Dimensions ---
L = 38.1  # Support Span in mm

# Dimensions will be loaded from CSV file
DIMS = {}

def load_group5_dimensions(csv_path):
    """
    Loads Group 5 dimensions from MIE439 Session 2_edited.csv file.
    Calculates r_o and r_i for each treatment.
    r_i = (OD/2) - Wall_Thickness
    
    CSV structure:
    - Row 0: Group headers
    - Row 1: Conditions (Water, Bleach, Vinegar)
    - Row 2: Mass (g)
    - Row 3: Volume (mL)
    - Row 4: Diameter (mm)
    - Row 5: Wall thickness (mm)
    Group 5 columns are at indices 4, 5, 6
    """
    df = pd.read_csv(csv_path, header=None)
    
    # Group 5 columns are at indices 4, 5, 6 (Water, Bleach, Vinegar)
    group5_cols = [4, 5, 6]
    treatments = ['Water', 'Bleach', 'Vinegar']
    
    dims = {}
    
    # Row indices (0-indexed)
    # Row 0: Group headers
    # Row 1: Conditions
    # Row 2: Mass (g)
    # Row 3: Volume (mL)
    # Row 4: Diameter (mm)
    # Row 5: Wall thickness (mm)
    diameter_row = 4
    wall_thickness_row = 5
    
    for i, treatment in enumerate(treatments):
        col_idx = group5_cols[i]
        od = float(df.iloc[diameter_row, col_idx])
        wall_thickness = float(df.iloc[wall_thickness_row, col_idx])
        
        ro = od / 2
        ri = ro - wall_thickness
        
        dims[treatment] = {'ro': ro, 'ri': ri}
        print(f"{treatment}: OD={od}mm, Wall Thickness={wall_thickness}mm -> ro={ro:.3f}mm, ri={ri:.3f}mm")
    
    return dims

def parse_group5_data(data_dir="Group5"):
    """
    Parses Group 5 data files (separate files for each treatment).
    Returns a dictionary of dataframes for each treatment.
    Files: group5_bleach, Group5_water, Group5_vinegar
    """
    datasets = {}
    
    file_mapping = {
        'Bleach': f'{data_dir}/group5_bleach',
        'Water': f'{data_dir}/Group5_water',
        'Vinegar': f'{data_dir}/Group5_vinegar_R2'
    }
    
    for treatment, filepath in file_mapping.items():
        # Read tab-separated file (Force, Displacement)
        df = pd.read_csv(filepath, sep='\t', header=None, names=['Force', 'Displacement'])
        df['Force'] = pd.to_numeric(df['Force'], errors='coerce')
        df['Displacement'] = pd.to_numeric(df['Displacement'], errors='coerce')
        df = df.dropna()
        datasets[treatment] = df
        print(f"Loaded {treatment}: {len(df)} data points")
    
    return datasets

def get_zero_point_interactive(treatment, df):
    """
    Plots Force vs Displacement and lets user click the zero point.
    Returns the index of the selected point.
    """
    force = df['Force'].values
    disp = df['Displacement'].values
    
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(disp, force, label=f'Raw Data: {treatment}')
    ax.set_title(f"Select Zero Point for {treatment}\nClick where Force begins to rise")
    ax.set_xlabel("Displacement (mm)")
    ax.set_ylabel("Force (N)")
    ax.grid(True)
    ax.legend()
    
    selected_idx = [0] # Default to 0 if window closed without click

    def on_click(event):
        if event.inaxes != ax:
            return
        # Find nearest point to click
        # We prioritize displacement match as X axis is usually unique-ish
        dist = np.abs(disp - event.xdata)
        idx = np.argmin(dist)
        
        selected_idx[0] = idx
        print(f"Selected Index: {idx}, Force: {force[idx]:.2f}, Disp: {disp[idx]:.2f}")
        plt.close(fig)

    fig.canvas.mpl_connect('button_press_event', on_click)
    plt.show()
    
    return selected_idx[0]

def get_yield_point_interactive(treatment, stress, strain):
    """
    Plots Stress vs Strain and lets user click the yield point.
    Returns the strain value at the selected point.
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(strain, stress, label=f'Stress-Strain: {treatment}', linewidth=2)
    ax.set_title(f"Select Yield Point for {treatment}\nClick where yielding begins (curve deviates from linear)")
    ax.set_xlabel("Strain (mm/mm)")
    ax.set_ylabel("Stress (MPa)")
    ax.grid(True)
    ax.legend()
    
    selected_strain = [None]  # Default to None if window closed without click

    def on_click(event):
        if event.inaxes != ax:
            return
        # Find nearest point to click on the strain axis
        dist = np.abs(strain - event.xdata)
        idx = np.argmin(dist)
        
        selected_strain[0] = strain[idx]
        print(f"Selected Yield Point - Strain: {strain[idx]:.5f}, Stress: {stress[idx]:.2f} MPa")
        plt.close(fig)

    fig.canvas.mpl_connect('button_press_event', on_click)
    plt.show()
    
    return selected_strain[0]

def calculate_stress_strain(df, treatment_name, start_idx):
    """
    Calculates Stress (MPa) and Strain (mm/mm) using manual derived formulas.
    """
    force = df['Force'].values
    disp = df['Displacement'].values
    
    # Zeroing based on user selection
    P = force[start_idx:] - force[start_idx]
    delta = disp[start_idx:] - disp[start_idx]
    
    # Clip small negative values from noise right at start
    delta = np.maximum(delta, 0)
    P = np.maximum(P, 0) # Optional: keep negative force if it dips? usually not for bone test.
    
    dims = DIMS[treatment_name]
    ro = dims['ro']
    ri = dims['ri']
    
    # Stress = (P * L * ro) / (pi * (ro^4 - ri^4))
    stress = (P * L * ro) / (np.pi * (ro**4 - ri**4))
    
    # Strain = 12 * ro * delta / L^2
    strain = (12 * ro * delta) / (L**2)
    
    return stress, strain

def calculate_properties(stress, strain, manual_yield_strain=None):
    """
    Calculates Young's Modulus, Yield Stress, UTS, % Elongation, Toughness.
    If manual_yield_strain is provided, uses that instead of 0.2% offset method.
    """
    if len(stress) == 0:
        return {k: 0 for k in ['Youngs Modulus (MPa)', 'Yield Stress (MPa)', 'UTS (MPa)', 'Elongation (%)', 'Toughness (MPa)']}

    # 1. UTS
    uts = np.max(stress)
    uts_idx = np.argmax(stress)
    
    # 2. Elongation
    elongation = strain[-1] * 100
    
    # 3. Toughness (Trapezoidal Rule)
    toughness = np.trapezoid(stress, strain)
    
    # 4. Young's Modulus
    # Use first 10-40% of UTS as elastic region estimate
    limit_10 = 0.10 * uts
    limit_40 = 0.40 * uts
    
    elastic_indices = np.where((stress >= limit_10) & (stress <= limit_40))[0]
    
    if len(elastic_indices) > 2:
        slope, intercept = np.polyfit(strain[elastic_indices], stress[elastic_indices], 1)
        E = slope
    else:
        # Fallback: secant modulus to max
        E = (stress[uts_idx] / strain[uts_idx]) if strain[uts_idx] > 0 else 0
        
    # 5. Yield Stress
    if manual_yield_strain is not None:
        # Use manually selected yield point
        ys_idx = np.argmin(np.abs(strain - manual_yield_strain))
        yield_stress = stress[ys_idx]
    else:
        # 0.2% Offset Method
        offset_strain = strain - 0.002
        offset_line = E * offset_strain
        
        yield_stress = np.nan
        
        search_start = elastic_indices[-1] if len(elastic_indices) > 0 else 0
        
        for i in range(search_start, len(stress) - 1):
            s_data_curr = stress[i]
            s_off_curr = offset_line[i]
            
            s_data_next = stress[i+1]
            s_off_next = offset_line[i+1]
            
            # Intersection check
            if (s_off_curr <= s_data_curr) and (s_off_next > s_data_next):
                 yield_stress = s_data_curr
                 break
                
        if np.isnan(yield_stress):
            yield_stress = uts 
        
    return {
        'Youngs Modulus (MPa)': E,
        'Yield Stress (MPa)': yield_stress,
        'UTS (MPa)': uts,
        'Elongation (%)': elongation,
        'Toughness (MPa)': toughness
    }

def main():
    # Load dimensions from CSV
    global DIMS
    DIMS = load_group5_dimensions("MIE439 Session 2_edited.csv")
    
    # Parse data files
    datasets = parse_group5_data("Group5")
    
    results = []
    processed_data = {}
    yield_strains = {}
    
    # 1. Selection Phase
    if INTERACTIVE_MODE:
        print("Interactive Mode: ON. Please select start points on the plots.")
        for treatment, df in datasets.items():
            # Step 1: Select zero point
            start_idx = get_zero_point_interactive(treatment, df)
            print(f"'{treatment}': {start_idx},") # Print for easy copying
            
            stress, strain = calculate_stress_strain(df, treatment, start_idx)
            processed_data[treatment] = (stress, strain)
            
            # Step 2: Select yield point (if enabled)
            if INTERACTIVE_YIELD:
                print(f"Now select the yield point for {treatment}...")
                ys_strain = get_yield_point_interactive(treatment, stress, strain)
                yield_strains[treatment] = ys_strain
                print(f"'{treatment}': {ys_strain},")  # Print for easy copying
            else:
                ys_strain = None
            
            props = calculate_properties(stress, strain, manual_yield_strain=ys_strain)
            props['Treatment'] = treatment
            results.append(props)
            
        if INTERACTIVE_YIELD:
            print("\n--- Copy these values to CACHED_YIELD_STRAINS ---")
            for t, ys in yield_strains.items():
                print(f"    '{t}': {ys},")
    else:
        print("Interactive Mode: OFF. Using cached indices.")
        for treatment, df in datasets.items():
            start_idx = CACHED_START_INDICES.get(treatment)
            if start_idx is None:
                print(f"Error: No cached start index found for {treatment}. Please run in interactive mode first.")
                return

            stress, strain = calculate_stress_strain(df, treatment, start_idx)
            processed_data[treatment] = (stress, strain)
            
            # Interactive yield selection even with cached start indices
            if INTERACTIVE_YIELD:
                print(f"Select the yield point for {treatment}...")
                ys_strain = get_yield_point_interactive(treatment, stress, strain)
                yield_strains[treatment] = ys_strain
                print(f"'{treatment}': {ys_strain},")
            else:
                # Use cached yield strain if available
                ys_strain = CACHED_YIELD_STRAINS.get(treatment)
            
            props = calculate_properties(stress, strain, manual_yield_strain=ys_strain)
            props['Treatment'] = treatment
            results.append(props)
        
        if INTERACTIVE_YIELD:
            print("\n--- Copy these values to CACHED_YIELD_STRAINS ---")
            for t, ys in yield_strains.items():
                print(f"    '{t}': {ys},")

    # 2. Plotting Phase
    # Individual Plots
    for treatment, (stress, strain) in processed_data.items():
        # Retrieve properties for annotation
        props = next(p for p in results if p['Treatment'] == treatment)
        uts = props['UTS (MPa)']
        ys = props['Yield Stress (MPa)']
        
        # Find indices for markers
        # UTS is max stress
        uts_idx = np.argmax(stress)
        uts_strain = strain[uts_idx]
        
        # Yield Stress index (closest match)
        ys_idx = np.argmin(np.abs(stress - ys))
        ys_strain = strain[ys_idx]

        plt.figure(figsize=(10, 6))
        plt.plot(strain, stress, label=treatment, linewidth=2, color='blue')
        
        # Plot markers
        plt.plot(uts_strain, uts, 'rx', markersize=10, markeredgewidth=2.5, label=f'UTS: {uts:.2f} MPa')
        plt.plot(ys_strain, ys, 'go', markersize=8, label=f'Yield: {ys:.2f} MPa')
        
        plt.title(f'Group 5 Stress-Strain Curve: {treatment}')
        plt.xlabel('Strain (mm/mm)')
        plt.ylabel('Stress (MPa)')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.savefig(f'data/Group5_stress_strain_{treatment}.png', dpi=300)
        plt.close()
        print(f"Saved data/Group5_stress_strain_{treatment}.png")

    # Combined Plot
    sns.set_style("whitegrid")
    sns.set_context("poster", font_scale=1.2)
    plt.figure(figsize=(10, 6))
    colors = {'Bleach': 'red', 'Vinegar': 'green', 'Water': 'blue'}
    
    # Set presentation font for axis labels
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif', 'serif']
    plt.rcParams['axes.labelsize'] = 18
    plt.rcParams['axes.titlesize'] = 20
    plt.rcParams['xtick.labelsize'] = 14
    plt.rcParams['ytick.labelsize'] = 14
    
    # Dummy artists for legend
    plt.plot([], [], 'kx', markersize=8, markeredgewidth=2.5, label='UTS')
    plt.plot([], [], 'ko', markersize=6, label='Yield Stress')
    
    for treatment, (stress, strain) in processed_data.items():
        # Calculate markers again (or fetch if we stored them)
        props = next(p for p in results if p['Treatment'] == treatment)
        uts = props['UTS (MPa)']
        ys = props['Yield Stress (MPa)']
        
        uts_idx = np.argmax(stress)
        uts_strain = strain[uts_idx]
        
        ys_idx = np.argmin(np.abs(stress - ys))
        ys_strain = strain[ys_idx]
        
        # Plot Line
        plt.plot(strain, stress, label=treatment, linewidth=2, color=colors.get(treatment, 'black'))
        
        # Plot Markers (Black X and Black Dot)
        plt.plot(uts_strain, uts, 'kx', markersize=8, markeredgewidth=2.5)
        plt.plot(ys_strain, ys, 'ko', markersize=6)
        
    plt.title('Group 5 Combined Stress-Strain Curves', fontsize=20, fontweight='bold')
    plt.xlabel('Strain (mm/mm)', fontsize=18, fontweight='bold')
    plt.ylabel('Stress (MPa)', fontsize=18, fontweight='bold')
    plt.legend(fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('data/Group5_stress_strain_combined.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Saved data/Group5_stress_strain_combined.png")
    
    # Table
    results_df = pd.DataFrame(results)
    cols = ['Treatment', 'Youngs Modulus (MPa)', 'Yield Stress (MPa)', 'UTS (MPa)', 'Elongation (%)', 'Toughness (MPa)']
    results_df = results_df[cols]
    
    print("\n--- Material Properties Table ---")
    print(results_df.to_string(index=False))
    
    results_df.to_csv('data/Group5_bone_lab_results.csv', index=False)
    print("\nResults saved to data/Group5_bone_lab_results.csv")

if __name__ == "__main__":
    main()

