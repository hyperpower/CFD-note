# Allow direct execution from any working directory.
if __name__ == "__main__":
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parents[4]))

import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from matplotlib import font_manager
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch


def draw(ctx):
    font_file = Path(__file__).resolve().parents[4] / "fonts" / "NotoSerifSC-Regular.ttf"
    font_manager.fontManager.addfont(str(font_file))
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=str(font_file)).get_name()

    fig, ax = ctx.subplots(kind="square", dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_aspect("equal")
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 6)
    ax.set_xlabel(r"$x$")
    ax.set_ylabel(r"$y$", rotation=0, labelpad=12)
    ax.set_xticks(range(7))
    ax.set_yticks(range(7))
    ax.tick_params(direction="in", length=4)

    # For u=x, v=-y, streamlines satisfy x*y=constant.
    for level in (0.7, 2.0, 4.0, 6.0, 9.0, 13.0, 20.0):
        xs = np.linspace(level / 6, 6, 500)
        ax.plot(xs, level / xs, color="#6CAACC", linewidth=0.85, zorder=1)
        x_arrow = max(1.2, min(4.2, np.sqrt(level) * 1.15))
        x_end = x_arrow * 1.10
        ax.add_patch(FancyArrowPatch(
            (x_arrow, level / x_arrow), (x_end, level / x_end),
            arrowstyle="-|>", mutation_scale=9, linewidth=0.85,
            color="#6CAACC", zorder=2,
        ))

    ax.add_patch(Circle((1.5, 4.0), 1.0, fill=False,
                        edgecolor="#11457F", linewidth=1.8, zorder=3))
    ax.plot(1.5, 4.0, "ko", markersize=3, zorder=4)
    ax.annotate(r"$(1.5,\,4)$", xy=(1.5, 4.0), xytext=(0, -11),
                textcoords="offset points", ha="center", va="top",
                fontsize=ctx.text_size("annotation", 10))
    angle = np.deg2rad(35)
    end = (1.5 + np.cos(angle), 4.0 + np.sin(angle))
    ax.add_patch(FancyArrowPatch((1.5, 4.0), end, arrowstyle="->",
                                 mutation_scale=11, linewidth=1.0,
                                 color="black", shrinkA=0, shrinkB=0, zorder=5))
    ax.text(1.5 + 0.47 * np.cos(angle) - 0.11 * np.sin(angle),
            4.0 + 0.47 * np.sin(angle) + 0.11 * np.cos(angle),
            r"$R=1$", rotation=35, rotation_mode="anchor",
            ha="center", va="bottom", fontsize=ctx.text_size("annotation", 11), zorder=6)
    fig.tight_layout()
    ctx.save(fig)
    plt.close(fig)

def draw_t07(ctx):
    """Analytical interface at t=0.7 in the original domain."""
    font_file = Path(__file__).resolve().parents[4] / "fonts" / "NotoSerifSC-Regular.ttf"
    font_manager.fontManager.addfont(str(font_file))
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=str(font_file)).get_name()
    radius, time = 1.0, 0.7
    center = (1.5 * radius * np.exp(time), 4.0 * radius * np.exp(-time))
    a, b = radius * np.exp(time), radius * np.exp(-time)
    fig, ax = ctx.subplots(kind="square", dpi=300)
    ax.set_aspect("equal")
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 6)
    ax.set_xlabel(r"$x$")
    ax.set_ylabel(r"$y$", rotation=0, labelpad=12)
    ax.set_xticks(range(7))
    ax.set_yticks(range(7))
    ax.tick_params(direction="in", length=4)
    for level in (0.7, 2.0, 4.0, 6.0, 9.0, 13.0, 20.0):
        xs = np.linspace(level / 6, 6, 500)
        ax.plot(xs, level / xs, color="#6CAACC", linewidth=0.85, zorder=1)
        x_arrow = max(1.2, min(4.2, np.sqrt(level) * 1.15))
        ax.add_patch(FancyArrowPatch(
            (x_arrow, level / x_arrow), (x_arrow * 1.1, level / (x_arrow * 1.1)),
            arrowstyle="-|>", mutation_scale=9, linewidth=0.85,
            color="#6CAACC", zorder=2,
        ))
    ax.add_patch(Ellipse(center, 2 * a, 2 * b, fill=False,
                         edgecolor="#11457F", linewidth=1.8, zorder=3))
    ax.plot(*center, "ko", markersize=3, zorder=4)
    ax.annotate(rf"$({center[0]:.2f},\,{center[1]:.2f})$", xy=center, xytext=(0, -22),
                textcoords="offset points", ha="center", va="top",
                fontsize=ctx.text_size("annotation", 11))
    ax.text(0.03, 0.97, r"$t=0.7,\quad R=1$", transform=ax.transAxes,
            ha="left", va="top", fontsize=ctx.text_size("annotation", 11))
    fig.tight_layout()
    ctx.save(fig)
    plt.close(fig)


if __name__ == "__main__":
    from plotting.preview import main as _preview_main
    _preview_main(__file__)
