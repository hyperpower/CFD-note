# Allow direct execution from any working directory.
if __name__ == "__main__":
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parents[4]))

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


from plotting.colors import *


def draw(ctx):
    # print(os.path.abspath(p))

    plt.rc('font', family='serif')

    cycle = plt.rcParams['axes.prop_cycle']
    colors = [prop['color'] for prop in cycle]

        # 生成数据
    x = [0, 0, 5, 5, 0]
    y = [0, 5, 5, 0, 0]

    # 创建图形
    fig, ax = plt.subplots(figsize=(7.5, 5), dpi=300)

    # 绘制正弦曲线
    ax.plot(x, y, label='边界 (Boundary)', color=colors[0], linewidth=2)
    rect = Rectangle((0, 0), 5, 5,
                    facecolor=colors[0],
                    alpha=0.2,
                    label='计算域 (Domain)')
    ax.add_patch(rect)
    # mathbb
    # mathcal
    # mathscr
    ax.text(2.5, 2.5, r'$\Omega^2$',
            fontsize=16, color='black', ha='center', va='bottom')
    ax.plot([1.7, 2], [5, 5.2], color="k", linewidth=1)
    ax.text(2., 5.2, r'$\Gamma$',
        fontsize=16, color='black', ha='left', va='bottom')


        # ax.set_title(r'The Sine Function: $y = \sin(x)$', fontsize=16, pad=10)
    ax.set_xlabel(r'$x$', fontsize=16)
    ax.set_ylabel(r'$y$', fontsize=16)

    # ax.grid(True, linestyle='--', alpha=0.7)
    ax.legend(fontsize=12)
    ax.legend(loc="upper left", bbox_to_anchor=(1, 1))

    ax.set_xlim(-1, 6)
    ax.set_ylim(-1, 6)
    ax.set_aspect('equal')

    plt.tight_layout()
    ctx.save(plt.gcf())

if __name__ == "__main__":
    from plotting.preview import main as _preview_main
    _preview_main(__file__)
