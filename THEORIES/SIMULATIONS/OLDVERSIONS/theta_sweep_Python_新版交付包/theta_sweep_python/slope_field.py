"""Reusable screen-space slope fans for Matplotlib axes.

direction(x, y, parameter) returns (dx, dy) in data units and accepts
broadcastable arrays. Angles and fan sizes are computed in display pixels.
"""
import numpy as np
from matplotlib import colormaps
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.transforms import IdentityTransform
from scipy.optimize import brentq, minimize_scalar


PALETTES = {
    "yellow-blue": ["#e5ad00", "#68a659", "#2458cd"],
    "blue-red": ["#215ce0", "#9938b8", "#e62b24"],
    "dark-light": ["#242424", "#bcbcbc"],
}


def palette(colors="yellow-blue"):
    if isinstance(colors, str):
        if colors not in PALETTES:
            return colormaps[colors]
        colors = PALETTES[colors]
    if callable(colors):
        return colors
    return LinearSegmentedColormap.from_list("field_parameter", colors)


def matching_parameter(residual, bounds, samples=97):
    """Find the smallest numerically resolved root on a finite interval."""
    grid = np.linspace(*bounds, samples)
    vals = np.array([residual(t) for t in grid])
    roots = []
    for i, (t, v) in enumerate(zip(grid, vals)):
        if not np.isfinite(v):
            continue
        if abs(v) <= 1e-10:
            roots.append(t)
        if i and np.isfinite(vals[i - 1]) and v * vals[i - 1] < 0:
            try:
                root = brentq(residual, grid[i - 1], t)
            except ValueError:
                continue
            if abs(residual(root)) <= 1e-7:
                roots.append(root)
        if 0 < i < len(grid) - 1 and abs(v) < min(abs(vals[i - 1]), abs(vals[i + 1])):
            res = minimize_scalar(lambda z: abs(residual(z)),
                                  bounds=(grid[i - 1], grid[i + 1]), method="bounded",
                                  options={"xatol": 1e-12})
            if res.fun <= 1e-8:
                roots.append(res.x)
    return min(roots, default=np.nan)


def color_curve(ax, x, y, tangent, direction, bounds, colors="yellow-blue",
                match=None, fallback="#8e1b6b"):
    """Color each segment by the smallest parameter tangent at its midpoint."""
    points = np.column_stack((x, y))
    ends = np.stack((points[:-1], points[1:]), axis=1)
    keep = np.isfinite(ends).all(axis=(1, 2))
    ends = ends[keep]
    mid = ends.mean(axis=1)
    slopes = tangent(mid[:, 0])
    if match is None:
        def match(xs, ys, ds):
            result = []
            for a, b, d in zip(xs, ys, ds):
                def residual(p):
                    dx, dy = direction(a, b, p)
                    scale = np.hypot(dx, dy) * np.hypot(1.0, d)
                    return (dy - d * dx) / scale if scale > 0 else np.nan
                result.append(matching_parameter(residual, bounds))
            return np.asarray(result)
    params = np.asarray(match(mid[:, 0], mid[:, 1], slopes))
    from matplotlib.colors import to_rgba
    norm = Normalize(*bounds)
    rgba = np.tile(to_rgba(fallback), (len(mid), 1))
    valid = np.isfinite(params)
    rgba[valid] = palette(colors)(norm(params[valid]))
    artist = LineCollection(ends, colors=rgba, linewidths=2.7, zorder=6)
    ax.add_collection(artist, autolim=False)
    return artist


def draw_fans(ax, direction, bounds, *, curve=None, colors="yellow-blue",
              min_x=None, spacing=65, diameter=29):
    """Draw a grid and optional highlighted curve using the current view."""
    box = ax.bbox
    cmap = palette(colors)
    polygons, rgba = [], []
    origin, unit = ax.transData.transform([(0, 0), (1, 1)])
    scale = unit - origin

    def add(centers, radius, count, highlighted):
        if not len(centers):
            return
        data = ax.transData.inverted().transform(centers)
        pars = np.linspace(*bounds, count + 1)
        dx, dy = direction(data[:, :1], data[:, 1:], pars[None, :])
        dx, dy, _ = np.broadcast_arrays(dx, dy, np.empty((len(data), len(pars))))
        valid = np.isfinite(dx) & np.isfinite(dy) & ((dx != 0) | (dy != 0))
        angles = np.arctan2(dy * scale[1], dx * scale[0])
        shades = cmap((np.arange(count) + .5) / count) if highlighted else [
            (v, v, v, .67) for v in np.linspace(.34, .83, count)]
        for center, angle, ok in zip(centers, angles, valid):
            for j in range(count):
                if not (ok[j] and ok[j + 1]):
                    continue
                delta = (angle[j + 1] - angle[j] + np.pi / 2) % np.pi - np.pi / 2
                if abs(delta) < .012:
                    delta = .012
                pad = .001 * np.sign(delta)
                arc = np.linspace(angle[j] - pad, angle[j] + delta + pad, 6)
                offsets = radius * np.column_stack((np.cos(arc), np.sin(arc)))
                for sign in (1, -1):
                    polygons.append(np.vstack((center, center + sign * offsets)))
                    rgba.append(shades[j])

    xs = np.arange(box.x0 + spacing / 2, box.x1, spacing)
    ys = np.arange(box.y0 + spacing / 2, box.y1, spacing)
    grid = np.column_stack([a.ravel() for a in np.meshgrid(xs, ys)])
    if min_x is not None:
        grid = grid[ax.transData.inverted().transform(grid)[:, 0] > min_x]
    add(grid, diameter / 2, 18, False)
    background = PolyCollection(polygons, facecolors=rgba, edgecolors="none",
                                antialiaseds=False, transform=IdentityTransform(), zorder=1)
    ax.add_collection(background, autolim=False)
    polygons, rgba = [], []
    for x, y in (() if curve is None else curve):
        xy = ax.transData.transform(np.column_stack((x, y)))
        keep = (np.isfinite(xy).all(axis=1) &
                (xy[:, 0] >= box.x0) & (xy[:, 0] <= box.x1) &
                (xy[:, 1] >= box.y0) & (xy[:, 1] <= box.y1))
        runs = np.split(np.flatnonzero(keep), np.flatnonzero(np.diff(np.flatnonzero(keep)) != 1) + 1)
        for run in runs:
            if len(run) < 2:
                continue
            segment = xy[run]
            dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(segment, axis=0), axis=1))]
            size = min(diameter * 1.2, max(6, dist[-1] * .30))
            at = np.arange(size / 2, dist[-1], size * 1.25)
            if not len(at):
                at = [dist[-1] / 2]
            centers = np.column_stack([np.interp(at, dist, c) for c in segment.T])
            add(centers, size / 2, 12, True)
    highlighted = PolyCollection(polygons, facecolors=rgba, edgecolors="none",
                                 antialiaseds=False, transform=IdentityTransform(), zorder=5)
    ax.add_collection(highlighted, autolim=False)
    return background, highlighted
