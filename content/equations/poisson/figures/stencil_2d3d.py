# Allow direct execution from any working directory.
if __name__ == "__main__":
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parents[4]))

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


from plotting.colors import *
from plotting.plot_helper import plot_coordinate_3d_projected


def draw(ctx):
    # print(os.path.abspath(p))

    plt.rc('font', family='serif')

    cycle = plt.rcParams['axes.prop_cycle']
    colors = [prop['color'] for prop in cycle]


    fig, ax = plt.subplots(figsize=(7.5, 5), dpi=300)
    # backgroud mesh
#     xb = [0, 0, np.nan, -2, 2, np.nan,-2,  2, np.nan,-2,  2, np.nan,1,  1,  np.nan,-1,-1]
#     yb = [-2,2, np.nan,  0, 0, np.nan,-1, -1, np.nan, 1,  1, np.nan,-2,  2, np.nan,-2, 2]
#     ax.plot(xb, yb, color="lightgrey", linewidth=2, label=r"Mesh")
    #points
    xn = [0,0, 0, 1, -1, -0.9, 0.9]
    yn = [0,1, -1,0,  0, -0.8, 0.8]
    ax.plot(xn, yn, "D", color="k", linewidth=1, label='网格点 (Points)')
    #link lines
    xn = [0, 0, np.nan, -1, 1, np.nan, -0.9, 0.9]
    yn = [-1,1, np.nan,  0, 0, np.nan, -0.8, 0.8]
    ax.plot(xn, yn, color="k", linewidth=2)
    # text
    ax.text(0.02, -0.02, r'$i,j,k$',
            fontsize=16, color='black', ha='left', va='top')
    ax.text(1.02, -0.02, r'$i+1,j,k$',
            fontsize=16, color='black', ha='left', va='top')
    ax.text(-0.98, -0.02, r'$i-1,j,k$',
            fontsize=16, color='black', ha='left', va='top')
    ax.text(0.02, 0.98, r'$i,j+1,k$',
            fontsize=16, color='black', ha='left', va='top')
    ax.text(0.02, -1.02, r'$i,j-1,k$',
            fontsize=16, color='black', ha='left', va='top')
    ax.text(-0.88, -0.8, r'$i,j,k+1$',
            fontsize=16, color='black', ha='left', va='top')
    ax.text( 0.9, 0.78, r'$i,j,k-1$',
            fontsize=16, color='black', ha='left', va='top')
    # stencil value
    ax.text(-0.02, 0.02, r'-6',weight='bold',
            fontsize=20, color='black', ha='right', va='bottom')
    ax.text(0.98,  0.02, r'1',weight='bold',
            fontsize=20, color='black', ha='right', va='bottom')
    ax.text(-1.02, 0.02, r'1',weight='bold',
            fontsize=20, color='black', ha='right', va='bottom')
    ax.text(-0.02, 1.02,  r'1',weight='bold',
            fontsize=20, color='black', ha='right', va='bottom')
    ax.text(-0.02, -0.98, r'1',weight='bold',
            fontsize=20, color='black', ha='right', va='bottom')
    ax.text(-0.88, -0.8, r'1',weight='bold',
            fontsize=20, color='black', ha='right', va='bottom')
    ax.text( 0.9,  0.8, r'1',weight='bold',
            fontsize=20, color='black', ha='right', va='bottom')
    ax.text(-1.1, 0.2, r'$\frac{1}{h^2} \times$', weight='bold',
            fontsize=24, color='black', ha='right', va='bottom')

    plot_coordinate_3d_projected(ax)
    plt.axis('off')

    # ax.grid(True, linestyle='--', alpha=0.7)
    ax.legend(fontsize=12)
    ax.legend(loc="upper left", bbox_to_anchor=(1, 1))

    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_aspect('equal')

    plt.tight_layout()
    ctx.save(plt.gcf())

if __name__ == "__main__":
    from plotting.preview import main as _preview_main
    _preview_main(__file__)
