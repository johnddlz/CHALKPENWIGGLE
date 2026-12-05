#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
theta_f2.py -- f2(theta) = 2*k_R/K(theta) 的图集 (theta_f2.m 的 Python 等价实现).

K(theta) = exp( Int_{theta0}^{theta} 2*I2/I1 d gamma )  为积分因子, 因此

    f2(theta0) = 2*k_R,      f2 = 2*k_R/K = 2*k_R*exp(-q),   q = ln K.

f2 只依赖 mu, m, l, I, kR, th0, 与 F0 / w0 / v0 无关 (09 图验证这一点).

本文件复用 theta_sweep.py 的数学函数与默认基准 (ts.DEFAULTS / ts.P), 所以
"改默认值" 只需改一处, 两个绘图程序自动同步. GUI 的 config 默认基准也是
patch 同一个 ts.DEFAULTS, 因此不会污染 given / 目录命名规则.

命令行 (与 theta_sweep.py 同款, 不含 muS):
    python theta_f2.py                       # 全默认 -> f2_default/
    python theta_f2.py --mu 0.55            # 给定 mu -> 目录 f2_mu_0.55/
    python theta_f2.py --at-pi2 -o OUT      # 中心视窗, 显式输出目录
    python theta_f2.py --omega2 6000        # 由实测刚度比反算 kR

输出 (默认 9 张 + params.json):
    01_f2_baseline.png, 02_f2_integrating_factor.png,
    03_f2_mu.png, 04_f2_m.png, 05_f2_l.png, 06_f2_I.png,
    07_f2_kR.png, 08_f2_theta0.png, 09_f2_invariant.png
本次显式输入的物理量不再生成对应 "随其值变化" 的扫描图.
"""

import os
import sys
import json
import argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import theta_sweep as ts

INPUT_KEYS = ["mu", "m", "l", "I", "kR", "F0", "th0", "v0", "w0"]
OUT_ORDER = ["mu", "m", "l", "I", "kR", "omega2", "F0", "th0", "v0", "w0"]
SCAN_DEF = [
    ("mu",   r"$\mu_m$",    "03_f2_mu.png"),
    ("m",    r"$m$",        "04_f2_m.png"),
    ("l",    r"$l$",        "05_f2_l.png"),
    ("I",    r"$I$",        "06_f2_I.png"),
    ("kR",   r"$k_R$",      "07_f2_kR.png"),
    ("th0",  r"$\theta_0$", "08_f2_theta0.png"),
]
BASE_FILES = ["01_f2_baseline.png", "02_f2_integrating_factor.png"]
INVARIANT_FILE = "09_f2_invariant.png"

HEAD = (r"$f_2(\theta)=\frac{2k_R}{K(\theta)},\quad "
        r"K(\theta)=\exp\left(\int_{\theta_0}^{\theta}"
        r"\frac{2I_2}{I_1}\mathrm{d}\gamma\right)$")


# ------------------------------------------------------------------ 参数
def P(**kw):
    """默认基准直接取 ts.DEFAULTS (与 theta_sweep.py 唯一同源)."""
    p = ts.P(**kw)
    return p


def outName(overrides):
    """按实际输入命名; 全默认 -> f2_default. showNeg 不参与命名."""
    parts = ["%s_%s" % (k, "%.6g" % overrides[k])
             for k in OUT_ORDER if k in overrides]
    if overrides.get("atPi2"):
        parts.append("pi2")
    return "f2_" + "_".join(parts) if parts else "f2_default"


def viewX(p):
    """f2 专用视窗 (比 theta_sweep.py 简单: 不含 theta_+' 右端扩展)."""
    if ts.centerView(p):
        c = np.pi / 2
        R = ts.viewRadius(p)
        xlo, xhi = c - R, c + R
        if xhi - xlo < 0.16:
            d = (0.16 - (xhi - xlo)) / 2
            xlo, xhi = xlo - d, xhi + d
        return [float(xlo), float(xhi)]
    xhi = ts.viewEnd(p) + 0.05
    xlo = p["th0"] - 0.05
    if xhi - xlo < 0.16:
        xlo = xhi - 0.16
    return [float(xlo), float(xhi)]


def solveF2(p):
    """返回 th, q=ln K, g=1/K, K, f2=2kR/K."""
    th, _u, _w, q, K = ts.solve(p)
    g = np.exp(-q)
    f2 = 2.0 * p["kR"] * g
    f2[~np.isfinite(f2)] = np.nan
    return th, q, g, K, f2


def clipF2(th, arr, xl, pad=0.02):
    return ts.clipView(th, arr, xl, pad=pad)


def deco(ax, ylab):
    ax.grid(alpha=0.3, ls=":", lw=0.7)
    ax.axhline(0, color="k", ls=":", lw=1.0)
    ax.set_xlabel(r"$\theta$  (rad)")
    ax.set_ylabel(ylab)
    ax.tick_params(labelsize=9)
    ax.set_xlim(*ax.get_xlim())


def vmarks(ax, p, xl, ylo, yhi):
    """竖线标注 theta_stop / theta0 / 视窗右端点."""
    dy = yhi - ylo
    box = dict(fc="w", ec="none", alpha=0.88, pad=0.4)
    tstop = ts.thstop(p)
    if xl[0] <= tstop <= xl[1]:
        ax.axvline(tstop, color=ts.GREY, ls="--", lw=1.1, zorder=2)
        ax.text(tstop + 0.006, yhi - 0.20 * dy, r"$\theta_{\mathrm{stop}}$",
                fontsize=9, color=ts.GREY, bbox=box, zorder=6)
    if xl[0] <= p["th0"] <= xl[1]:
        ax.axvline(p["th0"], color="k", ls="--", lw=1.2, zorder=2)
        ax.text(p["th0"] + 0.006, yhi - 0.07 * dy, r"$\theta_0$",
                fontsize=9, bbox=box, zorder=6)
    xe = ts.viewEnd(p)
    if xl[0] <= xe <= xl[1]:
        ax.axvline(xe, color=ts.GREY, ls=":", lw=1.1, zorder=2)
        ytag = yhi - (0.22 if (ts.extendedView(p) or ts.centerView(p)) else 0.07) * dy
        ax.text(xe + 0.006, ytag, r"$%s$" % ts.viewEndSym(p), fontsize=9,
                color=ts.GREY, bbox=box, zorder=6)


# ------------------------------------------------------------------ 各图
def fig_baseline(p, s, xl, outdir):
    th, q, g, K, f2 = s
    fv = clipF2(th, f2, xl)
    fin = fv[np.isfinite(fv)]
    lo, hi = float(fin.min()), float(fin.max())
    pad = 0.12 * (hi - lo) if hi > lo else 0.1 * max(1.0, abs(hi))
    ylo, yhi = lo - pad, hi + pad

    fig, ax = plt.subplots(figsize=(9.2, 5.4))
    ax.plot(th, fv, color=ts.PHI1, lw=2.3,
            label=r"$f_2(\theta)=2k_R/K(\theta)$", zorder=3)
    ax.axhline(2.0 * p["kR"], color=ts.GREY, ls="--", lw=1.2,
               label=r"$f_2(\theta_0)=2k_R$", zorder=2)
    deco(ax, r"$f_2$  ($\mathrm{s}^{-2}$)")
    ax.set_xlim(xl)
    ax.set_ylim(ylo, yhi)
    vmarks(ax, p, xl, ylo, yhi)
    ax.legend(fontsize=9, loc="best", framealpha=0.92)
    ax.set_title(HEAD + "   on " + ts.viewLabel(p), fontsize=11.2)
    fig.text(0.5, 0.015,
             r"$k_R/I=%.1f\ \mathrm{s}^{-2},\quad \theta_0=%.5f\ \mathrm{rad}$"
             % (p["kR"] / p["I"], p["th0"]), ha="center", fontsize=8.6,
             color="0.25")
    fig.tight_layout(rect=[0, 0.045, 1, 1])
    ts.savefig(fig, outdir, "01_f2_baseline.png")


def fig_integrating(p, s, xl, outdir):
    th, q, g, K, f2 = s
    fig, ax = plt.subplots(1, 2, figsize=(11.6, 4.8))

    a = ax[0]
    kv = clipF2(th, K, xl)
    a.plot(th, kv, color=ts.PHI2, lw=2.2, label=r"$K(\theta)$")
    a.axhline(1.0, color=ts.GREY, ls="--", lw=1.1,
              label=r"$K(\theta_0)=1$")
    deco(a, r"$K(\theta)$")
    a.set_xlim(xl)
    a.legend(fontsize=8.6, framealpha=0.92)
    a.set_title(r"(a) integrating factor $K=e^{q}$", fontsize=10.6)

    b = ax[1]
    qv = clipF2(th, q, xl)
    b.plot(th, qv, color=ts.PHI1P, lw=2.2, label=r"$q(\theta)=\ln K$")
    b.plot(th, clipF2(th, g, xl), color=ts.PHI2, lw=1.8, ls="--",
           label=r"$g(\theta)=1/K=e^{-q}$")
    deco(b, r"$q=\ln K$,  $g=1/K$")
    b.set_xlim(xl)
    b.legend(fontsize=8.6, framealpha=0.92)
    b.set_title(r"(b) $q' = 2I_2/I_1$,  $q(\theta_0)=0$", fontsize=10.6)

    fig.suptitle(HEAD + "   on " + ts.viewLabel(p), fontsize=11.4)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    ts.savefig(fig, outdir, "02_f2_integrating_factor.png")


def fig_scan(key, symb, vals, p, xl, outdir, fname):
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    cols = ["#3b6fb6", "#6a51a3", "#d62728", "#e8912a", "#2a9d6f"]
    arrays = []
    for j, v in enumerate(vals):
        # 基于当前有效参数整体复制, 只改被扫描的那一个键; 否则会丢掉本次
        # 其它显式输入 (例如 --mu 0.55), 使基线族与当前曲线不一致.
        pp = dict(p)
        pp[key] = float(v)
        th, q, g, K, f2 = solveF2(pp)
        fv = clipF2(th, f2, xl)
        arrays.append(fv[np.isfinite(fv)])
        lab = "%s = %.6g" % (symb, v)
        if abs(float(v) - float(p[key])) < 1e-12:
            lab += "  (current)"
        ax.plot(th, fv, color=cols[j % len(cols)], lw=2.0, label=lab)
    allv = np.concatenate([a for a in arrays if a.size]) if arrays else np.array([0.0, 1.0])
    lo, hi = float(allv.min()), float(allv.max())
    pad = 0.12 * (hi - lo) if hi > lo else 0.1 * max(1.0, abs(hi))
    ylo, yhi = lo - pad, hi + pad
    deco(ax, r"$f_2$  ($\mathrm{s}^{-2}$)")
    ax.set_xlim(xl)
    ax.set_ylim(ylo, yhi)
    vmarks(ax, p, xl, ylo, yhi)
    ax.legend(fontsize=8.4, loc="best", framealpha=0.92)
    ax.set_title(r"Varying %s : $f_2(\theta)$   on %s" % (symb, ts.viewLabel(p)),
                 fontsize=11.2)
    fig.tight_layout()
    ts.savefig(fig, outdir, fname)


def fig_invariant(p, s, xl, outdir):
    """验证 f2 与 F0 / w0 / v0 无关."""
    th0, q0, g0, K0, f20 = s
    base = clipF2(th0, f20, xl)
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    ax.plot(th0, base, color="k", lw=2.6, label="baseline", zorder=5)
    dev = 0.0
    variants = []
    for key in ("F0", "w0", "v0"):
        for f in (0.5, 1.5, 2.5):
            pp = dict(p)
            pp[key] = float(p[key]) * f
            th, q, g, K, f2 = solveF2(pp)
            variants.append((key, f, f2))
            d = np.nanmax(np.abs(f2 - f20))
            if np.isfinite(d):
                dev = max(dev, float(d))
    for j, (key, f, f2) in enumerate(variants):
        ax.plot(th0, clipF2(th0, f2, xl), lw=1.2, ls="--", alpha=0.75,
                color=plt.cm.tab10(j % 10),
                label=r"$\mathrm{%s}\times%.1f$" % (key, f))
    fv = base[np.isfinite(base)]
    lo, hi = float(fv.min()), float(fv.max())
    pad = 0.14 * (hi - lo) if hi > lo else 0.1 * max(1.0, abs(hi))
    ylo, yhi = lo - pad, hi + pad
    deco(ax, r"$f_2$  ($\mathrm{s}^{-2}$)")
    ax.set_xlim(xl)
    ax.set_ylim(ylo, yhi)
    vmarks(ax, p, xl, ylo, yhi)
    ax.legend(fontsize=7.6, loc="best", ncol=2, framealpha=0.9)
    ax.set_title(r"$f_2$ independent of $F_0,\ w_0,\ v_0$  (max dev = %.2e)"
                 % dev, fontsize=11.0)
    fig.tight_layout()
    ts.savefig(fig, outdir, INVARIANT_FILE)
    return dev


# ------------------------------------------------------------------ 主流程
def main():
    ap = argparse.ArgumentParser(
        description="生成 f2(theta)=2kR/K(theta) 图集 (theta_f2.m 的 Python 版)")
    ap.add_argument("w0", nargs="?", type=float, default=None)
    ap.add_argument("--w0", dest="w0_opt", type=float, default=None)
    for k in INPUT_KEYS:
        if k == "w0":
            continue
        ap.add_argument("--" + k, type=float, default=None)
    ap.add_argument("--omega2", type=float, default=None)
    ap.add_argument("--at-pi2", action="store_true")
    ap.add_argument("--show-neg", action="store_true")
    ap.add_argument("-o", "--outdir", default=None)
    args = ap.parse_args()

    overrides = {}
    for k in INPUT_KEYS:
        v = getattr(args, k, None)
        if k == "w0":
            v = args.w0_opt if args.w0_opt is not None else args.w0
        if v is not None:
            overrides[k] = float(v)
    if args.omega2 is not None:
        overrides["omega2"] = float(args.omega2)
    if args.at_pi2:
        overrides["atPi2"] = True
    if args.show_neg:
        overrides["showNeg"] = True

    given = {k for k in INPUT_KEYS if k in overrides}
    if "omega2" in overrides:
        given.add("kR")
    if overrides.get("atPi2"):
        given.add("th0")

    p = P(**overrides)
    if overrides.get("atPi2"):
        p["th0"] = np.pi / 2
        p["centerView"] = True

    outdir = args.outdir or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), outName(overrides))
    os.makedirs(outdir, exist_ok=True)

    xl = viewX(p)
    s = solveF2(p)
    th, q, g, K, f2 = s
    fv = clipF2(th, f2, xl)
    fin = fv[np.isfinite(fv)]
    f2lo, f2hi = float(fin.min()), float(fin.max())
    xe = ts.viewEnd(p)
    f2e = float(np.interp(xe, th, f2))
    Ke = float(np.interp(xe, th, K))
    qe = float(np.interp(xe, th, q))
    err = float(np.nanmax(np.abs(2.0 * p["kR"] / K - f2)))

    print("kR/I = %.1f s^-2 (kR = %.6g, I = %.6g) ; I/(m*l^2) = %.4f"
          % (p["kR"] / p["I"], p["kR"], p["I"],
             p["I"] / (p["m"] * p["l"] ** 2)))
    print("theta_stop = %.5f rad,  theta0 = %.5f rad,  view = [%.4f, %.4f]"
          % (ts.thstop(p), p["th0"], xl[0], xl[1]))
    if ts.centerView(p):
        print("提示: atPi2 -> theta0 = pi/2, 视窗 [pi/2-R,pi/2+R], R = %.6f"
              % ts.viewRadius(p))
    if ts.extendedView(p):
        print("提示: theta0 > pi/2 -> 视窗切换为 [theta0, pi]")
    print("f2(theta0) = 2*kR = %.6f ;  f2(%s) = %.6f ;  view range = [%.6f, %.6f]"
          % (2.0 * p["kR"], ts.viewEndTxt(p), f2e, f2lo, f2hi))
    print("K(%s) = %.6f ,  q(%s) = %.6f ;  max|2kR/K - f2| = %.2e"
          % (ts.viewEndTxt(p), Ke, ts.viewEndTxt(p), qe, err))

    fig_baseline(p, s, xl, outdir)
    fig_integrating(p, s, xl, outdir)

    outputs = list(BASE_FILES)
    skipped = []
    scans = {}
    for key, symb, fname in SCAN_DEF:
        if key in given:
            skipped.append(fname)
            continue
        vals = ts.scanVals(key, p)
        scans[key] = [float(v) for v in vals]
        fig_scan(key, symb, vals, p, xl, outdir, fname)
        outputs.append(fname)
    dev = fig_invariant(p, s, xl, outdir)
    outputs.append(INVARIANT_FILE)

    inputs = [k for k in OUT_ORDER if k in overrides]
    info = dict(
        inputs=inputs,
        given_params=sorted(given),
        scan_rule="given params -> no varying-value figure; all others get multi-curve scans",
        skipped_scan_figures=skipped,
        effective_params={k: float(p[k]) for k in
                          ("mu", "m", "l", "I", "kR", "F0", "th0", "w0", "v0")},
        kR_over_I=float(p["kR"] / p["I"]),
        omega2_default=5500,
        I_over_m_l2=float(p["I"] / (p["m"] * p["l"] ** 2)),
        theta0_default_rule="theta_stop + 0.15*(pi/2 - theta_stop)",
        f2_definition="2*kR/K(theta), K=exp(int_{theta0}^{theta} 2*I2/I1)",
        f2_ode="q'=2*I2/I1 (q(th0)=0); g'=-(2*I2/I1)*g (g(th0)=1); f2=2*kR*g",
        f2_at_theta0=float(2.0 * p["kR"]),
        f2_at_view_end=f2e,
        f2_range_in_view=[f2lo, f2hi],
        K_at_view_end=Ke,
        q_at_view_end=qe,
        max_identity_error=err,
        f2_independent_of=["F0", "w0", "v0"],
        f2_max_deviation_invariant=float(dev),
        theta_stop=float(ts.thstop(p)),
        theta0=float(p["th0"]),
        at_pi2=bool(ts.centerView(p)),
        view_mode=ts.viewMode(p),
        view_window=[float(xl[0]), float(xl[1])],
        view_end=float(xe),
        view_end_label=ts.viewEndTxt(p),
        f2_scans=scans,
        f2_figures=outputs,
        outputs=outputs,
    )
    with open(os.path.join(outdir, "params.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2, ensure_ascii=False)

    print("f2 independent of F0/w0/v0 : max deviation = %.2e" % dev)
    print("given -> skipped varying-value figures: %s"
          % (", ".join(skipped) if skipped else "(none)"))
    print("%d figures + params.json  ->  %s" % (len(outputs), outdir))


if __name__ == "__main__":
    main()
