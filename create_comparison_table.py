import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# Load the two CSV files
team_df = pd.read_csv('data/Group5_bone_lab_results.csv')
ref_df = pd.read_csv('data/bone_lab_results.csv')

# Properties to display
properties = [
    "Youngs Modulus (MPa)",
    "Yield Stress (MPa)",
    "UTS (MPa)",
    "Elongation (%)",
    "Toughness (MPa)"
]

# Extract data
def get_value(df, treatment, prop):
    """Get value from dataframe for a treatment and property"""
    row = df[df['Treatment'] == treatment]
    if len(row) == 0:
        return None
    return row[prop].values[0]

# Organize data - only Water, Bleach, and Vinegar (from Vinegar 2 data)
data = {}
for prop in properties:
    data[prop] = {
        'Water': {
            'Team': get_value(team_df, 'Water', prop),
            'Ref': get_value(ref_df, 'Water', prop)
        },
        'Bleach': {
            'Team': get_value(team_df, 'Bleach', prop),
            'Ref': get_value(ref_df, 'Bleach', prop)
        },
        'Vinegar': {
            'Team': get_value(team_df, 'Vinegar', prop),
            'Ref': get_value(ref_df, 'Vinegar', prop)
        }
    }

# Create figure with better sizing
fig, ax = plt.subplots(figsize=(15, 8))
ax.axis('off')

# Cell dimensions - adjusted for better visibility
cell_width = 0.10
cell_height = 0.12
start_x = 0.10
start_y = 0.90

# Colors matching the image
header_color = '#4472C4'  # Blue
header_text_color = 'white'
row_header_color = '#D9E1F2'  # Light blue
data_cell_color = 'white'
border_color = 'black'

# Draw main header row
# Sample column - wider to accommodate long property names
rect = Rectangle((start_x, start_y - cell_height), cell_width * 2.2, cell_height,
                 facecolor=header_color, edgecolor=border_color, linewidth=1.5)
ax.add_patch(rect)
ax.text(start_x + cell_width * 1.1, start_y - cell_height/2, 'Sample',
        ha='center', va='center', fontsize=13, fontweight='bold', color=header_text_color)

# Water column header
x_pos = start_x + cell_width * 2.2
rect = Rectangle((x_pos, start_y - cell_height), cell_width * 2, cell_height,
                 facecolor=header_color, edgecolor=border_color, linewidth=1.5)
ax.add_patch(rect)
ax.text(x_pos + cell_width, start_y - cell_height/2, 'Water',
        ha='center', va='center', fontsize=13, fontweight='bold', color=header_text_color)

# Bleach column header
x_pos = start_x + cell_width * 4.2
rect = Rectangle((x_pos, start_y - cell_height), cell_width * 2, cell_height,
                 facecolor=header_color, edgecolor=border_color, linewidth=1.5)
ax.add_patch(rect)
ax.text(x_pos + cell_width, start_y - cell_height/2, 'Bleach',
        ha='center', va='center', fontsize=13, fontweight='bold', color=header_text_color)

# Vinegar column header (with sub-columns like Water and Bleach)
x_pos = start_x + cell_width * 6.2
rect = Rectangle((x_pos, start_y - cell_height), cell_width * 2, cell_height,
                 facecolor=header_color, edgecolor=border_color, linewidth=1.5)
ax.add_patch(rect)
ax.text(x_pos + cell_width, start_y - cell_height/2, 'Vinegar',
        ha='center', va='center', fontsize=13, fontweight='bold', color=header_text_color)

# Draw sub-header row
sub_header_y = start_y - cell_height * 2

# Sample column (empty in sub-header row)
rect = Rectangle((start_x, sub_header_y), cell_width * 2.2, cell_height,
                 facecolor=header_color, edgecolor=border_color, linewidth=1.5)
ax.add_patch(rect)

# Water sub-columns
x_pos = start_x + cell_width * 2.2
rect = Rectangle((x_pos, sub_header_y), cell_width, cell_height,
                 facecolor=header_color, edgecolor=border_color, linewidth=1.5)
ax.add_patch(rect)
ax.text(x_pos + cell_width/2, sub_header_y + cell_height/2, 'Team',
        ha='center', va='center', fontsize=11, fontweight='bold', color=header_text_color)

rect = Rectangle((x_pos + cell_width, sub_header_y), cell_width, cell_height,
                 facecolor=header_color, edgecolor=border_color, linewidth=1.5)
ax.add_patch(rect)
ax.text(x_pos + cell_width * 1.5, sub_header_y + cell_height/2, 'Ref.',
        ha='center', va='center', fontsize=11, fontweight='bold', color=header_text_color)

# Bleach sub-columns
x_pos = start_x + cell_width * 4.2
rect = Rectangle((x_pos, sub_header_y), cell_width, cell_height,
                 facecolor=header_color, edgecolor=border_color, linewidth=1.5)
ax.add_patch(rect)
ax.text(x_pos + cell_width/2, sub_header_y + cell_height/2, 'Team',
        ha='center', va='center', fontsize=11, fontweight='bold', color=header_text_color)

rect = Rectangle((x_pos + cell_width, sub_header_y), cell_width, cell_height,
                 facecolor=header_color, edgecolor=border_color, linewidth=1.5)
ax.add_patch(rect)
ax.text(x_pos + cell_width * 1.5, sub_header_y + cell_height/2, 'Ref.',
        ha='center', va='center', fontsize=11, fontweight='bold', color=header_text_color)

# Vinegar sub-columns
x_pos = start_x + cell_width * 6.2
rect = Rectangle((x_pos, sub_header_y), cell_width, cell_height,
                 facecolor=header_color, edgecolor=border_color, linewidth=1.5)
ax.add_patch(rect)
ax.text(x_pos + cell_width/2, sub_header_y + cell_height/2, 'Team',
        ha='center', va='center', fontsize=11, fontweight='bold', color=header_text_color)

rect = Rectangle((x_pos + cell_width, sub_header_y), cell_width, cell_height,
                 facecolor=header_color, edgecolor=border_color, linewidth=1.5)
ax.add_patch(rect)
ax.text(x_pos + cell_width * 1.5, sub_header_y + cell_height/2, 'Ref.',
        ha='center', va='center', fontsize=11, fontweight='bold', color=header_text_color)

# Draw data rows
for i, prop in enumerate(properties):
    y_pos = start_y - cell_height * (3 + i)
    
    # Row header (Sample name) - wider for long property names
    rect = Rectangle((start_x, y_pos), cell_width * 2.2, cell_height,
                     facecolor=row_header_color, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect)
    
    # Format property names for display
    prop_display = prop
    if 'Youngs Modulus' in prop_display:
        prop_display = prop_display.replace('Youngs Modulus', "Young's Modulus")
    elif 'UTS' in prop_display:
        prop_display = prop_display.replace('UTS', 'Ultimate Tensile Stress')
    
    # Use appropriate font size for property names
    ax.text(start_x + cell_width * 1.1, y_pos + cell_height/2, prop_display,
            ha='center', va='center', fontsize=9.5, fontweight='bold')
    
    # Water data
    x_pos = start_x + cell_width * 2.2
    rect = Rectangle((x_pos, y_pos), cell_width, cell_height,
                     facecolor=data_cell_color, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect)
    team_val = data[prop]['Water']['Team']
    ax.text(x_pos + cell_width/2, y_pos + cell_height/2, f'{team_val:.2f}',
            ha='center', va='center', fontsize=11)
    
    rect = Rectangle((x_pos + cell_width, y_pos), cell_width, cell_height,
                     facecolor=data_cell_color, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect)
    ref_val = data[prop]['Water']['Ref']
    ax.text(x_pos + cell_width * 1.5, y_pos + cell_height/2, f'{ref_val:.2f}',
            ha='center', va='center', fontsize=11)
    
    # Bleach data
    x_pos = start_x + cell_width * 4.2
    rect = Rectangle((x_pos, y_pos), cell_width, cell_height,
                     facecolor=data_cell_color, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect)
    team_val = data[prop]['Bleach']['Team']
    ax.text(x_pos + cell_width/2, y_pos + cell_height/2, f'{team_val:.2f}',
            ha='center', va='center', fontsize=11)
    
    rect = Rectangle((x_pos + cell_width, y_pos), cell_width, cell_height,
                     facecolor=data_cell_color, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect)
    ref_val = data[prop]['Bleach']['Ref']
    ax.text(x_pos + cell_width * 1.5, y_pos + cell_height/2, f'{ref_val:.2f}',
            ha='center', va='center', fontsize=11)
    
    # Vinegar data
    x_pos = start_x + cell_width * 6.2
    rect = Rectangle((x_pos, y_pos), cell_width, cell_height,
                     facecolor=data_cell_color, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect)
    team_val = data[prop]['Vinegar']['Team']
    ax.text(x_pos + cell_width/2, y_pos + cell_height/2, f'{team_val:.2f}',
            ha='center', va='center', fontsize=11)
    
    rect = Rectangle((x_pos + cell_width, y_pos), cell_width, cell_height,
                     facecolor=data_cell_color, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect)
    ref_val = data[prop]['Vinegar']['Ref']
    ax.text(x_pos + cell_width * 1.5, y_pos + cell_height/2, f'{ref_val:.2f}',
            ha='center', va='center', fontsize=11)

# Set axis limits to ensure everything is visible
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)

plt.tight_layout()
plt.savefig('data/comparison_table.png', dpi=300, bbox_inches='tight', facecolor='white', pad_inches=0.1)
print("Saved comparison table to data/comparison_table.png")
plt.close()
