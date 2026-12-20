import os

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch


DIR_CASE = os.path.abspath(os.path.join(__file__, "../.."))
DIR_FIG = os.path.abspath(os.path.join(DIR_CASE, "fig"))

LINE_COLOR = "black"
LINE_WIDTH = 1.0 


def setup_axis():
    plt.rc("mathtext", fontset="cm")
    plt.rc("font", family="serif")

    fig, ax = plt.subplots(figsize=(6.0, 4.6), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_aspect("equal")
    ax.set_xlim(-0.38, 3.12)
    ax.set_ylim(-0.36, 3.12)
    ax.axis("off")
    return fig, ax


def draw_base_grid(ax):
    for value in range(4):
        ax.plot([value, value], [0, 3], color=LINE_COLOR, linewidth=LINE_WIDTH)
        ax.plot([0, 3], [value, value], color=LINE_COLOR, linewidth=LINE_WIDTH)

    column_labels = [r"$i-1$", r"$i$", r"$i+1$"]
    row_labels = [r"$j-1$", r"$j$", r"$j+1$"]
    for index, label in enumerate(column_labels):
        ax.text(
            index + 0.5,
            -0.13,
            label,
            fontsize=15,
            ha="center",
            va="top",
            color=LINE_COLOR,
        )
    for index, label in enumerate(row_labels):
        ax.text(
            -0.13,
            index + 0.5,
            label,
            fontsize=15,
            ha="right",
            va="center",
            color=LINE_COLOR,
        )


def draw_arrow(ax, start, end, mutation_scale=15):
    arrow = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>",
        color=LINE_COLOR,
        linewidth=LINE_WIDTH,
        mutation_scale=mutation_scale,
        shrinkA=0,
        shrinkB=0,
    )
    ax.add_patch(arrow)


def plot_velocity_flux(path):
    fig, ax = setup_axis()
    draw_base_grid(ax)

    ax.plot([1.0, 2.0], [1.80, 1.40], color=LINE_COLOR, linewidth=LINE_WIDTH)

    draw_arrow(ax, (1.00, 1.52), (0.60, 1.52))
    draw_arrow(ax, (2.00, 1.52), (2.60, 1.52))

    ax.text(
        0.53,
        1.23,
        r"$U_{i-\frac{1}{2},j}$",
        fontsize=16,
        ha="center",
        va="center",
        color=LINE_COLOR,
    )
    ax.text(
        2.67,
        1.23,
        r"$U_{i+\frac{1}{2},j}$",
        fontsize=16,
        ha="center",
        va="center",
        color=LINE_COLOR,
    )

    fig.savefig(
        os.path.join(path, "interface_advection_velocity_flux.png"),
        facecolor="white",
        bbox_inches="tight",
        pad_inches=0.04,
    )
    plt.close(fig)


def draw_lower_subcells(ax):
    ax.plot([0.60, 0.60], [1.0, 2.0], color=LINE_COLOR, linewidth=LINE_WIDTH)
    ax.plot([2.60, 2.60], [1.0, 2.0], color=LINE_COLOR, linewidth=LINE_WIDTH)


def draw_label_arrow(ax, text_xy, tip_xy, label):
    draw_arrow(ax, text_xy, tip_xy, mutation_scale=13)
    ax.text(
        text_xy[0],
        text_xy[1] - 0.10,
        label,
        fontsize=16,
        ha="center",
        va="top",
        color=LINE_COLOR,
    )


def plot_volume_regions(path):
    fig, ax = setup_axis()
    draw_base_grid(ax)
    draw_lower_subcells(ax)

    ax.plot([0.60, 2.60], [1.80, 1.40], color=LINE_COLOR, linewidth=LINE_WIDTH)

    draw_label_arrow(ax, (0.43, 0.72), (0.72, 1.16), r"$VL_{i,j}$")
    draw_label_arrow(ax, (1.52, 0.72), (1.52, 1.16), r"$VC_{i,j}$")
    draw_label_arrow(ax, (2.52, 0.72), (2.32, 1.16), r"$VR_{i,j}$")

    fig.savefig(
        os.path.join(path, "interface_advection_volume_regions.png"),
        facecolor="white",
        bbox_inches="tight",
        pad_inches=0.04,
    )
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(DIR_FIG, exist_ok=True)
    plot_velocity_flux(DIR_FIG)
    plot_volume_regions(DIR_FIG)
