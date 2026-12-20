import os
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch, Polygon
from matplotlib.path import Path
from shapely.geometry import Point as ShapelyPoint
from shapely.geometry import Polygon as ShapelyPolygon


DIR_CASE = os.path.abspath(os.path.join(__file__, "../.."))
DIR_THIS = os.path.abspath(os.path.join(__file__, "../"))
DIR_FIG = os.path.abspath(os.path.join(DIR_CASE, "fig"))
DIR_SOURCE = os.path.abspath(os.path.join(DIR_CASE, "../"))
DIR_PYSCRIPT = os.path.abspath(os.path.join(DIR_SOURCE, "_scripts"))

sys.path.append(DIR_PYSCRIPT)
from env_para import *
from plot_helper import add_short_arrow, plot_coordinate_2d

plt.style.use(os.path.join(DIR_PYSCRIPT, "web.mplstyle"))

CIRCLE_CENTER = np.array([2.0, 1.55])
CIRCLE_RADIUS = 1.0
TRIANGLE_POINTS = np.array([
    [0.75, 0.45],
    [3.85, 0.95],
    [1.45, 3.05],
])
def add_intersection(ax, cx, cy, radius, triangle_points):
    nx, ny = 350, 350
    xs = np.linspace(0.35, 4.15, nx)
    ys = np.linspace(0.15, 3.35, ny)
    X, Y = np.meshgrid(xs, ys)
    points = np.column_stack([X.ravel(), Y.ravel()])
    inside_triangle = Path(triangle_points).contains_points(points)
    inside_triangle = inside_triangle.reshape(X.shape)
    inside_circle = (X - cx) ** 2 + (Y - cy) ** 2 <= radius ** 2
    inside_intersection = inside_triangle & inside_circle
    ax.contourf(X, Y, inside_intersection.astype(float),
                levels=[0.5, 1.5],
                colors=["yellow"],
                alpha=0.89)


def add_base_geometry(ax, cx, cy, radius, triangle_points, colors):
    triangle = Polygon(triangle_points,
                       closed=True,
                       facecolor=colors[2],
                       edgecolor=colors[2],
                       alpha=0.16,
                       linewidth=2,
                       label=r"Triangle")
    ax.add_patch(triangle)

    circle = Circle((cx, cy), radius,
                    facecolor=colors[0],
                    edgecolor=colors[0],
                    alpha=0.16,
                    linewidth=2,
                    label=r"Circle")
    ax.add_patch(circle)

    theta = np.linspace(0.0, 2.0 * np.pi, 400)
    ax.plot(cx + radius * np.cos(theta),
            cy + radius * np.sin(theta),
            color=colors[0],
            linewidth=2)

    closed_triangle = np.vstack([triangle_points, triangle_points[0]])
    ax.plot(closed_triangle[:, 0], closed_triangle[:, 1],
            color=colors[2], linewidth=2)


def add_intersection_grid(ax, cx, cy, radius, triangle_points, xlim, ylim):
    nx, ny = 500, 500
    xs = np.linspace(xlim[0], xlim[1], nx)
    ys = np.linspace(ylim[0], ylim[1], ny)
    X, Y = np.meshgrid(xs, ys)
    points = np.column_stack([X.ravel(), Y.ravel()])
    inside_triangle = Path(triangle_points).contains_points(points)
    inside_triangle = inside_triangle.reshape(X.shape)
    inside_circle = (X - cx) ** 2 + (Y - cy) ** 2 <= radius ** 2
    inside_intersection = inside_triangle & inside_circle
    ax.contourf(X, Y, inside_intersection.astype(float),
                levels=[0.5, 1.5],
                colors=["yellow"],
                alpha=0.89)


def triangle_area_2d(points):
    edge_1 = points[1] - points[0]
    edge_2 = points[2] - points[0]
    return 0.5 * abs(edge_1[0] * edge_2[1] - edge_1[1] * edge_2[0])


def point_label(point):
    return f"({point[0]:.1f},{point[1]:.1f})"


def geometry_legend_handles(circle_center, radius, triangle_points):
    return [
        Line2D([], [], linestyle="none",
               label=rf"$C={point_label(circle_center)}$"),
        Line2D([], [], linestyle="none",
               label=rf"$R={radius:.1f}$"),
        Line2D([], [], linestyle="none",
               label=rf"$P_1={point_label(triangle_points[0])}$"),
        Line2D([], [], linestyle="none",
               label=rf"$P_2={point_label(triangle_points[1])}$"),
        Line2D([], [], linestyle="none",
               label=rf"$P_3={point_label(triangle_points[2])}$"),
    ]


def segment_circle_intersections(point_a, point_b, radius):
    direction = point_b - point_a
    a = np.dot(direction, direction)
    b = 2.0 * np.dot(point_a, direction)
    c = np.dot(point_a, point_a) - radius ** 2
    discriminant = b ** 2 - 4.0 * a * c
    if discriminant < 0.0:
        return []

    sqrt_discriminant = np.sqrt(discriminant)
    roots = [
        (-b - sqrt_discriminant) / (2.0 * a),
        (-b + sqrt_discriminant) / (2.0 * a),
    ]
    roots = sorted(root for root in roots if 0.0 <= root <= 1.0)
    return [point_a + root * direction for root in roots]


def circle_triangle_intersection_area(circle_center, radius, triangle_points):
    circle = ShapelyPoint(circle_center).buffer(radius, quad_segs=512)
    triangle = ShapelyPolygon(triangle_points)
    return circle.intersection(triangle).area


def add_point_labels(ax, triangle_points):
    labels = [r"$P_1(x_1,y_1)$", r"$P_2(x_2,y_2)$", r"$P_3(x_3,y_3)$"]
    offsets = [(-0.10, -0.20), (0.14, -0.02), (-0.10, 0.18)]
    alignments = [("right", "top"), ("left", "center"), ("left", "bottom")]
    for point, label, offset, alignment in zip(triangle_points, labels, offsets, alignments):
        ax.plot(point[0], point[1], "o", color="k", markersize=5)
        ax.text(point[0] + offset[0], point[1] + offset[1],
                label, fontsize=15, ha=alignment[0], va=alignment[1])


def add_orientation_arrows(ax, origin, triangle_points, colors):
    origin = np.asarray(origin, dtype=float)
    orientation_colors = [colors[1], colors[3], "tab:green"]
    point_triplets = [
        (origin, triangle_points[0], triangle_points[1], orientation_colors[0]),
        (origin, triangle_points[1], triangle_points[2], orientation_colors[1]),
        (origin, triangle_points[2], triangle_points[0], orientation_colors[2]),
    ]

    for p0, p1, p2, color in point_triplets:
        vertices = [p0, p1, p2]
        for index, start in enumerate(vertices):
            end = vertices[(index + 1) % len(vertices)]
            third = vertices[(index + 2) % len(vertices)]
            edge = end - start
            normal = np.array([-edge[1], edge[0]])
            mid = 0.5 * (start + end)
            offset_sign = 1.0
            if np.dot(third - mid, normal) < 0.0:
                offset_sign = -1.0
            add_short_arrow(ax, start, end, offset_sign=offset_sign, color=color)


def plot(path):
    plt.rc("mathtext", fontset="cm")
    plt.rc("font", family="serif")

    cycle = plt.rcParams["axes.prop_cycle"]
    colors = [prop["color"] for prop in cycle]

    cx, cy = CIRCLE_CENTER
    radius = CIRCLE_RADIUS
    triangle_points = TRIANGLE_POINTS

    fig, ax = plt.subplots(figsize=(7.5, 5), dpi=300)

    add_base_geometry(ax, cx, cy, radius, triangle_points, colors)
    add_intersection(ax, cx, cy, radius, triangle_points)

    ax.plot(cx, cy, ".", color="k", markersize=8)
    ax.text(cx - 0.08, cy - 0.12, r"$(c_x,c_y)$",
            fontsize=16, ha="right", va="top")

    angle = np.deg2rad(34)
    xr = cx + radius * np.cos(angle)
    yr = cy + radius * np.sin(angle)
    ax.annotate("",
                xy=(xr, yr),
                xytext=(cx, cy),
                arrowprops=dict(arrowstyle="->", linewidth=1.5))
    ax.text((cx + xr) * 0.5 + 0.08, (cy + yr) * 0.5 - 0.04,
            r"$R$", fontsize=18, ha="left", va="center")

    add_point_labels(ax, triangle_points)

    ax.text(2.35, 1.55, r"$T\cap C$",
            fontsize=18, ha="center", va="center")

    handles = [
        Patch(facecolor=colors[0], edgecolor=colors[0],
              alpha=0.16, label=r"Circle $C$"),
        Patch(facecolor=colors[2], edgecolor=colors[2],
              alpha=0.16, label=r"Triangle $T$"),
        Patch(facecolor="yellow", edgecolor="none",
              alpha=0.89, label=r"$T\cap C$"),
        Line2D([0], [0], marker="o", color="k", linestyle="none",
               markersize=5, label=r"Vertices"),
    ]
    ax.legend(handles=handles, loc="upper right",
              fontsize=12)

    ax.set_xlim(0.25, 4.25)
    ax.set_ylim(0.05, 3.45)
    ax.set_aspect("equal")
    ax.axis("off")

    plt.tight_layout()
    plt.savefig(os.path.join(path, "circle_triangle_area.png"))


def plot_decomposition(path):
    plt.rc("mathtext", fontset="cm")
    plt.rc("font", family="serif")

    cycle = plt.rcParams["axes.prop_cycle"]
    colors = [prop["color"] for prop in cycle]

    cx, cy = CIRCLE_CENTER
    radius = CIRCLE_RADIUS
    origin = CIRCLE_CENTER
    triangle_points = TRIANGLE_POINTS

    fig, ax = plt.subplots(figsize=(7.5, 5), dpi=300)

    add_base_geometry(ax, cx, cy, radius, triangle_points, colors)
    add_intersection(ax, cx, cy, radius, triangle_points)

    for point in triangle_points:
        ax.plot([cx, point[0]], [cy, point[1]],
                "--", color="0.35", linewidth=1.4)

    plot_coordinate_2d(ax, origin=(cx, cy), length=0.46, width=0.012, fontsize=16)

    ax.plot(cx, cy, "o", color="k", markersize=5)
    ax.text(cx, cy - 0.05, r"$O$",
            fontsize=17, ha="center", va="top")

    add_point_labels(ax, triangle_points)
    add_orientation_arrows(ax, origin, triangle_points, colors)

    labels = [
        (2.0, 1.05, r"$\triangle OP_1P_2$", "k"),
        (2.30, 1.80, r"$\triangle OP_2P_3$", "k"),
        (1.45, 1.60, r"$\triangle OP_3P_1$", "k"),
    ]
    for x, y, label, color in labels:
        ax.text(x, y, label, fontsize=14, color=color,
                ha="center", va="center")

    handles = [
        Patch(facecolor=colors[0], edgecolor=colors[0],
              alpha=0.16, label=r"Circle $C$"),
        Patch(facecolor=colors[2], edgecolor=colors[2],
              alpha=0.16, label=r"Triangle $T$"),
        Line2D([0], [0], color="0.35", linestyle="--",
               linewidth=1.4, label=r"$OP_i$"),
        Line2D([0], [0], color=colors[1], linewidth=1.4,
               label=r"Orientation"),
    ]
    ax.legend(handles=handles, loc="upper right",
              fontsize=12)

    ax.set_xlim(0.25, 4.25)
    ax.set_ylim(0.05, 3.45)
    ax.set_aspect("equal")
    ax.axis("off")

    plt.tight_layout()
    plt.savefig(os.path.join(path, "circle_triangle_decomposition.png"))


def plot_component(path):
    plt.rc("mathtext", fontset="cm")
    plt.rc("font", family="serif")

    cycle = plt.rcParams["axes.prop_cycle"]
    colors = [prop["color"] for prop in cycle]

    cx, cy = CIRCLE_CENTER
    radius = CIRCLE_RADIUS
    origin = CIRCLE_CENTER
    point_a = TRIANGLE_POINTS[1]
    point_b = TRIANGLE_POINTS[2]
    component_points = np.array([origin, point_a, point_b])

    fig, ax = plt.subplots(figsize=(7.5, 5), dpi=300)

    circle = Circle((cx, cy), radius,
                    facecolor=colors[0],
                    edgecolor=colors[0],
                    alpha=0.16,
                    linewidth=2,
                    label=r"Circle")
    ax.add_patch(circle)

    theta = np.linspace(0.0, 2.0 * np.pi, 400)
    ax.plot(cx + radius * np.cos(theta),
            cy + radius * np.sin(theta),
            color=colors[0],
            linewidth=2)

    component = Polygon(component_points,
                        closed=True,
                        facecolor=colors[2],
                        edgecolor=colors[2],
                        alpha=0.16,
                        linewidth=2)
    ax.add_patch(component)

    add_intersection(ax, cx, cy, radius, component_points)

    closed_component = np.vstack([component_points, component_points[0]])
    ax.plot(closed_component[:, 0], closed_component[:, 1],
            color=colors[2], linewidth=2)

    other_components = [
        np.array([origin, TRIANGLE_POINTS[0], TRIANGLE_POINTS[1], origin]),
        np.array([origin, TRIANGLE_POINTS[2], TRIANGLE_POINTS[0], origin]),
    ]
    for points in other_components:
        ax.plot(points[:, 0], points[:, 1],
                "--", color="0.45", linewidth=1.4)

    plot_coordinate_2d(ax, origin=(cx, cy), length=0.46, width=0.012, fontsize=16)

    ax.plot(cx, cy, "o", color="k", markersize=5)
    ax.text(cx, cy - 0.05, r"$O$",
            fontsize=17, ha="center", va="top")

    point_labels = [
        (point_a, r"$A$", (0.12, -0.02), ("center", "center")),
        (point_b, r"$B$", (-0.08, 0.10), ("center", "bottom")),
    ]
    for point, label, offset, alignment in point_labels:
        ax.plot(point[0], point[1], "o", color="k", markersize=5)
        ax.text(point[0] + offset[0], point[1] + offset[1],
                label, fontsize=17, ha=alignment[0], va=alignment[1])

    for start, end in [(origin, point_a), (point_a, point_b), (point_b, origin)]:
        add_short_arrow(ax, start, end, offset_sign=1.0, color=colors[1])

    ax.text(2.35, 1.8, r"$\triangle OAB$",
            fontsize=17, ha="center", va="center")

    handles = [
        Patch(facecolor=colors[0], edgecolor=colors[0],
              alpha=0.16, label=r"Circle $C$"),
        Patch(facecolor=colors[2], edgecolor=colors[2],
              alpha=0.16, label=r"$\triangle OAB$"),
        Patch(facecolor="yellow", edgecolor="none",
              alpha=0.89, label=r"$\triangle OAB\cap C$"),
        Line2D([0], [0], color=colors[1], linewidth=1.4,
               label=r"$O\to A\to B$"),
    ]
    ax.legend(handles=handles, loc="upper right",
              fontsize=12)

    ax.set_xlim(0.25, 4.25)
    ax.set_ylim(0.05, 3.45)
    ax.set_aspect("equal")
    ax.axis("off")

    plt.tight_layout()
    plt.savefig(os.path.join(path, "circle_triangle_component.png"))


def plot_component_inside(path):
    plt.rc("mathtext", fontset="cm")
    plt.rc("font", family="serif")

    cycle = plt.rcParams["axes.prop_cycle"]
    colors = [prop["color"] for prop in cycle]

    cx, cy = CIRCLE_CENTER
    radius = CIRCLE_RADIUS
    origin = CIRCLE_CENTER
    point_a = origin + np.array([0.62, -0.28])
    point_b = origin + np.array([0.12, 0.68])
    component_points = np.array([origin, point_a, point_b])

    fig, ax = plt.subplots(figsize=(7.5, 5), dpi=300)

    circle = Circle((cx, cy), radius,
                    facecolor=colors[0],
                    edgecolor=colors[0],
                    alpha=0.16,
                    linewidth=2)
    ax.add_patch(circle)

    theta = np.linspace(0.0, 2.0 * np.pi, 400)
    ax.plot(cx + radius * np.cos(theta),
            cy + radius * np.sin(theta),
            color=colors[0],
            linewidth=2)

    component = Polygon(component_points,
                        closed=True,
                        facecolor=colors[2],
                        edgecolor=colors[2],
                        alpha=0.16,
                        linewidth=2)
    ax.add_patch(component)

    add_intersection(ax, cx, cy, radius, component_points)

    closed_component = np.vstack([component_points, component_points[0]])
    ax.plot(closed_component[:, 0], closed_component[:, 1],
            color=colors[2], linewidth=2)

    plot_coordinate_2d(ax, origin=(cx, cy), length=0.46, width=0.012, fontsize=16)

    ax.plot(cx, cy, "o", color="k", markersize=5)
    ax.text(cx, cy - 0.06, r"$O$",
            fontsize=17, ha="center", va="top")

    point_labels = [
        (point_a, r"$A$", (0.10, -0.03), ("left", "center")),
        (point_b, r"$B$", (0.03, 0.12), ("center", "bottom")),
    ]
    for point, label, offset, alignment in point_labels:
        ax.plot(point[0], point[1], "o", color="k", markersize=5)
        ax.text(point[0] + offset[0], point[1] + offset[1],
                label, fontsize=17, ha=alignment[0], va=alignment[1])

    for start, end in [(origin, point_a), (point_a, point_b), (point_b, origin)]:
        add_short_arrow(ax, start, end, offset_sign=1.0, color=colors[1])

    ax.text(2.25, 1.75, r"$\triangle OAB\subset C$",
            fontsize=17, ha="center", va="center")

    handles = [
        Patch(facecolor=colors[0], edgecolor=colors[0],
              alpha=0.16, label=r"Circle $C$"),
        Patch(facecolor=colors[2], edgecolor=colors[2],
              alpha=0.16, label=r"$\triangle OAB$"),
        Patch(facecolor="yellow", edgecolor="none",
              alpha=0.89, label=r"$\triangle OAB\cap C$"),
        Line2D([0], [0], color=colors[1], linewidth=1.4,
               label=r"$O\to A\to B$"),
    ]
    ax.legend(handles=handles, loc="upper right",
              fontsize=12)

    ax.set_xlim(0.75, 3.25)
    ax.set_ylim(0.45, 2.85)
    ax.set_aspect("equal")
    ax.axis("off")

    plt.tight_layout()
    plt.savefig(os.path.join(path, "circle_triangle_component_inside.png"))


def plot_component_outside_no_cross(path):
    plt.rc("mathtext", fontset="cm")
    plt.rc("font", family="serif")

    cycle = plt.rcParams["axes.prop_cycle"]
    colors = [prop["color"] for prop in cycle]

    cx, cy = CIRCLE_CENTER
    radius = CIRCLE_RADIUS
    origin = CIRCLE_CENTER
    point_a = origin + np.array([1.35, 0.22])
    point_b = origin + np.array([0.48, 1.36])
    component_points = np.array([origin, point_a, point_b])

    fig, ax = plt.subplots(figsize=(7.5, 5), dpi=300)

    circle = Circle((cx, cy), radius,
                    facecolor=colors[0],
                    edgecolor=colors[0],
                    alpha=0.16,
                    linewidth=2)
    ax.add_patch(circle)

    theta = np.linspace(0.0, 2.0 * np.pi, 400)
    ax.plot(cx + radius * np.cos(theta),
            cy + radius * np.sin(theta),
            color=colors[0],
            linewidth=2)

    component = Polygon(component_points,
                        closed=True,
                        facecolor=colors[2],
                        edgecolor=colors[2],
                        alpha=0.16,
                        linewidth=2)
    ax.add_patch(component)

    closed_component = np.vstack([component_points, component_points[0]])
    ax.plot(closed_component[:, 0], closed_component[:, 1],
            color=colors[2], linewidth=2)

    arc_angles = np.linspace(np.arctan2(point_a[1] - cy, point_a[0] - cx),
                             np.arctan2(point_b[1] - cy, point_b[0] - cx),
                             120)
    sector_points = np.column_stack([
        cx + radius * np.cos(arc_angles),
        cy + radius * np.sin(arc_angles),
    ])
    sector = np.vstack([origin, sector_points, origin])
    ax.add_patch(Polygon(sector,
                         closed=True,
                         facecolor="yellow",
                         edgecolor="none",
                         alpha=0.89))

    plot_coordinate_2d(ax, origin=(cx, cy), length=0.46, width=0.012, fontsize=16)

    ax.plot(cx, cy, "o", color="k", markersize=5)
    ax.text(cx, cy - 0.06, r"$O$",
            fontsize=17, ha="center", va="top")

    point_labels = [
        (point_a, r"$A$", (0.12, -0.02), ("left", "center")),
        (point_b, r"$B$", (0.02, 0.13), ("center", "bottom")),
    ]
    for point, label, offset, alignment in point_labels:
        ax.plot(point[0], point[1], "o", color="k", markersize=5)
        ax.text(point[0] + offset[0], point[1] + offset[1],
                label, fontsize=17, ha=alignment[0], va=alignment[1])

    for start, end in [(origin, point_a), (point_a, point_b), (point_b, origin)]:
        add_short_arrow(ax, start, end, offset_sign=1.0, color=colors[1])

    ax.text(2.85, 2.18, r"$AB\cap C=\varnothing$",
            fontsize=16, ha="center", va="center")
    ax.text(2.40, 2.05, r"$A_{\mathrm{sector}}(A,B)$",
            fontsize=16, ha="center", va="center")

    handles = [
        Patch(facecolor=colors[0], edgecolor=colors[0],
              alpha=0.16, label=r"Circle $C$"),
        Patch(facecolor=colors[2], edgecolor=colors[2],
              alpha=0.16, label=r"$\triangle OAB$"),
        Patch(facecolor="yellow", edgecolor="none",
              alpha=0.89, label=r"Sector"),
        Line2D([0], [0], color=colors[1], linewidth=1.4,
               label=r"$O\to A\to B$"),
    ]
    ax.legend(handles=handles, loc="upper right",
              fontsize=12)

    ax.set_xlim(0.75, 3.75)
    ax.set_ylim(0.45, 3.25)
    ax.set_aspect("equal")
    ax.axis("off")

    plt.tight_layout()
    plt.savefig(os.path.join(path, "circle_triangle_component_outside_no_cross.png"))


def plot_component_outside_cross(path):
    plt.rc("mathtext", fontset="cm")
    plt.rc("font", family="serif")

    cycle = plt.rcParams["axes.prop_cycle"]
    colors = [prop["color"] for prop in cycle]

    cx, cy = CIRCLE_CENTER
    radius = CIRCLE_RADIUS
    origin = CIRCLE_CENTER
    point_a = origin + np.array([1.45, -0.30])
    point_b = origin + np.array([-0.35, 1.42])
    component_points = np.array([origin, point_a, point_b])

    fig, ax = plt.subplots(figsize=(7.5, 5), dpi=300)

    circle = Circle((cx, cy), radius,
                    facecolor=colors[0],
                    edgecolor=colors[0],
                    alpha=0.16,
                    linewidth=2)
    ax.add_patch(circle)

    theta = np.linspace(0.0, 2.0 * np.pi, 400)
    ax.plot(cx + radius * np.cos(theta),
            cy + radius * np.sin(theta),
            color=colors[0],
            linewidth=2)

    component = Polygon(component_points,
                        closed=True,
                        facecolor=colors[2],
                        edgecolor=colors[2],
                        alpha=0.16,
                        linewidth=2)
    ax.add_patch(component)
    add_intersection(ax, cx, cy, radius, component_points)

    closed_component = np.vstack([component_points, component_points[0]])
    ax.plot(closed_component[:, 0], closed_component[:, 1],
            color=colors[2], linewidth=2)

    direction = point_b - point_a
    a = np.dot(direction, direction)
    b = 2.0 * np.dot(point_a - origin, direction)
    c = np.dot(point_a - origin, point_a - origin) - radius ** 2
    roots = np.sort([
        (-b - np.sqrt(b ** 2 - 4.0 * a * c)) / (2.0 * a),
        (-b + np.sqrt(b ** 2 - 4.0 * a * c)) / (2.0 * a),
    ])
    point_k1 = point_a + roots[0] * direction
    point_k2 = point_a + roots[1] * direction

    ax.plot([point_k1[0], point_k2[0]],
            [point_k1[1], point_k2[1]],
            color="k",
            linewidth=2.5)
    ax.plot([cx, point_k1[0]], [cy, point_k1[1]],
            "--", color="k", linewidth=1.4)
    ax.plot([cx, point_k2[0]], [cy, point_k2[1]],
            "--", color="k", linewidth=1.4)

    plot_coordinate_2d(ax, origin=(cx, cy), length=0.46, width=0.012, fontsize=16)

    ax.plot(cx, cy, "o", color="k", markersize=5)
    ax.text(cx, cy - 0.06, r"$O$",
            fontsize=17, ha="center", va="top")

    point_labels = [
        (point_a, r"$A$", (0.10, -0.04), ("left", "center")),
        (point_b, r"$B$", (-0.04, 0.12), ("right", "bottom")),
        (point_k1, r"$K_1$", (0.04, 0.14), ("left", "top")),
        (point_k2, r"$K_2$", (0.04, 0.13), ("right", "bottom")),
    ]
    for point, label, offset, alignment in point_labels:
        ax.plot(point[0], point[1], "o", color="k", markersize=5)
        ax.text(point[0] + offset[0], point[1] + offset[1],
                label, fontsize=16, ha=alignment[0], va=alignment[1])

    for start, end in [(origin, point_a), (point_a, point_b), (point_b, origin)]:
        add_short_arrow(ax, start, end, offset_sign=1.0, color=colors[1])

    ax.text(2.25, 1.90, r"$K_1K_2\subset C$",
            fontsize=16, ha="center", va="center")

    handles = [
        Patch(facecolor=colors[0], edgecolor=colors[0],
              alpha=0.16, label=r"Circle $C$"),
        Patch(facecolor=colors[2], edgecolor=colors[2],
              alpha=0.16, label=r"$\triangle OAB$"),
        Patch(facecolor="yellow", edgecolor="none",
              alpha=0.89, label=r"$\triangle OAB\cap C$"),
        Line2D([0], [0], color="k", linewidth=2.5,
               label=r"$K_1K_2$"),
    ]
    ax.legend(handles=handles, loc="upper right",
              fontsize=12)

    ax.set_xlim(0.55, 3.75)
    ax.set_ylim(0.35, 3.25)
    ax.set_aspect("equal")
    ax.axis("off")

    plt.tight_layout()
    plt.savefig(os.path.join(path, "circle_triangle_component_outside_cross.png"))


def plot_component_one_inside(path):
    plt.rc("mathtext", fontset="cm")
    plt.rc("font", family="serif")

    cycle = plt.rcParams["axes.prop_cycle"]
    colors = [prop["color"] for prop in cycle]

    cx, cy = CIRCLE_CENTER
    radius = CIRCLE_RADIUS
    origin = CIRCLE_CENTER
    point_a = origin + np.array([0.82, 0.12])
    point_b = origin + np.array([0.38, 1.25])
    component_points = np.array([origin, point_a, point_b])

    fig, ax = plt.subplots(figsize=(7.5, 5), dpi=300)

    circle = Circle((cx, cy), radius,
                    facecolor=colors[0],
                    edgecolor=colors[0],
                    alpha=0.16,
                    linewidth=2)
    ax.add_patch(circle)

    theta = np.linspace(0.0, 2.0 * np.pi, 400)
    ax.plot(cx + radius * np.cos(theta),
            cy + radius * np.sin(theta),
            color=colors[0],
            linewidth=2)

    component = Polygon(component_points,
                        closed=True,
                        facecolor=colors[2],
                        edgecolor=colors[2],
                        alpha=0.16,
                        linewidth=2)
    ax.add_patch(component)
    add_intersection(ax, cx, cy, radius, component_points)

    closed_component = np.vstack([component_points, component_points[0]])
    ax.plot(closed_component[:, 0], closed_component[:, 1],
            color=colors[2], linewidth=2)

    direction = point_b - point_a
    a = np.dot(direction, direction)
    b = 2.0 * np.dot(point_a - origin, direction)
    c = np.dot(point_a - origin, point_a - origin) - radius ** 2
    roots = [
        (-b - np.sqrt(b ** 2 - 4.0 * a * c)) / (2.0 * a),
        (-b + np.sqrt(b ** 2 - 4.0 * a * c)) / (2.0 * a),
    ]
    root = [value for value in roots if 0.0 <= value <= 1.0][0]
    point_k = point_a + root * direction

    ax.plot([point_a[0], point_k[0]],
            [point_a[1], point_k[1]],
            color="k",
            linewidth=2.5)
    ax.plot([cx, point_k[0]], [cy, point_k[1]],
            "--", color="k", linewidth=1.4)

    plot_coordinate_2d(ax, origin=(cx, cy), length=0.46, width=0.012, fontsize=16)

    ax.plot(cx, cy, "o", color="k", markersize=5)
    ax.text(cx, cy - 0.06, r"$O$",
            fontsize=17, ha="center", va="top")

    point_labels = [
        (point_a, r"$A$", (-0.04, -0.04), ("right", "top")),
        (point_b, r"$B$", (0.00, 0.02), ("left", "center")),
        (point_k, r"$K$", (0.04, 0.02), ("left", "bottom")),
    ]
    for point, label, offset, alignment in point_labels:
        ax.plot(point[0], point[1], "o", color="k", markersize=5)
        ax.text(point[0] + offset[0], point[1] + offset[1],
                label, fontsize=16, ha=alignment[0], va=alignment[1])

    for start, end in [(origin, point_a), (point_a, point_b), (point_b, origin)]:
        add_short_arrow(ax, start, end, offset_sign=1.0, color=colors[1])

    

    handles = [
        Patch(facecolor=colors[0], edgecolor=colors[0],
              alpha=0.16, label=r"Circle $C$"),
        Patch(facecolor=colors[2], edgecolor=colors[2],
              alpha=0.16, label=r"$\triangle OAB$"),
        Patch(facecolor="yellow", edgecolor="none",
              alpha=0.89, label=r"$\triangle OAB\cap C$"),
        Line2D([0], [0], color="k", linewidth=2.5,
               label=r"$AK$"),
    ]
    ax.legend(handles=handles, loc="upper right",
              fontsize=12)

    ax.set_xlim(0.75, 3.85)
    ax.set_ylim(0.45, 2.95)
    ax.set_aspect("equal")
    ax.axis("off")

    plt.tight_layout()
    plt.savefig(os.path.join(path, "circle_triangle_component_one_inside.png"))


def plot_case1(path):
    plt.rc("mathtext", fontset="cm")
    plt.rc("font", family="serif")

    cycle = plt.rcParams["axes.prop_cycle"]
    colors = [prop["color"] for prop in cycle]

    circle_center = np.array([0.5, 0.5])
    radius = 1.0
    triangle_points = np.array([
        [0.0, 0.0],
        [1.0, 0.5],
        [0.5, 1.3],
    ])

    cx, cy = circle_center
    circle_area = np.pi * radius ** 2
    triangle_area = triangle_area_2d(triangle_points)
    intersection_area = triangle_area

    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)

    add_base_geometry(ax, cx, cy, radius, triangle_points, colors)

    intersection = Polygon(triangle_points,
                           closed=True,
                           facecolor="yellow",
                           edgecolor="none",
                           alpha=0.89)
    ax.add_patch(intersection)

    ax.plot(cx, cy, "o", color="k", markersize=5)
    ax.text(cx - 0.04, cy - 0.04, r"$C$",
            fontsize=15, ha="right", va="top")

    angle = np.deg2rad(25)
    xr = cx + radius * np.cos(angle)
    yr = cy + radius * np.sin(angle)
    ax.annotate("",
                xy=(xr, yr),
                xytext=(cx, cy),
                arrowprops=dict(arrowstyle="->", linewidth=1.4))
    ax.text((cx + xr) * 0.5 + 0.03, (cy + yr) * 0.5 + 0.02,
            r"$R=1$", fontsize=15, ha="left", va="bottom",
            rotation=np.rad2deg(angle), rotation_mode="anchor")

    point_labels = [
        (r"$P_1$", (-0.05, -0.05), ("right", "top")),
        (r"$P_2$", (0.02, -0.07), ("center", "top")),
        (r"$P_3$", (0.02, 0.04), ("center", "bottom")),
    ]
    for point, (label, offset, alignment) in zip(triangle_points, point_labels):
        ax.plot(point[0], point[1], "o", color="k", markersize=5)
        ax.text(point[0] + offset[0], point[1] + offset[1],
                label, fontsize=14, ha=alignment[0], va=alignment[1])

   
    handles = [
        Patch(facecolor=colors[0], edgecolor=colors[0],
              alpha=0.16, label=r"Circle $C$"),
        Patch(facecolor=colors[2], edgecolor=colors[2],
              alpha=0.16, label=r"Triangle $T$"),
        Patch(facecolor="yellow", edgecolor="none",
              alpha=0.89, label=r"$T\cap C=T$"),
        *geometry_legend_handles(circle_center, radius, triangle_points),
        Line2D([], [], linestyle="none",
               label=rf"$|C|={circle_area:.2f}$"),
        Line2D([], [], linestyle="none",
               label=rf"$|T|={triangle_area:.2f}$"),
        Line2D([], [], linestyle="none",
               label=rf"$|T\cap C|={intersection_area:.2f}$"),
    ]
    ax.legend(handles=handles, loc="center left",
              bbox_to_anchor=(1.02, 0.5),
              handlelength=1.8,
              handletextpad=0.8,
              borderaxespad=0.0,
              fontsize=10)

    ax.set_xlim(-0.65, 1.8)
    ax.set_ylim(-0.55, 1.85)
    ax.set_aspect("equal")
    ax.set_xlabel(r"$x$", fontsize=16)
    ax.set_ylabel(r"$y$", fontsize=16)
    ax.set_xticks(np.arange(-0.5, 2.0, 0.5))
    ax.set_yticks(np.arange(-0.5, 2.0, 0.5))
    ax.grid(True, color="0.85", linewidth=0.8)
    ax.axhline(0.0, color="0.25", linewidth=1.2)
    ax.axvline(0.0, color="0.25", linewidth=1.2)

    plt.tight_layout(rect=[0.0, 0.0, 0.72, 1.0])
    plt.savefig(os.path.join(path, "circle_triangle_area_case1.png"))


def plot_case2(path):
    plt.rc("mathtext", fontset="cm")
    plt.rc("font", family="serif")

    cycle = plt.rcParams["axes.prop_cycle"]
    colors = [prop["color"] for prop in cycle]

    circle_center = np.array([0.5, 0.5])
    radius = 1.0
    triangle_points = np.array([
        [0.0, 0.0],
        [2.0, 0.5],
        [0.5, 2.0],
    ])

    cx, cy = circle_center
    circle_area = np.pi * radius ** 2
    triangle_area = triangle_area_2d(triangle_points)
    intersection_area = circle_triangle_intersection_area(circle_center, radius, triangle_points)
    xlim = (-0.65, 2.25)
    ylim = (-0.55, 2.25)

    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)

    add_base_geometry(ax, cx, cy, radius, triangle_points, colors)
    add_intersection_grid(ax, cx, cy, radius, triangle_points, xlim, ylim)

    ax.plot(cx, cy, "o", color="k", markersize=5)
    ax.text(cx - 0.04, cy - 0.04, r"$C$",
            fontsize=15, ha="right", va="top")

    angle = np.deg2rad(25)
    xr = cx + radius * np.cos(angle)
    yr = cy + radius * np.sin(angle)
    ax.annotate("",
                xy=(xr, yr),
                xytext=(cx, cy),
                arrowprops=dict(arrowstyle="->", linewidth=1.4))
    ax.text((cx + xr) * 0.5 + 0.03, (cy + yr) * 0.5 + 0.02,
            r"$R=1$", fontsize=15, ha="left", va="bottom",
            rotation=np.rad2deg(angle), rotation_mode="anchor")

    point_labels = [
        (r"$P_1$", (-0.05, -0.05), ("right", "top")),
        (r"$P_2$", (0.02, -0.07), ("center", "top")),
        (r"$P_3$", (0.02, 0.04), ("center", "bottom")),
    ]
    for point, (label, offset, alignment) in zip(triangle_points, point_labels):
        ax.plot(point[0], point[1], "o", color="k", markersize=5)
        ax.text(point[0] + offset[0], point[1] + offset[1],
                label, fontsize=14, ha=alignment[0], va=alignment[1])

    ax.text(1.13, 1.13, r"$P_2P_3\cap C=\varnothing$",
            fontsize=14, ha="center", va="bottom", rotation=-45)

    handles = [
        Patch(facecolor=colors[0], edgecolor=colors[0],
              alpha=0.16, label=r"Circle $C$"),
        Patch(facecolor=colors[2], edgecolor=colors[2],
              alpha=0.16, label=r"Triangle $T$"),
        Patch(facecolor="yellow", edgecolor="none",
              alpha=0.89, label=r"$T\cap C$"),
        *geometry_legend_handles(circle_center, radius, triangle_points),
        Line2D([], [], linestyle="none",
               label=rf"$|C|={circle_area:.2f}$"),
        Line2D([], [], linestyle="none",
               label=rf"$|T|={triangle_area:.2f}$"),
        Line2D([], [], linestyle="none",
               label=rf"$|T\cap C|={intersection_area:.2f}$"),
    ]
    ax.legend(handles=handles, loc="center left",
              bbox_to_anchor=(1.02, 0.5),
              handlelength=1.8,
              handletextpad=0.8,
              borderaxespad=0.0,
              fontsize=10)

    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.set_xlabel(r"$x$", fontsize=16)
    ax.set_ylabel(r"$y$", fontsize=16)
    ax.set_xticks(np.arange(-0.5, 2.5, 0.5))
    ax.set_yticks(np.arange(-0.5, 2.5, 0.5))
    ax.grid(True, color="0.85", linewidth=0.8)
    ax.axhline(0.0, color="0.25", linewidth=1.2)
    ax.axvline(0.0, color="0.25", linewidth=1.2)

    plt.tight_layout(rect=[0.0, 0.0, 0.72, 1.0])
    plt.savefig(os.path.join(path, "circle_triangle_area_case2.png"))


def plot_case3(path):
    plt.rc("mathtext", fontset="cm")
    plt.rc("font", family="serif")

    cycle = plt.rcParams["axes.prop_cycle"]
    colors = [prop["color"] for prop in cycle]

    circle_center = np.array([0.5, 0.5])
    radius = 1.0
    triangle_points = np.array([
        [0.0, 0.0],
        [1.8, -0.1],
        [-0.1, 1.8],
    ])

    cx, cy = circle_center
    circle_area = np.pi * radius ** 2
    triangle_area = triangle_area_2d(triangle_points)
    intersection_area = circle_triangle_intersection_area(circle_center, radius, triangle_points)
    xlim = (-0.65, 2.05)
    ylim = (-0.55, 2.05)

    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)

    add_base_geometry(ax, cx, cy, radius, triangle_points, colors)
    add_intersection_grid(ax, cx, cy, radius, triangle_points, xlim, ylim)

    point_k1, point_k2 = segment_circle_intersections(
        triangle_points[1] - circle_center,
        triangle_points[2] - circle_center,
        radius,
    )
    point_k1 = point_k1 + circle_center
    point_k2 = point_k2 + circle_center
    ax.plot([point_k1[0], point_k2[0]],
            [point_k1[1], point_k2[1]],
            color="k",
            linewidth=2.3)

    ax.plot(cx, cy, "o", color="k", markersize=5)
    ax.text(cx - 0.04, cy - 0.04, r"$C$",
            fontsize=15, ha="right", va="top")

    angle = np.deg2rad(160)
    xr = cx + radius * np.cos(angle)
    yr = cy + radius * np.sin(angle)
    ax.annotate("",
                xy=(xr, yr),
                xytext=(cx, cy),
                arrowprops=dict(arrowstyle="->", linewidth=1.4))
#     ax.text((cx + xr) * 0.5 + 0.03, (cy + yr) * 0.5 + 0.02,
#             r"$R=1$", fontsize=15, ha="left", va="bottom",
#             rotation=np.rad2deg(270-angle), rotation_mode="anchor")

    point_labels = [
        (triangle_points[0], r"$P_1$", (-0.05, -0.05), ("right", "top")),
        (triangle_points[1], r"$P_2$", (0.02, -0.07), ("center", "top")),
        (triangle_points[2], r"$P_3$", (0.02, 0.04), ("center", "bottom")),
        (point_k1, r"$K_1$", (0.03, -0.08), ("left", "top")),
        (point_k2, r"$K_2$", (0.04, 0.03), ("left", "bottom")),
    ]
    for point, label, offset, alignment in point_labels:
        ax.plot(point[0], point[1], "o", color="k", markersize=5)
        ax.text(point[0] + offset[0], point[1] + offset[1],
                label, fontsize=14, ha=alignment[0], va=alignment[1])

    ax.text(0.86, 0.86, r"$P_2P_3\cap C=\{K_1,K_2\}$",
            fontsize=14, ha="center", va="bottom", rotation=-45)

    handles = [
        Patch(facecolor=colors[0], edgecolor=colors[0],
              alpha=0.16, label=r"Circle $C$"),
        Patch(facecolor=colors[2], edgecolor=colors[2],
              alpha=0.16, label=r"Triangle $T$"),
        Patch(facecolor="yellow", edgecolor="none",
              alpha=0.89, label=r"$T\cap C$"),
        Line2D([0], [0], color="k", linewidth=2.3,
               label=r"$K_1K_2$"),
        *geometry_legend_handles(circle_center, radius, triangle_points),
        Line2D([], [], linestyle="none",
               label=rf"$|C|={circle_area:.2f}$"),
        Line2D([], [], linestyle="none",
               label=rf"$|T|={triangle_area:.2f}$"),
        Line2D([], [], linestyle="none",
               label=rf"$|T\cap C|={intersection_area:.2f}$"),
    ]
    ax.legend(handles=handles, loc="center left",
              bbox_to_anchor=(1.02, 0.5),
              handlelength=1.8,
              handletextpad=0.8,
              borderaxespad=0.0,
              fontsize=10)

    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.set_xlabel(r"$x$", fontsize=16)
    ax.set_ylabel(r"$y$", fontsize=16)
    ax.set_xticks(np.arange(-0.5, 2.5, 0.5))
    ax.set_yticks(np.arange(-0.5, 2.5, 0.5))
    ax.grid(True, color="0.85", linewidth=0.8)
    ax.axhline(0.0, color="0.25", linewidth=1.2)
    ax.axvline(0.0, color="0.25", linewidth=1.2)

    plt.tight_layout(rect=[0.0, 0.0, 0.72, 1.0])
    plt.savefig(os.path.join(path, "circle_triangle_area_case3.png"))


def plot_case4(path):
    plt.rc("mathtext", fontset="cm")
    plt.rc("font", family="serif")

    cycle = plt.rcParams["axes.prop_cycle"]
    colors = [prop["color"] for prop in cycle]

    circle_center = np.array([0.5, 0.5])
    radius = 1.0
    triangle_points = np.array([
        [0.0, 0.0],
        [1.8, 0.2],
        [0.7, 1.0],
    ])

    cx, cy = circle_center
    circle_area = np.pi * radius ** 2
    triangle_area = triangle_area_2d(triangle_points)
    intersection_area = circle_triangle_intersection_area(circle_center, radius, triangle_points)
    xlim = (-0.65, 2.05)
    ylim = (-0.55, 1.85)

    fig, ax = plt.subplots(figsize=(10, 5), dpi=300)

    add_base_geometry(ax, cx, cy, radius, triangle_points, colors)
    add_intersection_grid(ax, cx, cy, radius, triangle_points, xlim, ylim)

    point_k = segment_circle_intersections(
        triangle_points[1] - circle_center,
        triangle_points[2] - circle_center,
        radius,
    )[0] + circle_center
    ax.plot([point_k[0], triangle_points[2, 0]],
            [point_k[1], triangle_points[2, 1]],
            color="k",
            linewidth=2.3)

    ax.plot(cx, cy, "o", color="k", markersize=5)
    ax.text(cx - 0.04, cy - 0.04, r"$C$",
            fontsize=15, ha="right", va="top")

    angle = np.deg2rad(145)
    xr = cx + radius * np.cos(angle)
    yr = cy + radius * np.sin(angle)
    ax.annotate("",
                xy=(xr, yr),
                xytext=(cx, cy),
                arrowprops=dict(arrowstyle="->", linewidth=1.4))
    ax.text((cx + xr) * 0.5 - 0.02, (cy + yr) * 0.5 + 0.06,
            r"$R=1$", fontsize=15, ha="right", va="bottom",
            rotation=np.rad2deg(angle), rotation_mode="anchor")

    point_labels = [
        (triangle_points[0], r"$P_1$", (-0.05, -0.05), ("right", "top")),
        (triangle_points[1], r"$P_2$", (0.02, -0.07), ("center", "top")),
        (triangle_points[2], r"$P_3$", (0.02, 0.04), ("center", "bottom")),
        (point_k, r"$K$", (0.03, 0.03), ("left", "bottom")),
    ]
    for point, label, offset, alignment in point_labels:
        ax.plot(point[0], point[1], "o", color="k", markersize=5)
        ax.text(point[0] + offset[0], point[1] + offset[1],
                label, fontsize=14, ha=alignment[0], va=alignment[1])

    ax.text(1.24, 0.62, r"$P_2P_3\cap C=\{K\}$",
            fontsize=14, ha="center", va="bottom", rotation=-36)

    handles = [
        Patch(facecolor=colors[0], edgecolor=colors[0],
              alpha=0.16, label=r"Circle $C$"),
        Patch(facecolor=colors[2], edgecolor=colors[2],
              alpha=0.16, label=r"Triangle $T$"),
        Patch(facecolor="yellow", edgecolor="none",
              alpha=0.89, label=r"$T\cap C$"),
        Line2D([0], [0], color="k", linewidth=2.3,
               label=r"$KP_3$"),
        *geometry_legend_handles(circle_center, radius, triangle_points),
        Line2D([], [], linestyle="none",
               label=rf"$|C|={circle_area:.2f}$"),
        Line2D([], [], linestyle="none",
               label=rf"$|T|={triangle_area:.2f}$"),
        Line2D([], [], linestyle="none",
               label=rf"$|T\cap C|={intersection_area:.2f}$"),
    ]
    ax.legend(handles=handles, loc="center left",
              bbox_to_anchor=(1.02, 0.5),
              handlelength=1.8,
              handletextpad=0.8,
              borderaxespad=0.0,
              fontsize=10)

    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.set_xlabel(r"$x$", fontsize=16)
    ax.set_ylabel(r"$y$", fontsize=16)
    ax.set_xticks(np.arange(-0.5, 2.5, 0.5))
    ax.set_yticks(np.arange(-0.5, 2.0, 0.5))
    ax.grid(True, color="0.85", linewidth=0.8)
    ax.axhline(0.0, color="0.25", linewidth=1.2)
    ax.axvline(0.0, color="0.25", linewidth=1.2)

    plt.tight_layout(rect=[0.0, 0.0, 0.72, 1.0])
    plt.savefig(os.path.join(path, "circle_triangle_area_case4.png"))


if __name__ == "__main__":
    os.makedirs(DIR_FIG, exist_ok=True)
    plot(DIR_FIG)
    plot_decomposition(DIR_FIG)
    plot_component(DIR_FIG)
    plot_component_inside(DIR_FIG)
    plot_component_outside_no_cross(DIR_FIG)
    plot_component_outside_cross(DIR_FIG)
    plot_component_one_inside(DIR_FIG)
    plot_case1(DIR_FIG)
    plot_case2(DIR_FIG)
    plot_case3(DIR_FIG)
    plot_case4(DIR_FIG)
