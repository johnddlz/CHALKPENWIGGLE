"""Shared static, interactive, and draft plots for the chalk model."""
import json
from pathlib import Path

import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize
from matplotlib.figure import Figure

import slope_field as field
import theta_sweep as ts

KINDS = ("energy", "phase")
LABELS = (r"$\Phi_1$", r"$\Phi_2$", r"$\Phi_1'$")
COLORS = (ts.PHI1, ts.PHI2, ts.PHI1P)
START_LABELS = {"auto": LABELS[0], "phi2": LABELS[1], "phi1prime": LABELS[2]}


def direction_for(p, kind):
    def direction(x, y, mu):
        with np.errstate(divide="ignore", invalid="ignore"):
            if kind == "energy":
                return 1., ts.slopeField(x, y, mu, p)
            # Multiply d(w)/d(theta) by 2w to keep the vertical direction at w=0.
            return 2. * y, ts.slopeField(x, y * y, mu, p)
    return direction


def matching_mu(p, x, u, slope):
    """Invert the affine-over-affine friction term without crossing a pole."""
    lo, hi = -p["muS"], p["muS"]
    def terms(mu):
        q = dict(p, mu=mu)
        den = ts.I1(x, q)
        num = -2 * (ts.I2(x, q) * u + p["kR"] * (x - ts.tha(x, q)))
        return num - slope * den, den
    a, da = terms(lo)
    b, db = terms(hi)
    with np.errstate(divide="ignore", invalid="ignore"):
        frac = a / (a - b)
    scale = np.maximum(1., np.abs(slope))
    frac = np.where((np.abs(a) < 1e-12 * scale) & (np.abs(da) > 1e-15), 0., frac)
    valid = (frac >= -1e-10) & (frac <= 1 + 1e-10)
    frac = np.where(valid, np.clip(frac, 0, 1), np.nan)
    return np.where(np.abs(da + frac * (db - da)) > 1e-15, lo + frac * (hi - lo), np.nan)


def add_field(ax, p, mp, kind, show_curve=True, show_fans=True):
    start, end = ts.tripletSegs(p, mp)[1]
    colors = p.get("fieldColors", "yellow-blue")
    bounds = (-p["muS"], p["muS"])
    direction = direction_for(p, kind)
    trajectories = []
    trajectories_artist = []
    if show_curve and start is not None and end is not None and end > start:
        x = np.linspace(max(start, ax.get_xlim()[0]), min(end, ax.get_xlim()[1]), 900)
        if x[-1] > x[0]:
            values = ts.refU(x, p)
            values[np.abs(np.sin(x)) < 1e-3] = np.nan
            branches = (values,) if kind == "energy" else (np.sqrt(values), -np.sqrt(values))
            trajectories = [(x, y) for y in branches]
            for y in branches:
                sign = 1 if kind == "energy" or np.nanmedian(y) >= 0 else -1
                def tangent(xs):
                    d = ts.dRefU(xs, p)
                    return d if kind == "energy" else d / (2 * sign * ts.refW(xs, p))
                def match(xs, ys, slopes):
                    return (matching_mu(p, xs, ys, slopes) if kind == "energy"
                            else matching_mu(p, xs, ys ** 2, 2 * ys * slopes))
                artist = field.color_curve(ax, x, y, tangent, direction, bounds, colors, match)
                trajectories_artist.append(artist)
    if not show_fans:
        return tuple(trajectories_artist)
    tf = mp["theta_f"]
    if trajectories and mp["theta_f_found"] and tf is not None and ax.get_xlim()[0] <= tf <= ax.get_xlim()[1]:
        import matplotlib.patheffects as effects
        value = ts.sRefU(tf, p)
        locations = (value,) if kind == "energy" else (np.sqrt(value), -np.sqrt(value))
        for y in locations:
            if not ax.get_ylim()[0] <= y <= ax.get_ylim()[1]:
                continue
            center = ax.transData.transform((tf, y))
            dx, dy = direction(tf, y, p["muS"])
            slope = ax.transData.transform((tf + dx, y + dy)) - center
            slope *= 5 / np.linalg.norm(slope)
            ends = ax.transData.inverted().transform([center - slope, center + slope])
            line, = ax.plot(*ends.T, lw=2.4, color=field.palette(colors)(1.0), zorder=11,
                            path_effects=[effects.withStroke(linewidth=4.4, foreground="white")])
            trajectories_artist.append(line)
    return (*field.draw_fans(ax, direction, bounds, curve=trajectories,
                             colors=colors, min_x=p["th0"]), *trajectories_artist)


def zoom_specs(p, mp):
    titles = ("phi1", "phi2", "phi1_prime")
    for i, (a, b) in enumerate(ts.tripletSegs(p, mp)):
        if a is None or b is None or b <= a + 1e-9:
            continue
        pad = max(.002, .10 * (b - a))
        yield titles[i], (a - pad, b + pad), (i,), None, (a, b)
    for name, key, indices in (("theta_c", "theta_c", (0, 1)),
                               ("theta_f", "theta_f", (1, 2))):
        x = mp[key]
        if x is None or (key == "theta_f" and
                         (mp["start_mode"] == "phi1prime" or not mp["theta_f_found"])):
            continue
        width = .010 if key == "theta_c" else .018
        yield name, (x - width, x + width), indices, x, None


def axes_limits(p, mp, kind, xlim, indices, fit=None):
    th = mp["th"]
    curves = ts.tripletCurves(p, mp, kind="u" if kind == "energy" else "w")
    lo, hi = xlim if fit is None else fit
    vals = [curves[i][(th >= lo) & (th <= hi) & np.isfinite(curves[i])] for i in indices]
    vals = [v for v in vals if len(v)]
    if not vals:
        return (0, 1) if kind == "energy" else (-1, 1)
    if fit is not None or len(indices) < 3:
        ymin, ymax = min(float(v.min()) for v in vals), max(float(v.max()) for v in vals)
        pad = max(.14 * (ymax - ymin), .004 * abs(ymax), 1e-4)
        return ymin - pad, ymax + pad
    scale_curves = [curves[0]] if mp["start_mode"] == "auto" else [curves[2]]
    if not any(np.isfinite(a[(th >= lo) & (th <= hi)]).any() for a in scale_curves):
        scale_curves = [curves[1]]
    if mp["start_mode"] == "phi2" and np.isfinite(curves[2]).any():
        scale_curves.append(np.array([mp["initial_w0"] ** (2 if kind == "energy" else 1)] * len(th)))
    maximum = ts._finite_max([a[(th >= lo) & (th <= hi)] for a in scale_curves])
    return (-.14 * maximum, 1.17 * maximum) if kind == "energy" else (-1.17 * maximum, 1.17 * maximum)


def color_prime_lines(ax, artists, p, kind):
    """Map the ODE tangent on each solid or dashed piece to its friction color."""
    from matplotlib.colors import to_rgba
    from matplotlib.lines import Line2D

    cmap = field.palette(p.get("fieldColors", "yellow-blue"))
    norm = Normalize(-p["muS"], p["muS"])
    for artist in artists:
        x, y = artist.get_data()
        if len(x) < 2:
            continue
        mid = .5 * (x[1:] + x[:-1])
        energy = y if kind == "energy" else y ** 2
        u = .5 * (energy[1:] + energy[:-1])
        slope = ts.slopeField(mid, u, p["mu"], p)
        mu = matching_mu(p, mid, u, slope)
        # Remove inverse-solver roundoff at palette bin boundaries.
        mu = np.where(np.isclose(mu, p["mu"], rtol=0., atol=1e-12), p["mu"], mu)
        rgba = cmap(norm(mu))
        rgba[~np.isfinite(mu)] = to_rgba(COLORS[2])
        # Preserve continuous dash patterns across identically colored segments.
        cuts = np.r_[0, np.flatnonzero(np.any(rgba[:-1] != rgba[1:], axis=1)) + 1, len(mu)]
        for i, (lo, hi) in enumerate(zip(cuts, cuts[1:])):
            line = artist
            if i:
                line = Line2D([], [])
                line.update_from(artist)
                line.set_label("_nolegend_")
                ax.add_line(line)
            line.set_data(x[lo:hi + 1], y[lo:hi + 1])
            line.set_color(rgba[lo])


def draw_axes(ax, p, mp, kind, xlim, ylim, indices, signs, focus, color_prime=False):
    th = mp["th"]
    curves = ts.tripletCurves(p, mp, kind="u" if kind == "energy" else "w")
    segs = ts.tripletSegs(p, mp)
    ts.style(ax, r"$\dot\theta^2$  (rad²/s²)" if kind == "energy" else r"$\dot\theta$  (rad/s)",
             neg_shade=kind == "energy")
    ax.set(xlim=xlim, ylim=ylim)
    for sign in signs:
        for i in indices:
            artists = ts.piecewise(ax, th, sign * curves[i], *segs[i], COLORS[i],
                                   label=LABELS[i] if sign == signs[0] else None)
            if i == 2 and color_prime:
                color_prime_lines(ax, artists, p, kind)
        if focus is None and set(indices) >= {0, 1}:
            cr = [(x, y if kind == "energy" else sign * np.sqrt(y))
                  for x, y in mp["crossings"] if xlim[0] <= x <= xlim[1] and y >= 0]
            ts.markCross(ax, cr)
        for key, label, i in (("theta_c", r"$\theta_c$", 0), ("theta_f", r"$\theta_f$", 1)):
            x = mp[key]
            if (x is None or i not in indices or not xlim[0] <= x <= xlim[1]
                    or (i == 1 and not mp["theta_f_found"])):
                continue
            value = ts.sRefU(x, p)
            y = value if kind == "energy" else sign * np.sqrt(value)
            ax.plot(x, y, "o", mfc="white", mec=COLORS[i], zorder=9)
            if sign == signs[0] or len(signs) == 1:
                ax.annotate(label, (x, y), xytext=(6, -17), textcoords="offset points",
                            color=COLORS[i], annotation_clip=True, zorder=9)
    if xlim[0] <= p["th0"] <= xlim[1]:
        ax.axvline(p["th0"], color="0.35", ls="--", lw=.9, zorder=2)
        ax.annotate(r"$\theta_0$", (p["th0"], .97), xycoords=("data", "axes fraction"),
                    xytext=(4, 0), textcoords="offset points", va="top")
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(handles, labels, loc="lower left", fontsize=8)


def make_figure(p, mp, kind, zoom=None, show_field=True):
    name, xlim, indices, focus, fit = zoom or ("", ts.viewX(p), (0, 1, 2), None, None)
    ylim = axes_limits(p, mp, kind, xlim, indices, fit)
    separate = bool(zoom and kind == "phase")
    fig = Figure(figsize=(9, 6.8 if separate else 5.4), dpi=ts.SAVE_DPI)
    axes = np.ravel(fig.subplots(2 if separate else 1, 1))
    color_prime = zoom is None and p.get("colorPrime", False)
    for i, ax in enumerate(axes):
        signs = (1,) if kind == "energy" else ((1, -1)[i],) if separate else (1, -1)
        bounds = (-ylim[1], -ylim[0]) if separate and i else ylim
        draw_axes(ax, p, mp, kind, xlim, bounds, indices, signs, focus, color_prime)
    title = ("Energy diagram" if kind == "energy" else "Phase portrait")
    if name:
        title += "  |  " + name.replace("_", " ")
    fig.suptitle(title + "  |  start on " + START_LABELS[mp["start_mode"]])
    fig.subplots_adjust(left=.11, right=.89 if show_field else .96, bottom=.12, top=.89, hspace=.36)
    if show_field and (mp["start_mode"] != "phi1prime" or color_prime):
        sm = ScalarMappable(Normalize(-p["muS"], p["muS"]),
                            field.palette(p.get("fieldColors", "yellow-blue")))
        fig.colorbar(sm, ax=axes.tolist(), label=r"$\mu$", fraction=.04, pad=.04)
    return fig, axes


def export(p, mp, outdir, preview=False):
    from matplotlib.backends.backend_agg import FigureCanvasAgg

    outputs = []
    items = [None] if preview else [None, *zoom_specs(p, mp)]
    for item in items:
        for kind in KINDS:
            fig, axes = make_figure(p, mp, kind, item, not preview)
            canvas = FigureCanvasAgg(fig)
            canvas.draw()
            if not preview:
                for ax in axes:
                    add_field(ax, p, mp, kind, show_curve=item is None or 1 in item[2])
            stem = "01_baseline" if item is None else "zoom_" + item[0]
            name = stem + "_" + kind + ".png"
            canvas.print_png(str(Path(outdir) / name))
            outputs.append(name)
    return outputs


VIEW_HELP = """平移：点工具栏的十字箭头（Pan），在图内按住鼠标左键拖动。
连续缩放：在 Pan 模式按住右键拖动，水平和垂直移动分别调整两轴。
框选：点放大镜（Zoom），按住左键拖出矩形并松开即可放大。用右键框选可缩小。
滚轮：将指针移到图内，向上滚动放大，向下滚动缩小。
视图历史：左箭头后退，右箭头前进。小房子（Home）恢复初始视图。
斜率场：取消勾选会隐藏两张图的扇形和场方向短线，保留曲线上色。
再次点击已选的 Pan 或 Zoom 可退出该模式。"""


def open_viewer(parent, directory):
    """Open both plots for a completed run; redraw only slope artists on pan/zoom."""
    import tkinter as tk
    from tkinter import ttk
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

    info = json.loads((Path(directory) / "params.json").read_text(encoding="utf-8"))
    p = ts.P(**info["plot_parameters"])
    mp = ts.motionParts(p)
    window = tk.Toplevel(parent)
    window.title("theta_sweep · 交互基准图")
    controls = ttk.Frame(window)
    controls.pack(side="top", fill="x")
    show_fans = tk.BooleanVar(master=window, value=True)
    refreshers = []
    def toggle():
        for refresh in refreshers:
            refresh()
    ttk.Checkbutton(controls, text="显示斜率场", variable=show_fans,
                    command=toggle).pack(side="left", padx=8)
    from tkinter import messagebox
    ttk.Button(controls, text="操作说明", command=lambda: messagebox.showinfo(
        "交互图操作", VIEW_HELP, parent=window)).pack(side="left")
    tabs = ttk.Notebook(window)
    tabs.pack(fill="both", expand=True)
    window.geometry("1040x730")
    for kind, label in zip(KINDS, ("能量图", "相图")):
        frame = ttk.Frame(tabs)
        tabs.add(frame, text=label)
        fig, axes = make_figure(p, mp, kind)
        fig.set_dpi(100)
        canvas = FigureCanvasTkAgg(fig, master=frame)
        toolbar = NavigationToolbar2Tk(canvas, frame, pack_toolbar=False)
        toolbar.pack(side="bottom", fill="x")
        canvas.get_tk_widget().pack(side="top", fill="both", expand=True)
        refreshers.append(connect_view(frame, canvas, axes[0], p, mp, kind, show_fans, toolbar))
    return window


def connect_view(frame, canvas, ax, p, mp, kind, show_fans, toolbar):
    artists, pending = [], None

    def redraw():
        nonlocal pending
        pending = None
        for artist in artists:
            artist.remove()
        artists[:] = add_field(ax, p, mp, kind, show_fans=show_fans.get())
        canvas.draw_idle()

    def schedule(*_):
        nonlocal pending
        if pending is not None:
            frame.after_cancel(pending)
        pending = frame.after(65, redraw)

    def close(event):
        if event.widget is frame and pending is not None:
            frame.after_cancel(pending)

    def scroll(event):
        if event.inaxes is ax and event.xdata is not None and event.ydata is not None:
            scale = .82 if event.button == "up" else 1 / .82
            ax.set_xlim([event.xdata + (v - event.xdata) * scale for v in ax.get_xlim()])
            ax.set_ylim([event.ydata + (v - event.ydata) * scale for v in ax.get_ylim()])
            toolbar.push_current()
            canvas.draw_idle()

    toolbar.push_current()
    ax.callbacks.connect("xlim_changed", schedule)
    ax.callbacks.connect("ylim_changed", schedule)
    canvas.mpl_connect("resize_event", schedule)
    canvas.mpl_connect("scroll_event", scroll)
    frame.bind("<Destroy>", close, add="+")
    schedule()
    return schedule
