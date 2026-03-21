"""Auxiliary functions for the student project notebook."""


import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch

### Here is the code that made my causality graph

fig, ax = plt.subplots(figsize=(10, 6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6)
ax.axis("off")
nodes = {
    "U"  : (5.0, 5.0),   # Unobservables
    "X"  : (2.0, 3.0),   # Observable controls
    "D"  : (5.0, 3.0),   # Treatment: licensing
    "Y"  : (8.0, 3.0),   # Outcome: mobility / wages
    "Z"  : (5.0, 1.0),   # Instrument: residualized licensing share
}
node_labels = {
    "U" : "U\n(Unobservables:\nability, risk aversion)",
    "X" : "X\n(Age, education,\ngender, marital status)",
    "D" : "D\n(Licensed)",
    "Y" : "Y\n(Occupational switching\n& wage growth)",
    "Z" : "Z\n(Residualized occ-state\nlicensing share)",
}
node_colors = {
    "U" : "#d3d3d3",
    "X" : "#add8e6",
    "D" : "#90ee90",
    "Y" : "#ffb6c1",
    "Z" : "#ffd700",
}

for key, (x, y) in nodes.items():
    circle = plt.Circle((x, y), 0.7, color=node_colors[key], 
                         ec="black", linewidth=1.5, zorder=3)
    ax.add_patch(circle)
    ax.text(x, y, node_labels[key], ha="center", va="center",
            fontsize=7, zorder=4)
arrows = [
    ("U", "D", "red"),    # Unobservables -> Treatment (backdoor)
    ("U", "Y", "red"),    # Unobservables -> Outcome (backdoor)
    ("X", "D", "black"),  # Controls -> Treatment
    ("X", "Y", "black"),  # Controls -> Outcome
    ("D", "Y", "black"),  # Treatment -> Outcome (causal path)
    ("Z", "D", "blue"),   # Instrument -> Treatment
]
def draw_arrow(ax, start, end, color, nodes, curve=0.0):
    x1, y1 = nodes[start]
    x2, y2 = nodes[end]
    
    import numpy as np
    dx, dy = x2 - x1, y2 - y1
    dist = np.sqrt(dx**2 + dy**2)
    ux, uy = dx/dist, dy/dist
    
    x1s = x1 + ux * 0.7
    y1s = y1 + uy * 0.7
    x2e = x2 - ux * 0.7
    y2e = y2 - uy * 0.7
    
    ax.annotate("",
        xy=(x2e, y2e),
        xytext=(x1s, y1s),
        arrowprops=dict(
            arrowstyle="->",
            color=color,
            lw=1.8,
            connectionstyle=f"arc3,rad={curve}"
        ),
        zorder=2
    )
draw_arrow(ax, "U", "D", "red",   nodes, curve=-0.2)
draw_arrow(ax, "U", "Y", "red",   nodes, curve=0.2)
draw_arrow(ax, "X", "D", "black", nodes)
draw_arrow(ax, "X", "Y", "black", nodes, curve=-0.2)
draw_arrow(ax, "D", "Y", "black", nodes)
draw_arrow(ax, "Z", "D", "blue",  nodes)

legend_elements = [
    mpatches.Patch(color="black", label="Observable path"),
    mpatches.Patch(color="red",   label="Backdoor path (unobservables)"),
    mpatches.Patch(color="blue",  label="Instrumental variable path"),
]
ax.legend(handles=legend_elements, loc="upper left", fontsize=9,
          framealpha=0.8)

ax.set_title("Causal Graph: Occupational Licensing and Labor Market Fluidity",
             fontsize=11, pad=10)

plt.tight_layout()
plt.savefig("files/causalgraph_licensing.png", dpi=150, bbox_inches="tight")
plt.close()

