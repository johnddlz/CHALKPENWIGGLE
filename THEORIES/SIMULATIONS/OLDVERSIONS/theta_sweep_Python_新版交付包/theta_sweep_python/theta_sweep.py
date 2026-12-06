#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Solve the chalk rotation ODE and export the motion diagrams.

CLI: python theta_sweep.py --help
GUI: python theta_sweep_gui.py
Mathematical definitions and operating instructions are in theta_sweep.md.
"""
import os
import json
import argparse
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ============================================================ 参数与方程
# 实测约束: kR/I ~ 5500 s^-2 ; I 默认取 m*l^2/3, 但仍是独立输入参数.
# 想整体更换初始值时, 只改下面这一组常量即可 (其余默认值都由此派生/配套).
M0, L0 = 0.01, 0.05                 # 粉笔质量 (kg) / 长度 (m)
I0 = M0 * L0 ** 2 / 3.0             # 默认 I = m*l^2/3 = 8.333333e-06 kg*m^2
OMEGA2_0 = 5500.0                   # 实测 kR/I (s^-2)
KR0 = OMEGA2_0 * I0                 # 默认 kR = 0.0458333 N*m
F00, W00, V00 = 0.25, 20.0, 0.95   # F0 (N), w0 (rad/s), v0 (m/s)
MUS0 = 0.6               # 静摩擦系数 mu_s 默认值 (动摩擦 mu_m = 输入 mu, 默认 0.4)
DEFAULTS = dict(mu=0.4, muS=MUS0, m=M0, l=L0, I=I0, kR=KR0,
                F0=F00, w0=W00, v0=V00,
                th0=None, showNeg=False, centerView=False,
                thStart=-1.6, thEnd=5.0, N=14000)  # th0=None -> 由 mu 派生
TH0_FRAC = 0.15          # th0 = theta_stop + TH0_FRAC*(pi/2 - theta_stop); 配合 F0/v0 保证 2 交点
VIEW_PAD_L = 0.05        # 视窗 [th0-pad, pi/2+pad]
VIEW_PAD_R = 0.05
VIEW_EXTRA_PAD = 0.06    # theta_+' 右侧额外余量: 不刚好在零点处截断
W0_SCAN_N = 801
W0_FALLBACK = W00
INPUT_KEYS = ["mu", "muS", "m", "l", "I", "kR", "F0", "th0", "v0", "w0"]


def P(**kw):
    p = dict(DEFAULTS)
    p.update(kw)
    # omega2 = kR/I 是便利入口: 给出时令 kR = omega2*I (显式 kR 优先)
    if "omega2" in kw and "kR" not in kw:
        p["kR"] = float(kw["omega2"]) * p["I"]
    if p["th0"] is None:
        ts = np.pi / 2 - np.arctan(p["mu"])
        p["th0"] = ts + TH0_FRAC * (np.pi / 2 - ts)
    return p


def rmu(t, p):
    return p["mu"] * np.sin(t) - np.cos(t)


def I1(t, p):
    return p["I"] - rmu(t, p) * (p["m"] * p["l"] ** 2) * np.cos(t)


def I2(t, p):
    return rmu(t, p) * (p["m"] * p["l"] ** 2) * np.sin(t)


def tha(t, p):
    return rmu(t, p) * (p["F0"] * p["l"] / p["kR"]) + p["th0"]


def thstop(p):
    """自锁角: r_mu(theta_stop) = 0"""
    return np.pi / 2 - np.arctan(p["mu"])


# ---- 视窗模式: default / extended (theta0>pi/2) / center (--at-pi2) ----
def extendedView(p):
    """是否启用 [theta0, pi] 扩展视窗 (theta0 > pi/2)."""
    return float(p["th0"]) > np.pi / 2


def centerView(p):
    """是否启用以 pi/2 为中心的中心视窗 (--at-pi2)."""
    return bool(p.get("centerView", False))


def viewRadius(p):
    """中心视窗半径 R = pi/2 - theta_stop = arctan(mu_m)."""
    return np.pi / 2 - thstop(p)


def viewMode(p):
    if centerView(p):
        return "center_pi2"
    return "extended" if extendedView(p) else "default"


def viewEnd(p):
    """主视窗右端点: center -> pi-theta_stop; extended -> pi; 否则 pi/2."""
    if centerView(p):
        return np.pi - thstop(p)
    return np.pi if extendedView(p) else np.pi / 2


def viewEndSym(p):
    """右端点的 LaTeX 符号."""
    if centerView(p):
        return r"\pi-\theta_{\mathrm{stop}}"
    return r"\pi" if extendedView(p) else r"\pi/2"


def viewEndTxt(p):
    """供 params.json 记录的纯文本端点名."""
    if centerView(p):
        return "pi-theta_stop"
    return "pi" if extendedView(p) else "pi/2"


def viewLabel(p):
    """视窗区间的 LaTeX 片段 (含 $), 供标题使用."""
    if centerView(p):
        return r"$[\theta_{\mathrm{stop}},\,\pi-\theta_{\mathrm{stop}}]$"
    return r"$[\theta_0,%s]$" % viewEndSym(p)


def Cof(p):
    """C = dot(theta)_0^2/(2 k_R);  K(theta0)=1  =>  dot(theta)^2(theta0) = w0^2"""
    return p["w0"] ** 2 / (2.0 * p["kR"])


def v0of(p):
    return float(p["v0"])


def refU(t, p):
    """u_ref = (v0/l)^2 csc^2(theta); theta=n*pi 处为极点 -> NaN"""
    t = np.asarray(t, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        s = np.sin(t)
        r = (v0of(p) / p["l"]) ** 2 / (s * s)
    return np.where(np.isfinite(r), r, np.nan)


def refW(t, p):
    """dot(theta)_ref = (v0/l)|csc(theta)| (只取正支)"""
    t = np.asarray(t, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        s = np.sin(t)
        r = np.abs((v0of(p) / p["l"]) / s)
    return np.where(np.isfinite(r), r, np.nan)


def solve(p, thStart=None, thEnd=None, N=None):
    a = thStart if thStart is not None else p["thStart"]
    b = thEnd if thEnd is not None else p["thEnd"]
    n = N if N is not None else p["N"]
    C = Cof(p)

    def rhs(t, y):
        K = np.exp(y[0])
        return [2.0 * I2(t, p) / I1(t, p),
                K * (t - tha(t, p)) / I1(t, p)]

    tR = np.linspace(p["th0"], b, n)
    tL = np.linspace(p["th0"], a, n)
    sR = solve_ivp(rhs, (p["th0"], b), [0.0, 0.0], t_eval=tR,
                   rtol=1e-11, atol=1e-13)
    sL = solve_ivp(rhs, (p["th0"], a), [0.0, 0.0], t_eval=tL,
                   rtol=1e-11, atol=1e-13)
    if not sL.success or not sR.success:
        raise ValueError("ODE integration failed: " + (sR.message if not sR.success else sL.message))
    th = np.concatenate([tL[::-1][:-1], tR])
    q = np.concatenate([sL.y[0][::-1][:-1], sR.y[0]])
    yy = np.concatenate([sL.y[1][::-1][:-1], sR.y[1]])
    K = np.exp(q)
    u = 2.0 * p["kR"] * (C - yy) / K
    u[~np.isfinite(u)] = np.nan
    w = np.where(u >= 0, np.sqrt(np.maximum(u, 0)), np.nan)
    return th, u, w, q, K


def windows(th, u):
    """u>=0 的连通物理区间 (完整窗口, 供汇总与负支图使用)"""
    ok = np.where(u >= 0)[0]
    if len(ok) == 0:
        return []
    out, s, prev = [], ok[0], ok[0]
    for k in ok[1:]:
        if k > prev + 1:
            out.append((float(th[s]), float(th[prev])))
            s = k
        prev = k
    out.append((float(th[s]), float(th[prev])))
    return out


def main_window(th, u, th0):
    for lo, hi in windows(th, u):
        if lo - 1e-9 <= th0 <= hi + 1e-9:
            return lo, hi
    return (np.nan, np.nan)


def sRefU(t, p):
    """参考解在标量 theta 处的值 (返回 Python float)."""
    return float(np.asarray(refU(t, p)).ravel()[0])


def slopeField(t, u, mu, p):
    """斜率场 F(theta,u;mu) = du/dtheta.

    与 solve() 积分的一阶线性方程 du/dtheta 是同一个右端, 区别只在 I1/I2/theta_alpha
    里出现的摩擦系数可独立指定为 mu (用于 mu in [mu_m, mu_s] 的一族方向).
    """
    q = dict(p)
    q["mu"] = mu
    t = np.asarray(t, dtype=float)
    u = np.asarray(u, dtype=float)
    return -(2.0 * I2(t, q) / I1(t, q) * u
             + 2.0 * p["kR"] * (t - tha(t, q)) / I1(t, q))


def dRefU(t, p):
    """d Phi2/dtheta = -2 (v0/l)^2 cos(theta)/sin(theta)^3."""
    t = np.asarray(t, dtype=float)
    s, c = np.sin(t), np.cos(t)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = -2.0 * (v0of(p) / p["l"]) ** 2 * c / s ** 3
    return np.where(np.isfinite(r), r, np.nan)


def tangencyResidual(t, p):
    """theta_f 的相切条件残差: F(t,Phi2(t);mu_s) - Phi2'(t)."""
    q = dict(p)
    q["mu"] = p["muS"]
    u = sRefU(t, p)
    f = -(2.0 * I2(t, q) / I1(t, q) * u
          + 2.0 * p["kR"] * (t - tha(t, q)) / I1(t, q))
    return float(f - dRefU(t, p))


def findThetaF(p, start, end=None):
    """First +mu_s release, including a root at the starting angle."""
    from scipy.optimize import brentq
    end = min(np.pi - 0.02, p["thEnd"]) if end is None else end
    if end < start:
        return None
    grid = np.linspace(start, end, 2400)
    vals = slopeField(grid, refU(grid, p), p["muS"], p) - dRefU(grid, p)
    if abs(vals[0]) <= 1e-8:
        return float(start)
    for i in np.flatnonzero(np.isfinite(vals[:-1]) & np.isfinite(vals[1:])
                            & (vals[:-1] * vals[1:] <= 0)):
        root = brentq(lambda x: tangencyResidual(x, p), grid[i], grid[i + 1])
        if abs(tangencyResidual(root, p)) < 1e-6:
            return float(root)
    return None


def integrateFrom(p, t0, u0, th):
    """以 (t0,u0) 为初值、用 mu_m 积分同一 ODE, 在 th 网格上给出 Phi1'.

    用 dense_output 双向积分, 因此 Phi1' 在 theta_f 左右两侧都有定义,
    "其余部分以虚线绘制" 才画得出来.
    """
    def rhs(t, y):
        return [-(2.0 * I2(t, p) * y[0]
                  + 2.0 * p["kR"] * (t - tha(t, p))) / I1(t, p)]

    a, b = float(th[0]), float(th[-1])
    sR = solve_ivp(rhs, (t0, b), [u0], rtol=1e-10, atol=1e-9,
                   dense_output=True)
    sL = solve_ivp(rhs, (t0, a), [u0], rtol=1e-10, atol=1e-9,
                   dense_output=True)
    if not sR.success or not sL.success:
        raise ValueError("ODE integration failed on the continuation branch")
    out = np.full(th.shape, np.nan)
    mr = th >= t0
    if np.any(mr):
        out[mr] = sR.sol(th[mr])[0]
    if np.any(~mr):
        out[~mr] = sL.sol(th[~mr])[0]
    out[~np.isfinite(out)] = np.nan
    return out


def firstZeroRight(th, u, t0):
    """u 在 t0 右侧第一个由正到负的过零点 (线性插值); 无则 None."""
    m = th > t0
    t, v = th[m], u[m]
    ok = np.isfinite(v)
    idx = np.where(ok[:-1] & ok[1:] & (v[:-1] > 0) & (v[1:] <= 0))[0]
    if len(idx) == 0:
        return None
    i = idx[0]
    return float(t[i] - v[i] * (t[i + 1] - t[i]) / (v[i + 1] - v[i]))


def baseViewX(p):
    """不含 theta_+' 扩展的原始视窗 (供 motionParts 求 theta_c, 避免循环依赖)."""
    if centerView(p):
        c = np.pi / 2
        R = viewRadius(p)
        xlo, xhi = c - R, c + R
        if xhi - xlo < 0.16:          # 极窄时对称扩展, 保持以 pi/2 为中心
            d = (0.16 - (xhi - xlo)) / 2
            xlo -= d
            xhi += d
        return [float(xlo), float(xhi)]
    xhi = viewEnd(p) + VIEW_PAD_R
    xlo = p["th0"] - VIEW_PAD_L
    if xhi - xlo < 0.16:
        xlo = xhi - 0.16
    return [float(xlo), float(xhi)]


_MCACHE = {}
_MKEYS = ("mu", "muS", "m", "l", "I", "kR", "F0", "th0", "w0", "v0")


def motionParts(p):
    """一次算出 Phi1 / Phi2 / Phi1' 与 theta_c / theta_f / theta_+' 并缓存.

    viewX 与所有绘图函数共用本结果, 每个参数组合只积分一次.
    找不到 theta_c 或 theta_f 时做明确降级, 结果里用 *_found / None 标记.
    """
    key = tuple(float(p[k]) for k in _MKEYS + ("thStart", "thEnd", "N"))
    key += (bool(centerView(p)), p.get("startMode", "auto"))
    if key in _MCACHE:
        return _MCACHE[key]
    th0 = p["th0"]
    mode = p.get("startMode", "auto")
    th, u, w, q, K = solve(p)
    xl0 = baseViewX(p)
    cr = crossings(th, u, p, *xl0) if mode == "auto" else []
    tc, uc = cr[0] if cr else (None, None)
    if mode == "auto" and tc is not None and tc <= th0 + 1e-9:
        mode = "phi2"
    start = th0 if mode != "auto" else tc
    tf, uf, wf, tpp = None, None, None, None
    tf_found = False
    u1p = np.full(th.shape, np.nan)
    if start is not None:
        if mode != "auto" and abs(np.sin(th0)) < 1e-9:
            raise ValueError("Phi2 is singular at theta0")
        if mode == "phi2":
            ref = sRefU(th0, p)
            if not np.isfinite(ref) or abs(np.sin(th0)) < 1e-9:
                raise ValueError("Phi2 is singular at theta0")
            edge = sorted(float(slopeField(th0, ref, mu, p))
                          for mu in (-p["muS"], p["muS"]))
            required = float(dRefU(th0, p))
            if required < edge[0] - 1e-8 or required > edge[1] + 1e-8:
                mode = "phi1prime"
        if mode == "phi1prime":
            tf = th0
        else:
            tf = findThetaF(p, start)
            tf_found = tf is not None
            if mode == "phi2" and tf is not None and tf <= th0 + 1e-9:
                mode = "phi1prime"
            if tf is None and mode == "auto":
                tf = start
        if tf is not None:
            uf = sRefU(tf, p)
            if not np.isfinite(uf):
                raise ValueError("Phi2 is singular at the release point")
            wf = float(np.sqrt(uf))
            u1p = integrateFrom(p, tf, uf, th)
            tpp = firstZeroRight(th, u1p, tf)
    # Include the exact junction and zero, so the two phase branches meet.
    knots = [x for x in (tc, tf, tpp) if x is not None]
    if knots:
        refined = np.union1d(th, knots)
        u, q, K, u1p = (np.interp(refined, th, arr) for arr in (u, q, K, u1p))
        th = refined
        if tc is not None:
            u[np.searchsorted(th, tc)] = sRefU(tc, p)
        if tf is not None:
            u1p[np.searchsorted(th, tf)] = uf
        if tpp is not None:
            u1p[np.searchsorted(th, tpp)] = 0.
        w = np.where(u >= 0, np.sqrt(np.maximum(u, 0.0)), np.nan)
    w1p = np.where(u1p >= 0, np.sqrt(np.maximum(u1p, 0.0)), np.nan)
    initial = p["w0"] if mode == "auto" else float(np.sqrt(sRefU(th0, p)))
    mp = dict(th=th, u=u, w=w, q=q, K=K, start_mode=mode, initial_w0=initial,
              crossings=cr if mode == "auto" else [],
              theta_c=tc if mode == "auto" else None,
              u_c=uc if mode == "auto" else None,
              theta_f=tf, u_f=uf, w_f=wf, theta_f_found=tf_found,
              theta_c_found=tc is not None and mode == "auto",
              u1p=u1p, w1p=w1p, theta_plus_prime=tpp, base_view=xl0)
    _MCACHE[key] = mp
    return mp


def viewX(p):
    """主要展示水平区间 (所有坐标轴只按这一段定标):

      default  [theta0-0.05, max(pi/2, theta_+')+0.11]
      extended [theta0-0.05, max(pi,   theta_+')+0.11]
      center   [pi/2-R,      max(pi/2+R, theta_+')+0.11]

    右端按 "pi/2 (或各模式原有右端) 与输入条件下 Phi1' 零点 theta_+' 二者最大值"
    决定, 且不在零点处刚好截断; 左端与纵轴定标保持不变 (尽量不放缩).
    """
    xl = baseViewX(p)
    tpp = motionParts(p)["theta_plus_prime"]
    if tpp is not None:
        xl = [xl[0], max(xl[1], tpp + VIEW_EXTRA_PAD + VIEW_PAD_R)]
    return [float(xl[0]), float(xl[1])]


def clipView(th, arr, xl, pad=0.02):
    """按视窗裁剪 (pad 让曲线在边界处自然延伸出框)"""
    m = (th >= xl[0] - pad) & (th <= xl[1] + pad)
    return np.where(m, arr, np.nan)


def clipw(th, arr, lo, hi, pad=0.32):
    """按完整物理窗口裁剪 (仅负支专用图/汇总使用)"""
    m = (th >= lo - pad) & (th <= hi + pad)
    return np.where(m, arr, np.nan)


def scanVals(key, p):
    """围绕当前有效值的一族扫描值; 有输入则围绕输入值, 否则围绕默认值"""
    b = float(p[key])
    if key == "mu":
        v = b + np.array([-0.12, -0.06, 0.0, 0.06, 0.12])
    elif key == "F0":
        v = b * np.array([0.50, 0.75, 1.00, 1.25, 1.50])
    elif key == "th0":
        v = b + np.array([-0.09, -0.045, 0.0, 0.045, 0.09])
    elif key == "kR":
        v = b * np.array([0.70, 0.85, 1.00, 1.20, 1.50])
    elif key == "I":
        v = b * np.array([0.40, 0.70, 1.00, 1.50, 2.20])
    elif key == "v0":
        v = b * np.array([0.40, 0.60, 0.80, 1.00, 1.30])
    elif key == "w0":
        v = b * np.array([0.80, 0.90, 1.00, 1.10, 1.20])
        v = np.clip(v, 0.0, None)
    elif key == "m":
        v = b * np.array([0.60, 0.80, 1.00, 1.30, 1.70])
    elif key == "l":
        v = b * np.array([0.80, 0.90, 1.00, 1.15, 1.30])
    else:
        v = np.array([b])
    if key in ("mu", "m", "l", "I", "kR", "v0"):
        # 下限用相对值: 新尺度下 I~1e-6, 绝对下限 1e-3 会把整族夹成同一个值
        v = np.clip(v, max(1e-12, 1e-6 * b), None)
    if key == "F0":
        v = np.clip(v, 0.0, None)
    if key == "th0":
        ts = thstop(p)
        v = np.clip(v, ts + 0.012, viewEnd(p) - 0.006)
    return [float(x) for x in v]


def summaryRange(key, p, n=24):
    """汇总图连续扫描范围, 同样围绕当前有效值"""
    b = float(p[key])
    if key == "mu":
        return np.clip(np.linspace(max(0.02, b - 0.28), b + 0.28, n), 0.02, 0.95)
    if key == "F0":
        return np.linspace(0.2 * b, 1.8 * b, n)
    if key == "th0":
        return np.linspace(thstop(p) + 0.012, viewEnd(p) - 0.006, n)
    if key == "w0":
        return np.linspace(0.0, 1.5 * b, n)
    return np.linspace(b, b, n)


# ============================================================ 绘图辅助
BLUE = "#1f5fd0"
COLORS = [BLUE, "#d6551a", "#2a9d5b", "#8b4fc9", "#c22f2f", "#0b8b8b"]
GREY = "0.45"
REF = "#8e1b6b"
CROSS = "#0d7a4a"
PHI1 = BLUE             # Phi1  (mu_m 直接解出的 u)
PHI2 = REF              # Phi2  (v0/l)^2 csc^2(theta)
PHI1P = "#d6551a"       # Phi1' (以 theta_f 为初值重新积分)


def band(ax, th, u, color, label=None, lw=2.0):
    up = np.where(u >= 0, u, np.nan)
    ax.plot(th, up, color=color, lw=lw, label=label, zorder=3)


def style(ax, ylabel, xlabel=r"$\theta$  (rad)", neg_shade=True):
    if neg_shade:
        ax.axhspan(-1e3, 0, color="#f8e6e2", alpha=0.65, zorder=0)
    ax.axhline(0, color="k", ls=":", lw=1.0, zorder=2)
    ax.grid(alpha=0.3, ls=":", lw=0.7)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.tick_params(labelsize=9)


def marks(ax, p, ylo, yhi):
    """竖线标注; 只画落在当前视窗内的线. 标签水平、顶部对齐."""
    xl = ax.get_xlim()
    ts = thstop(p)
    dy = yhi - ylo
    box = dict(fc="w", ec="none", alpha=0.88, pad=0.45)
    if xl[0] <= ts <= xl[1]:
        ax.axvline(ts, color=GREY, ls="--", lw=1.1, zorder=2)
        ax.text(ts + 0.006, yhi - 0.20 * dy, r"$\theta_{\mathrm{stop}}$",
                fontsize=9, ha="left", va="center", color=GREY,
                bbox=box, zorder=6)
    if xl[0] <= p["th0"] <= xl[1]:
        ax.axvline(p["th0"], color="k", ls="--", lw=1.2, zorder=2)
        ax.text(p["th0"] + 0.006, yhi - 0.07 * dy, r"$\theta_0$",
                fontsize=9, ha="left", va="center", bbox=box, zorder=6)
    xe = viewEnd(p)
    if xl[0] <= xe <= xl[1]:
        ax.axvline(xe, color=GREY, ls=":", lw=1.1, zorder=2)
        # 扩展视窗下 theta0 与右端点较近, 标签下移避免与 theta_0 标签重叠
        ytag = yhi - (0.22 if (extendedView(p) or centerView(p)) else 0.07) * dy
        ax.text(xe + 0.006, ytag, r"$%s$" % viewEndSym(p),
                fontsize=9, ha="left", va="center", color=GREY,
                bbox=box, zorder=6)


def _finite_max(arrs):
    mx = 0.0
    for a in arrs:
        v = np.asarray(a, dtype=float)
        v = v[np.isfinite(v)]
        if v.size:
            mx = max(mx, float(v.max()))
    return mx if mx > 0 else 1.0


def ylims_u(us):
    mx = _finite_max(us)
    return [-0.16 * mx, 1.16 * mx]


def ylims_w(ws):
    """只画正支: y 轴自 0 起"""
    mx = _finite_max(ws)
    return [0.0, 1.18 * mx]


SAVE_DPI = 165


def savefig(fig, outdir, name):
    fig.savefig(os.path.join(outdir, name), dpi=SAVE_DPI)
    plt.close(fig)


# ============================================================ 运动曲线 / 斜率场绘图
def piecewise(ax, th, y, lo, hi, color, lw=2.1, label=None,
              dash_alpha=0.5, solid_alpha=1.0, zorder=3):
    """[lo,hi] 用实线, 其余用虚线 (同一条曲线, 长短/颜色一致).

    lo/hi 为 None 或 hi<lo 时整条退化为虚线 (找不到 theta_c/theta_f 的降级情形).
    实线与虚线共享边界样本, 因此分段处不会断开.
    """
    y = np.asarray(y, dtype=float)
    ok = np.isfinite(y)
    if not np.any(ok):
        return []
    th = np.asarray(th, dtype=float)
    if lo is None or hi is None or hi < lo:
        lo = hi = float(th[0]) - 1.0
    i0 = int(np.clip(np.searchsorted(th, lo), 0, len(th) - 1))
    i1 = int(np.clip(np.searchsorted(th, hi), 0, len(th) - 1))
    if i1 < i0:
        i0, i1 = i1, i0
    artists = []
    for sl in (slice(0, i0 + 1), slice(i1, None)):
        line, = ax.plot(th[sl], np.where(ok[sl], y[sl], np.nan),
                color=color, ls="--", lw=0.85 * lw, alpha=dash_alpha,
                zorder=zorder - 0.5)
        artists.append(line)
    line, = ax.plot(th[i0:i1 + 1],
            np.where(ok[i0:i1 + 1], y[i0:i1 + 1], np.nan),
            color=color, ls="-", lw=lw, alpha=solid_alpha,
            label=label, zorder=zorder)
    artists.append(line)
    return artists


def tripletCurves(p, mp, th=None, kind="u"):
    """返回 (Phi1, Phi2, Phi1') 在给定 theta 网格上的三条曲线."""
    if th is None:
        th = mp["th"]
    if kind == "u":
        c1 = np.where(np.isfinite(mp["u"]), mp["u"], np.nan)
        c2 = refU(th, p)
        c1p = mp["u1p"]
    else:
        c1 = np.where(np.isfinite(mp["w"]), mp["w"], np.nan)
        c2 = refW(th, p)
        c1p = mp["w1p"]
    c2 = np.where(np.isfinite(c2) & (np.abs(np.sin(th)) >= 1e-3), c2, np.nan)
    if mp["start_mode"] != "auto":
        c1 = np.full(th.shape, np.nan)
    if mp["start_mode"] == "phi1prime":
        c2 = np.full(th.shape, np.nan)
    return c1, c2, c1p


def tripletSegs(p, mp):
    """三条曲线各自的实线区间: [theta0,theta_c], [theta_c,theta_f],
    [theta_f,theta_+'] (None 表示无交点/无相切点, 全部虚线)."""
    tc, tf, tpp = mp["theta_c"], mp["theta_f"], mp["theta_plus_prime"]
    mode = mp["start_mode"]
    start = p["th0"] if mode == "phi2" else tc
    end = tf if tf is not None else mp["base_view"][1]
    if mode == "phi1prime":
        start = None
    return [(p["th0"], tc), (start, end),
            (tf, tpp if tpp is not None else mp["base_view"][1])]


def drawTriplet(ax, th, curves, segs, colors, labels=None, lw=2.1,
                dash_alpha=0.5, zorder=3):
    """按实线/虚线规则一次画出 Phi1 / Phi2 / Phi1'; curves 中某项为 None 即跳过."""
    for k, (y, seg, col) in enumerate(zip(curves, segs, colors)):
        if y is None:
            continue
        lab = labels[k] if labels else None
        piecewise(ax, th, y, seg[0], seg[1], col, lw=lw, label=lab,
                  dash_alpha=dash_alpha, zorder=zorder)


def ylims_motion(a1, a1p, kind="u"):
    """纵轴只按 Phi1 定标; Phi1' 只允许在 2 倍 Phi1 峰值以内参与,
    csc^2 的发散段与 Phi1' 的数学延拓都不拉伸坐标轴 (尽量不放缩).
    a1/a1p 可为单条数组或多条曲线的列表 (scan 图)."""
    if isinstance(a1, (list, tuple)):
        a1 = np.concatenate([np.asarray(x, dtype=float) for x in a1])
    if isinstance(a1p, (list, tuple)):
        a1p = np.concatenate([np.asarray(x, dtype=float) for x in a1p])
    mx = _finite_max([a1])
    v = np.asarray(a1p, dtype=float)
    v = v[np.isfinite(v) & (v >= 0) & (v <= 2.0 * mx)]
    if v.size:
        mx = max(mx, float(v.max()))
    return ([-0.16 * mx, 1.16 * mx] if kind == "u"
            else [0.0, 1.18 * mx])


def fieldMarks(ax, p, mp, ylo, yhi):
    """theta_c / theta_f / theta_+' 竖线 + 水平标签 (与 marks() 的标签错开高度)."""
    xl = ax.get_xlim()
    dy = yhi - ylo
    box = dict(fc="w", ec="none", alpha=0.88, pad=0.4)
    items = [("theta_c", r"$\theta_c$", CROSS, 0.36),
             ("theta_f", r"$\theta_f$", PHI2, 0.51),
             ("theta_plus_prime", r"$\theta_{+}'$", PHI1P, 0.66)]
    for key, sym, col, frac in items:
        v = mp.get(key)
        if v is None or not (xl[0] <= v <= xl[1]):
            continue
        ax.axvline(v, color=col, ls=":", lw=1.3, zorder=2)
        ax.text(v + 0.005, yhi - frac * dy, sym, fontsize=9.2, ha="left",
                va="center", color=col, bbox=box, zorder=7)


def fieldMus(p, n=32):
    return np.linspace(-p["muS"], p["muS"], n + 1)


def drawRef(ax, p, xlim, ytop, kind="u", with_label=True,
            color=None, lw=None, ls=None, label=None):
    """只画落在坐标框内的那段参考曲线; 坐标轴上下限不改动 (无负支)"""
    t = np.linspace(xlim[0], xlim[1], 3000)
    r = refU(t, p) if kind == "u" else refW(t, p)
    bad = (~np.isfinite(r)) | (np.abs(np.sin(t)) < 1e-3) | (r > 1.02 * ytop)
    r = np.where(bad, np.nan, r)
    col = REF if color is None else color
    line = "-." if ls is None else ls
    width = 1.9 if lw is None else lw
    lab = label if label is not None else (
        r"ref. $(v_0/l)^2\csc^2\theta$" if kind == "u"
        else r"ref. $(v_0/l)|\csc\theta|$")
    vv = abs(v0of(p) / p["l"])
    if (vv ** 2 if kind == "u" else vv) > ytop:
        lab += r" $\uparrow$"
    ax.plot(t, r, color=col, ls=line, lw=width, alpha=0.95,
            label=lab if with_label else None, zorder=4)


def crossings(th, u, p, xlo, xhi):
    """视窗内 u(theta)=u_ref(theta) 的交点"""
    r = refU(th, p)
    d = u - r
    ok = (np.isfinite(u) & np.isfinite(r) & (u >= 0) &
          (th >= xlo - 1e-9) & (th <= xhi + 1e-9))
    d = np.where(ok, d, np.nan)
    d1, d2 = d[:-1], d[1:]
    g = np.isfinite(d1) & np.isfinite(d2) & (d1 * d2 < 0)
    i = np.where(g)[0]
    f = -d1[i] / (d2[i] - d1[i])
    tc = th[i] + f * (th[i + 1] - th[i])
    uc = u[i] + f * (u[i + 1] - u[i])
    exact = np.flatnonzero(ok & (np.abs(d) <= 1e-10))
    crossings_found = sorted(zip(np.r_[tc, th[exact]], np.r_[uc, u[exact]]))
    return [(float(x), float(y)) for j, (x, y) in enumerate(crossings_found)
            if j == 0 or x - crossings_found[j - 1][0] > 1e-9]


def gCurve(th, u, p):
    """g = l*sqrt(u)|sin(theta)|; 交点存在 <=> v0 落在 g 的值域内"""
    return p["l"] * np.sqrt(np.maximum(u, 0.0)) * np.abs(np.sin(th))


def gRange(th, u, p, xl):
    m = (np.isfinite(u) & (u >= 0) &
         (th >= xl[0]) & (th <= xl[1]))
    g = np.where(m, gCurve(th, u, p), np.nan)
    if not np.any(np.isfinite(g)):
        return 0.0, 1.0, float(xl[1])
    i = int(np.nanargmax(g))
    return float(np.nanmin(g)), float(g[i]), float(th[i])


def markCross(ax, cr, text=False, ms=8.0):
    if not cr:
        return False
    ax.plot([c[0] for c in cr], [c[1] for c in cr], "o", ms=ms,
            mfc="w", mec=CROSS, mew=2.0, linestyle="None", zorder=9)
    if text:
        for k, (x, y) in enumerate(cr):
            ax.annotate(r"$\theta_\times=%.3f$" % x, xy=(x, y),
                        xytext=(0, 13 + (k % 2) * 12),
                        textcoords="offset points", ha="center",
                        fontsize=8.2, color=CROSS, zorder=10,
                        bbox=dict(fc="w", ec="none", alpha=0.85, pad=0.4))
    return True


def diffCurve(t, u, p, ytop=None):
    """两函数差值 u-u_ref.

    ytop 不为 None 时 (扩展视窗 [theta0, pi]) 屏蔽参考解超出坐标框的段:
    csc^2(theta) 在 theta=pi 发散, 不屏蔽会把差值纵轴拉到 1e12 量级.
    默认视窗 [theta0, pi/2] 内 csc^2 有界, 不传 ytop 即保持原行为.
    """
    r = refU(t, p)
    if ytop is not None:
        r = np.where(np.isfinite(r) & (r <= 1.02 * ytop), r, np.nan)
    d = u - r
    ok = np.isfinite(u) & (u >= 0) & np.isfinite(d) & np.isfinite(r)
    return np.where(ok, d, np.nan)


# ============================================================ 图 1 基准
SCAN_SYMBOL = {"mu": r"\mu_m", "F0": "F_0", "th0": r"\theta_0",
               "kR": "k_R", "I": "I", "v0": "v_0", "w0": "w_0"}


def case_label(key, v, q):
    if key == "mu":
        return r"$\mu_m=%.2f,\ \theta_{\mathrm{stop}}=%.3f$" % (v, thstop(q))
    return r"$%s=%.5g$" % (SCAN_SYMBOL[key], v)


def scan_groups(groups, p, outdir, stem):
    """One output per coordinate system, with identical scan cases."""
    xl = viewX(p)
    prepared = []
    for key, values in groups:
        cases = []
        for value in values:
            q = dict(p, **{key: value})
            mq = motionParts(q)
            cases.append((q, mq, case_label(key, value, q)))
        prepared.append((key, cases))
    outputs = []
    for kind, suffix in (("u", "energy"), ("w", "phase")):
        fig, axes = plt.subplots(len(groups), 1, figsize=(9, 4.7 * len(groups)), squeeze=False)
        symbols = ", ".join("$" + SCAN_SYMBOL[k] + "$" for k, _ in groups)
        fig.suptitle("Parameter scan: " + symbols)
        for ax, (key, cases) in zip(axes[:, 0], prepared):
            all_y = []
            style(ax, r"$\dot{\theta}^2$" if kind == "u" else r"$\dot{\theta}$",
                  neg_shade=kind == "u")
            ax.set_xlim(xl)
            reference_labeled = False
            for j, (q, mp, label) in enumerate(cases):
                th = mp["th"]
                curves = [clipView(th, y, xl) for y in tripletCurves(q, mp, kind=kind)]
                limit_curves = [curves[0]] if mp["start_mode"] == "auto" else [curves[2]]
                if not np.isfinite(limit_curves[0]).any():
                    limit_curves = [curves[1]]
                all_y.extend(limit_curves)
                shared_ref = key != "v0"
                varying = (0, 2) if shared_ref else (0, 1, 2)
                first = next((i for i in varying if np.isfinite(curves[i]).any()), None)
                labels = [label if i == first else None for i in range(3)]
                if shared_ref and not reference_labeled and np.isfinite(curves[1]).any():
                    labels[1] = r"$\Phi_2$ (shared)"
                    reference_labeled = True
                color = COLORS[j % len(COLORS)]
                segs = tripletSegs(q, mp)
                signs = (1,) if kind == "u" else (1, -1)
                for sign in signs:
                    drawTriplet(ax, th, [sign * y for y in curves], segs,
                                [color, PHI2 if key != "v0" else color, color],
                                labels=labels if sign == 1 else None, lw=1.7)
                    cr = [(x, y if kind == "u" else sign * np.sqrt(y))
                          for x, y in mp["crossings"] if y >= 0 and xl[0] <= x <= xl[1]]
                    markCross(ax, cr, ms=4.5)
            maximum = _finite_max(all_y)
            ax.set_ylim((-.15 * maximum, 1.18 * maximum) if kind == "u"
                        else (-1.18 * maximum, 1.18 * maximum))
            marks(ax, p, *ax.get_ylim())
            ax.legend(fontsize=8, loc="lower left")
            if len(groups) > 1:
                ax.set_title("$" + SCAN_SYMBOL[key] + "$")
        fig.tight_layout()
        name = f"{stem}_{suffix}.png"
        savefig(fig, outdir, name)
        outputs.append(name)
    return outputs


# ============================================================ 图 6 汇总
def fig06(p, outdir, given=()):
    """历史保留的行程汇总图 (横轴为参数值); 每个未被输入的参数一个子面板."""
    sweeps = [(k, lab) for k, lab in
              [("mu", r"$\mu_m$"), ("F0", r"$F_0$"),
               ("th0", r"$\theta_0$"), ("w0", r"$\dot\theta_{t=0}$")]
              if k not in given]
    if not sweeps:
        return False
    n = len(sweeps)
    nr, nc = (2, 2) if n > 2 else ((1, 2) if n > 1 else (1, 1))
    fig, ax = plt.subplots(nr, nc, figsize=(13.2, 4.1 * nr), squeeze=False)
    fig.suptitle(r"Summary: stroke $[\theta_0,\theta_+]$ and its width vs. each "
                 r"parameter  (dotted vertical = current value)", fontsize=12.0)
    for k, (key, lab) in enumerate(sweeps):
        a = ax.flat[k]
        vals = summaryRange(key, p)
        t0_l, hi_l = [], []
        for v in vals:
            q = P(**dict(p, **{key: v}))
            th, u, _, _, _ = solve(q, N=5000)
            _, hi = main_window(th, u, q["th0"])
            t0_l.append(q["th0"])
            hi_l.append(hi)
        t0_l = np.array(t0_l)
        hi_l = np.array(hi_l)
        wid = hi_l - t0_l
        a.fill_between(vals, t0_l, hi_l, color=BLUE, alpha=0.10,
                       label=r"stroke $[\theta_0,\theta_+]$")
        a.plot(vals, t0_l, color=BLUE, lw=2.0, label=r"$\theta_0$")
        a.plot(vals, hi_l, color="#d6551a", lw=2.0, label=r"$\theta_+$")
        a.plot(vals, wid, color="#2a9d5b", lw=1.6, ls="--",
               label=r"$\theta_+-\theta_0$")
        if key == "mu":
            a.plot(vals, np.pi / 2 - np.arctan(vals), color=GREY, ls="--",
                   lw=1.5, label=r"$\theta_{\mathrm{stop}}$")
        a.axvline(p[key], color="k", ls=":", lw=1.1)
        a.set_ylim(bottom=0)
        xe = viewEnd(p)
        a.axhline(xe, color=GREY, ls=":", lw=1.2, zorder=2)
        a.text(0.995, xe, r"$\theta=%s$ (view end)" % viewEndSym(p),
               transform=a.get_yaxis_transform(), ha="right", va="bottom",
               fontsize=8.0, color=GREY,
               bbox=dict(fc="w", ec="none", alpha=0.85, pad=0.6))
        a.grid(alpha=0.3, ls=":", lw=0.7)
        a.set_xlabel(lab)
        a.set_ylabel(r"$\theta$  (rad)")
        a.set_title(r"(%c) varying %s" % (97 + k, lab), fontsize=10.5)
        loc = "upper left" if key == "F0" else "lower left"
        a.legend(fontsize=7.0, loc=loc, framealpha=0.95, ncol=2,
                 labelspacing=0.3, handlelength=1.3, borderpad=0.35,
                 columnspacing=0.8)
    for j in range(n, nr * nc):
        ax.flat[j].set_visible(False)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    savefig(fig, outdir, "06_summary.png")
    return True


# ============================================================ 图 7 两函数差值
def fig07(p, th, u, outdir, given=()):
    xl = viewX(p)
    u_v = clipView(th, u, xl)
    v0b = v0of(p)
    show_v0 = "v0" not in given
    show_mu = "mu" not in given
    vscan = scanVals("v0", p) if show_v0 else []
    muscan = ([m * float(p["mu"]) for m in [0.55, 0.80, 1.00, 1.30]]
              if show_mu else [])

    # 扩展视窗下 csc^2 在 pi 发散: 屏蔽参考解超出 (a) 面板纵轴的段,
    # 保证差值纵轴不被拉爆 (默认视窗不传 ytop, 行为不变)
    ytop7 = ylims_u([u_v])[1] if extendedView(p) else None
    d0 = diffCurve(th, u_v, p, ytop7)
    d_v0, d_mu, t_mu = [], [], []
    for v in vscan:
        q = P(**dict(p, v0=v))
        d_v0.append(diffCurve(th, u_v, q, ytop7))
    for mu in muscan:
        q = P(**dict(p, mu=mu))
        t2, u2, _, _, _ = solve(q)
        t_mu.append(t2)
        d_mu.append(diffCurve(t2, clipView(t2, u2, xl), q, ytop7))
    extra = []
    if show_v0:
        extra.append("v0")
    if show_mu:
        extra.append("mu")
    allv = np.concatenate([d[np.isfinite(d)] for d in [d0] + d_v0 + d_mu])
    if allv.size == 0:
        allv = np.array([0.0])
    lo_d, hi_d = min(float(allv.min()), 0.0), max(float(allv.max()), 0.0)
    pad = 0.10 * (hi_d - lo_d) if hi_d > lo_d else 0.1
    # 上方多留空间, 让 (c) 的五行图例不压住最高那条差值曲线
    yl_d = [lo_d - pad, hi_d + 2.2 * pad]

    nr = 2 if extra else 1
    fig, ax = plt.subplots(nr, 2, figsize=(13.2, 4.2 * nr), squeeze=False)
    fig.suptitle(r"Difference on %s:  " % viewLabel(p)
                 + r"$\Delta u = u-u_{\rm ref}$,  $u=\dot\theta^2$ (ODE),  "
                 + r"$u_{\rm ref}=(v_0/l)^2\csc^2\theta$"
                 + r"     [$v_0=%.4f$ m/s]" % v0b, fontsize=11.4)

    # (a) 两曲线叠加 + 差值填充
    a = ax[0, 0]
    style(a, r"$\dot\theta^2$")
    a.set_xlim(*xl)
    a.set_ylim(*ylims_u([u_v]))
    ytop = a.get_ylim()[1]
    band(a, th, u_v, BLUE, r"$u=\dot\theta^2$ (ODE solution)")
    drawRef(a, p, xl, ytop, "u")
    cr7 = crossings(th, u_v, p, *xl)
    markCross(a, cr7, text=True)
    r = refU(th, p)
    r = np.where(np.isfinite(r) & (r <= ytop), r, np.nan)
    ok = np.isfinite(u_v) & (u_v >= 0) & np.isfinite(r)
    a.fill_between(th, u_v, r, where=ok, color=REF, alpha=0.18,
                   interpolate=True, zorder=1)
    a.plot([p["th0"]], [p["w0"] ** 2], "o", color=BLUE, ms=6, zorder=5)
    marks(a, p, *a.get_ylim())
    a.legend(fontsize=7.8, loc="lower center", framealpha=0.95)
    if np.any(np.isfinite(r)):
        a.text(0.03, 0.06, r"shaded = $u-u_{\rm ref}$",
               transform=a.transAxes, fontsize=8, color=REF)
    else:
        a.text(0.03, 0.06, r"ref. above frame; $\Delta u$ in (b)-(d)",
               transform=a.transAxes, fontsize=7.6, color=GREY,
               bbox=dict(fc="w", ec="none", alpha=0.85, pad=0.3))
    a.set_title(r"(a) overlay at baseline", fontsize=10.5)

    # (b) 基准差值
    b = ax[0, 1]
    style(b, r"$\Delta u = u-u_{\rm ref}$", neg_shade=False)
    b.set_xlim(*xl)
    b.set_ylim(*yl_d)
    b.fill_between(th, 0, d0, where=np.isfinite(d0) & (d0 >= 0),
                   color="#2a9d5b", alpha=0.25, interpolate=True, zorder=2)
    b.fill_between(th, 0, d0, where=np.isfinite(d0) & (d0 < 0),
                   color="#c22f2f", alpha=0.18, interpolate=True, zorder=2)
    b.plot(th, d0, color=BLUE, lw=2.1, zorder=3)
    marks(b, p, *b.get_ylim())
    b.set_title(r"(b) $\Delta u(\theta)$ at baseline", fontsize=10.5)
    if extendedView(p):
        # 扩展视窗里 csc^2 在 pi 发散, 超出 (a) 面板纵轴的段已按
        # "不拉伸坐标轴"原则省略, 右侧因此留白; 给出说明避免误读
        b.text(0.35, 0.06, r"ref. $\csc^2\theta\to\infty$ at $\pi$: "
                            r"above-frame part omitted",
               transform=b.transAxes, ha="left", va="bottom", fontsize=7.4,
               color=GREY, bbox=dict(fc="w", ec="none", alpha=0.85, pad=0.3))

    # (c)/(d): 只对未被输入的参数取多个值画多条曲线
    for idx, kind in enumerate(extra):
        a2 = ax[1, idx]
        style(a2, r"$\Delta u$", neg_shade=False)
        a2.set_xlim(*xl)
        a2.set_ylim(*yl_d)
        marks(a2, p, *a2.get_ylim())
        tag = chr(ord("c") + idx)
        if kind == "v0":
            for j, (v, dj) in enumerate(zip(vscan, d_v0)):
                a2.plot(th, dj, color=COLORS[j], lw=1.9,
                        label=r"$v_0=%.2f$ m/s" % v, zorder=3)
            a2.legend(fontsize=7.4, loc="upper right", framealpha=0.95, ncol=2,
                      labelspacing=0.25, handlelength=1.3, borderpad=0.3,
                      columnspacing=0.8)
            a2.set_title(r"(%s) $\Delta u$ vs. $v_0$ (ODE solution fixed)"
                         % tag, fontsize=10.5)
        else:
            for j, (mu, t2, dj) in enumerate(zip(muscan, t_mu, d_mu)):
                a2.plot(t2, dj, color=COLORS[j], lw=1.9,
                        label=r"$\mu_m=%.3f$" % mu, zorder=3)
            a2.legend(fontsize=8, loc="upper right", framealpha=0.95)
            a2.set_title(r"(%s) $\Delta u$ vs. $\mu_m$" % tag, fontsize=10.5)
    if nr == 2:
        for j in range(len(extra), 2):
            ax[1, j].set_visible(False)

    fig.tight_layout(rect=[0, 0, 1, 0.94])
    savefig(fig, outdir, "07_difference.png")


# ============================================================ 图 8  v0 参数扫描
def fig08(p, th, u, w, outdir):
    """(a) 固定坐标轴下的一族参考曲线 + 交点;
    (b) 视窗内交点位置随 v0 的轨迹 (横轴聚焦临界带)."""
    xl = viewX(p)
    u_v = clipView(th, u, xl)
    gmin, vstar, tstar = gRange(th, u, p, xl)
    vscan = scanVals("v0", p)
    vlo = max(0.01, 0.80 * gmin)
    vhi = max(1.15 * vstar, 1.05 * vlo)
    vs = np.linspace(vlo, vhi, 240)

    fig, ax = plt.subplots(1, 2, figsize=(13.4, 5.4))
    fig.suptitle(r"Chalk speed $v_0$ as a free parameter  "
                 r"(view-limited $v_0^*=%.4f$ m/s at $\theta^*=%.3f$; "
                 r"$g_{\min}=%.4f$ m/s);  $\dot\theta_{t=0}=%.2f$"
                 % (vstar, tstar, gmin, p["w0"]), fontsize=11.2)

    a = ax[0]
    style(a, r"$\dot\theta^2$")
    band(a, th, u_v, BLUE, r"$\dot\theta^2$ (ODE, fixed)", 2.3)
    a.set_xlim(*xl)
    a.set_ylim(*ylims_u([u_v]))
    ytop = a.get_ylim()[1]
    for j, v in enumerate(vscan):
        q = P(**dict(p, v0=v))
        col = COLORS[j % len(COLORS)]
        drawRef(a, q, xl, ytop, "u", color=col, lw=1.7,
                label=r"$v_0=%.2f$ m/s" % v)
        cr = crossings(th, u, q, *xl)
        if cr:
            a.plot([x for x, _ in cr], [y for _, y in cr], "o", ms=6.0,
                   mfc="w", mec=col, mew=1.8, linestyle="None", zorder=9)
    # 参考解在视窗内的最小值由 max|sin(theta)| 决定; 扩展视窗不含 pi/2,
    # 用视窗内 csc^2 的下界修正提示阈值 (默认视窗 smax=1, 与原式完全一致)
    smax = 1.0
    if extendedView(p):
        smax = float(np.max(np.abs(np.sin(np.linspace(xl[0], xl[1], 2000)))))
    thr = p["l"] * np.sqrt(ytop) * smax
    a.text(0.5, 0.955, r"$v_0>%.2f$ m/s: ref. curve above frame" % thr,
           transform=a.transAxes, ha="center", va="top", fontsize=7.8,
           color=REF, bbox=dict(fc="w", ec="none", alpha=0.88, pad=0.4))
    marks(a, p, *a.get_ylim())
    a.set_title(r"(a) fixed axes, $\circ$ = intersection (if any)",
                fontsize=10.8)

    b = ax[1]
    br1 = np.full_like(vs, np.nan)
    br2 = np.full_like(vs, np.nan)
    for k, v in enumerate(vs):
        q = P(**dict(p, v0=v))
        cr = crossings(th, u, q, *xl)
        if len(cr) >= 1:
            br1[k] = cr[0][0]
        if len(cr) >= 2:
            br2[k] = cr[-1][0]
    b.plot(vs, br1, color=BLUE, lw=2.1,
           label=r"left branch $\theta_{\times,1}$")
    b.plot(vs, br2, color="#d6551a", lw=2.1,
           label=r"right branch $\theta_{\times,2}$")
    b.axvline(vstar, color=GREY, ls="--", lw=1.2)
    b.axvline(gmin, color=GREY, ls=":", lw=1.1)
    b.axhline(tstar, color=GREY, ls=":", lw=1.0)
    if vlo <= v0of(p) <= vhi:
        b.axvline(v0of(p), color="k", ls=":", lw=1.2)
    for j, v in enumerate(vscan):
        if not (vlo <= v <= vhi):
            continue
        q = P(**dict(p, v0=v))
        cr = crossings(th, u, q, *xl)
        if cr:
            b.plot([v] * len(cr), [x for x, _ in cr], "o", ms=5.5,
                   mfc="w", mec=COLORS[j % len(COLORS)], mew=1.6,
                   linestyle="None", zorder=6)
    b.set_xlim(vlo, vhi)
    b.set_ylim(*xl)
    b.text(0.02, 0.97,
           r"intersection only for $v_0\in[g_{\min},v_0^*]$",
           transform=b.transAxes, ha="left", va="top", fontsize=8.0,
           color=GREY, bbox=dict(fc="w", ec="none", alpha=0.85, pad=0.4))
    b.text(vstar, tstar, r"  $v_0^*=%.3f$" % vstar, fontsize=8.0,
           color=GREY, va="bottom")
    if not (vlo <= v0of(p) <= vhi):
        b.text(0.02, 0.03, r"current $v_0=%.2f$ m/s: right of view" % v0of(p),
               transform=b.transAxes, ha="left", va="bottom",
               fontsize=8.0, color="k",
               bbox=dict(fc="w", ec="none", alpha=0.85, pad=0.4))
    b.set_xlabel(r"$v_0$  (m/s)")
    b.set_ylabel(r"$\theta_\times$  (rad)")
    b.grid(alpha=0.3, ls=":", lw=0.7)
    b.legend(fontsize=8.2, loc="lower right", framealpha=0.95)
    b.set_title(r"(b) intersection locus vs. $v_0$ (view-limited)",
                fontsize=10.8)

    fig.tight_layout(rect=[0, 0.115, 1, 0.92])
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=len(l), fontsize=8.3,
               frameon=False, bbox_to_anchor=(0.5, 0.012))
    savefig(fig, outdir, "08_v0.png")


# ============================================================ 图 9 负支专用图
def fig19(p, outdir):
    """斜率场专用说明图: (a) 扇形全景 + colorbar; (b) theta_f 的相切条件诊断."""
    import matplotlib as mpl
    mp = motionParts(p)
    th = mp["th"]
    xl = viewX(p)
    u1, u2, u1p = tripletCurves(p, mp, th, "u")
    uv = [clipView(th, x, xl) for x in (u1, u2, u1p)]
    segs = tripletSegs(p, mp)
    tc, tf = mp["theta_c"], mp["theta_f"]

    fig, ax = plt.subplots(1, 2, figsize=(14.6, 5.9))
    fig.suptitle(
        r"Slope field $\dfrac{\mathrm{d}\dot\theta^2}{\mathrm{d}\theta}="
        r"-\left(\dfrac{2I_2}{I_1}\dot\theta^2"
        r"+2k_R\dfrac{\theta-\theta_\alpha}{I_1}\right)$, "
        r"$\mu\in[-\mu_s,\mu_s]=[-%.2f,%.2f]$" % (p["muS"], p["muS"]),
        fontsize=11.6)

    a = ax[0]
    style(a, r"$\dot\theta^2$", neg_shade=False)
    a.set_xlim(*xl)
    import motion_plot as charts
    import slope_field
    a.set_ylim(charts.axes_limits(p, mp, "energy", xl, (0, 1, 2)))
    drawTriplet(a, th, uv, segs, [PHI1, PHI2, PHI1P],
                labels=charts.LABELS, lw=1.9)
    marks(a, p, *a.get_ylim())
    fieldMarks(a, p, mp, *a.get_ylim())
    a.set_title(r"(a) symmetric two-lobe circular fans over the whole "
                r"$\theta>\theta_0$ plane", fontsize=10.2)
    a.legend(fontsize=8.0, loc="upper right", framealpha=0.94)

    b = ax[1]
    tg = np.linspace(xl[0], min(xl[1], np.pi - 0.02), 900)
    mus = fieldMus(p, 8)                    # [-mu_s, mu_s] 上的一族方向
    allv = []
    cmap = slope_field.palette(p.get("fieldColors", "yellow-blue"))
    for j, mu in enumerate(mus):
        fv = np.array([float(slopeField(t, sRefU(t, p), mu, p))
                       if abs(np.sin(t)) > 0.06 else np.nan for t in tg])
        b.plot(tg, fv, color=cmap(j / max(1, len(mus) - 1)),
               lw=1.6, label=(r"$\mu=%.2f$" % mu) if j in (0, len(mus) // 2,
                                                           len(mus) - 1) else None,
               zorder=3)
        allv.append(fv[np.isfinite(fv)])
    dref = np.array([float(dRefU(t, p)) if abs(np.sin(t)) > 0.06 else np.nan
                     for t in tg])
    b.plot(tg, dref, color="k", lw=2.2, label=r"$\Phi_2'(\theta)$", zorder=5)
    allv.append(dref[np.isfinite(dref)])
    vals = np.concatenate(allv)
    if not vals.size:
        vals = np.array([-1.0, 1.0])
    blo, bhi = float(vals.min()), float(vals.max())
    pad = 0.08 * max(bhi - blo, 1.0)
    blo, bhi = blo - pad, bhi + pad
    if tc is not None:
        b.axvline(tc, color=CROSS, ls=":", lw=1.3)
        b.text(tc, blo + 0.06 * (bhi - blo), r" $\theta_c$", color=CROSS,
               fontsize=9, va="bottom")
    if tf is not None and mp["theta_f_found"]:
        b.axvline(tf, color=PHI2, ls="--", lw=1.5)
        b.plot([tf], [float(dRefU(tf, p))], "o", ms=8, mfc="w", mec=PHI2,
               mew=2.0, zorder=8)
        b.annotate(r"$\theta_f$: tangency"
                   + ("\n$%.4f$" % tf), xy=(tf, float(dRefU(tf, p))),
                   xytext=(12, 22), textcoords="offset points", fontsize=8.6,
                   color=PHI2,
                   bbox=dict(fc="w", ec="none", alpha=0.88, pad=0.4),
                   arrowprops=dict(arrowstyle="->", color=PHI2, lw=1.0))
    b.set_xlim(*xl)
    b.set_ylim(blo, bhi)
    b.axhline(0, color="0.6", ls=":", lw=1.0)
    b.grid(alpha=0.3, ls=":", lw=0.7)
    b.set_xlabel(r"$\theta$  (rad)")
    b.set_ylabel(r"$\mathrm{d}\dot\theta^2/\mathrm{d}\theta$  (slope)")
    b.legend(fontsize=7.8, loc="lower left", framealpha=0.94, ncol=2)
    bt = (r"(b) $\theta_f$: $\mu_s$-branch $=\Phi_2'(\theta)$ "
          r"(field tangent to $\Phi_2$)"
          if mp["theta_f_found"] else
          r"(b) no tangency found in this parameter set")
    b.set_title(bt, fontsize=10.4)

    fig.tight_layout(rect=[0, 0.075, 1, 0.92])
    cax = fig.add_axes([0.36, 0.028, 0.30, 0.016])
    cb = mpl.colorbar.ColorbarBase(
        cax, cmap=cmap,
        norm=mpl.colors.Normalize(vmin=-p["muS"], vmax=p["muS"]),
        orientation="horizontal")
    cb.ax.set_title(r"fan colour / grey brightness = $\mu\in[-\mu_s,\mu_s]$ "
                    r"(selected palette and neutral grey; "
                    r"$\mu_s$ end is tangent to $\Phi_2$ at $\theta_f$)",
                    fontsize=7.8, pad=3)
    cb.ax.tick_params(labelsize=7.2)
    fig.set_dpi(SAVE_DPI)
    fig.canvas.draw()
    charts.add_field(a, p, mp, "energy")
    savefig(fig, outdir, "19_slope_field.png")


# ============================================================ 默认 w0 的智能选择
def w0ScanInfo(p):
    """一次 ODE 积分即可扫描整族 w0.

    solve() 中 q=lnK 与 yy 都与 w0/v0 无关, 且
      u = 2*kR*(C-yy)/K,  C = w0^2/(2*kR)
    =>  u(theta; w) = u(theta; w0) + (w^2 - w0^2)/K(theta).
    因此只需解一次 ODE 得到 (th, u0, K), 任意 w0 的 u 都是一次向量加法.
    返回每个 w0 在基础视窗内的交点数与交点位置.
    """
    th, u0, w, q, K = solve(p)
    xl0 = baseViewX(p)
    wmax = max(2.5 * W00, 2.0 * v0of(p) / max(p["l"], 1e-12),
               1.2 * float(p["w0"]))
    wg = np.linspace(0.0, wmax, W0_SCAN_N)
    counts, xs = [], []
    for wc in wg:
        uw = u0 + (wc ** 2 - float(p["w0"]) ** 2) / K
        cr = crossings(th, uw, p, *xl0)
        counts.append(len(cr))
        xs.append([c[0] for c in cr])
    return dict(w0_grid=wg, counts=np.array(counts), crossings=xs,
                th=th, u0=u0, K=K, xl0=xl0, wmax=float(wmax))


def longestW0Segment(wg, counts, target):
    """交点数恰为 target 的最长连续 w0 区间 [lo,hi]; 不存在返回 None."""
    best, start = None, None
    n = len(counts)
    for k in range(n):
        c = counts[k]
        if c == target and start is None:
            start = k
        if start is not None and (c != target or k == n - 1):
            end = k if (c == target and k == n - 1) else k - 1
            if end >= start and (best is None or
                                 wg[end] - wg[start] > best[1] - best[0]):
                best = (float(wg[start]), float(wg[end]))
            start = None
    return best


def autoW0(p):
    """未输入 w0 但输入了其它数值参数时的默认 w0.

    优先取 "Phi1 与 Phi2 有 2 个交点" 的最长 w0 区间中点; 无 2 交点区间则
    取 1 交点区间中点; 连 1 个交点都没有则回退原始默认值 W0_FALLBACK (=20).
    返回 (w0_used, meta, scan_info).
    """
    info = w0ScanInfo(p)
    wg, cnt = info["w0_grid"], info["counts"]
    seg2 = longestW0Segment(wg, cnt, 2)
    seg1 = longestW0Segment(wg, cnt, 1)
    seg, target = (seg2, 2) if seg2 is not None else (
        (seg1, 1) if seg1 is not None else (None, None))
    if seg is not None:
        used = 0.5 * (seg[0] + seg[1])
        mode = "auto"
    else:
        used = float(W0_FALLBACK)
        mode = "fallback"
    meta = dict(mode=mode, target_crossings=target,
                interval=[round(seg[0], 6), round(seg[1], 6)]
                if seg is not None else None,
                chosen=round(float(used), 6),
                scan_max=round(info["wmax"], 6), scan_n=W0_SCAN_N,
                fallback=float(W0_FALLBACK))
    return float(used), meta, info


# ============================================================ 图 20 交点随 w0 变化
def fig20(p, outdir, meta=None):
    """交点 theta_x 随 w0 的轨迹 (类比 fig08(b) 的 v0 版), 未输入 w0 时生成.

    (a) 若干条不同 w0 下的 Phi1 曲线与 Phi2 参考曲线, 交点用圆点标出;
    (b) 两条交点分支 theta_x(w0), 2 交点区间阴影 + 当前有效 w0 竖线.
    """
    mp = motionParts(p)
    th, u0, K = mp["th"], mp["u"], mp["K"]
    xl0, xl = baseViewX(p), viewX(p)
    wcur = float(p["w0"])
    wmax = (meta["scan_max"] if meta else
            max(2.5 * W00, 2.0 * v0of(p) / max(p["l"], 1e-12), 1.2 * wcur))
    wg = np.linspace(0.0, wmax, 360)
    br1 = np.full_like(wg, np.nan)
    br2 = np.full_like(wg, np.nan)
    for k, wc in enumerate(wg):
        uw = u0 + (wc ** 2 - wcur ** 2) / K
        cr = crossings(th, uw, p, *xl0)
        if len(cr) >= 1:
            br1[k] = cr[0][0]
        if len(cr) >= 2:
            br2[k] = cr[-1][0]
    ok = np.isfinite(br1) | np.isfinite(br2)
    if np.any(ok):
        ids = np.where(ok)[0]
        lo, hi = float(wg[ids[0]]), float(wg[ids[-1]])
        pad = 0.14 * max(hi - lo, 1.0)
        wlo, whi = max(0.0, lo - pad), hi + pad
    else:
        wlo, whi = 0.0, wmax

    fig, ax = plt.subplots(1, 2, figsize=(13.4, 5.4))
    fig.suptitle(
        r"Intersections $\Phi_1\cap\Phi_2$ vs. $w_0=\dot\theta_{t=0}$  "
        r"|  $v_0=%.3f$ m/s, $l=%.4f$ m, current $w_0=%.3f$"
        % (v0of(p), p["l"], wcur), fontsize=11.2)

    a = ax[0]
    style(a, r"$\dot\theta^2$")
    a.set_xlim(*xl)
    tv = np.linspace(xl[0], xl[1], 2400)
    r2 = refU(tv, p)
    r2 = np.where(np.isfinite(r2) & (np.abs(np.sin(tv)) >= 1e-3), r2, np.nan)
    a.plot(tv, r2, color=PHI2, ls="-.", lw=2.0,
           label=r"$\Phi_2$ (fixed)", zorder=4)
    wshow = np.linspace(wlo, whi, 5)
    fam = []
    for j, wc in enumerate(wshow):
        uw = u0 + (wc ** 2 - wcur ** 2) / K
        fam.append(clipView(th, uw, xl))
    a.set_ylim(*ylims_u(fam))
    for j, wc in enumerate(wshow):
        col = COLORS[j % len(COLORS)]
        uw = clipView(th, u0 + (wc ** 2 - wcur ** 2) / K, xl)
        a.plot(th, np.where(uw >= 0, uw, np.nan), color=col, lw=1.9,
               label=r"$w_0=%.2f$" % wc, zorder=3)
        cr = crossings(th, u0 + (wc ** 2 - wcur ** 2) / K, p, *xl0)
        if cr:
            a.plot([x for x, _ in cr], [y for _, y in cr], "o", ms=6.0,
                   mfc="w", mec=col, mew=1.8, linestyle="None", zorder=9)
    marks(a, p, *a.get_ylim())
    a.set_title(r"(a) family of $\Phi_1$ for five $w_0$, $\circ$ = intersection",
                fontsize=10.6)

    b = ax[1]
    b.plot(wg, br1, color=BLUE, lw=2.1,
           label=r"left branch $\theta_{\times,1}$")
    b.plot(wg, br2, color=PHI1P, lw=2.1,
           label=r"right branch $\theta_{\times,2}$")
    seg = meta["interval"] if meta else None
    if seg:
        b.axvspan(seg[0], seg[1], color=CROSS, alpha=0.10, lw=0,
                  label=r"$w_0$ range with 2 intersections")
        b.axvline(seg[0], color=CROSS, ls=":", lw=1.2)
        b.axvline(seg[1], color=CROSS, ls=":", lw=1.2)
    b.axvline(wcur, color="k", ls=":", lw=1.4)
    cr0 = crossings(th, u0, p, *xl0)
    if cr0:
        b.plot([wcur] * len(cr0), [x for x, _ in cr0], "o", ms=6.5,
               mfc="w", mec="k", mew=1.8, linestyle="None", zorder=8)
    b.set_xlim(wlo, whi)
    b.set_ylim(*xl)
    msg = ((r"2-intersection $w_0\in[%.3f,%.3f]$" % (seg[0], seg[1]))
           if seg else r"no 2-intersection interval found")
    b.text(0.02, 0.97, msg + "\n" + r"current $w_0=%.3f$" % wcur,
           transform=b.transAxes, ha="left", va="top", fontsize=8.0,
           color=CROSS, bbox=dict(fc="w", ec="none", alpha=0.85, pad=0.4))
    b.set_xlabel(r"$w_0$  (rad/s)")
    b.set_ylabel(r"$\theta_\times$  (rad)")
    b.grid(alpha=0.3, ls=":", lw=0.7)
    b.legend(fontsize=8.0, loc="lower right", framealpha=0.95)
    b.set_title(r"(b) intersection locus vs. $w_0$ (view-limited)",
                fontsize=10.6)

    fig.tight_layout(rect=[0, 0.115, 1, 0.92])
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=len(l), fontsize=8.1,
               frameon=False, bbox_to_anchor=(0.5, 0.012))
    savefig(fig, outdir, "20_crossings_w0.png")


# ============================================================ 主流程
OUT_ORDER = ["mu", "muS", "m", "l", "I", "kR", "omega2", "F0",
             "th0", "v0", "w0"]


def outName(overrides):
    """按实际输入的参数生成输出目录名; 未输入任何参数 -> sweep_default.

    顺序固定为 OUT_ORDER, 数值用 %.6g (20 -> '20', 1.0 -> '1').
    showNeg=True 时追加 'neg'. -o 显式指定时不调用本函数.
    """
    parts = ["%s_%s" % (k, "%.6g" % overrides[k])
             for k in OUT_ORDER if k in overrides]
    if overrides.get("atPi2"):
        parts.append("pi2")
    if overrides.get("startMode"):
        parts.append(overrides["startMode"])
    if overrides.get("colorPrime"):
        parts.append("primeColor")
    if overrides.get("fieldColors"):
        parts.append("colors_" + overrides["fieldColors"])
    return "sweep_" + "_".join(parts) if parts else "sweep_default"


def main():
    ap = argparse.ArgumentParser(
        description="生成扫描图集: 默认 [theta0,pi/2]; theta0>pi/2 -> [theta0,pi]; "
                   "--at-pi2 -> theta0=pi/2 且视窗 [pi/2-R,pi/2+R]")
    ap.add_argument("w0", nargs="?", type=float, default=None,
                    help=r"dot(theta)_{t=0} (省略则用默认 20 rad/s)")
    ap.add_argument("--w0", dest="w0_opt", type=float, default=None)
    for k in INPUT_KEYS:
        if k == "w0":
            continue
        ap.add_argument("--" + k, type=float, default=None,
                        help="覆盖默认参数 %s" % k)
    ap.add_argument("--omega2", type=float, default=None,
                    help=r"实测刚度比 kR/I (s^-2); 令 kR=omega2*I, 显式 --kR 优先")
    ap.add_argument("--at-pi2", action="store_true",
                    help="theta0 精确取 pi/2; 视窗以 pi/2 为中心, "
                         "半径 pi/2-theta_stop (= arctan(mu_m))")
    ap.add_argument("--show-neg", action="store_true", help=argparse.SUPPRESS)
    starts = ap.add_mutually_exclusive_group()
    starts.add_argument("--start-phi2", action="store_true", help="留空 w0 时从 Phi2 起步")
    starts.add_argument("--start-phi1-prime", action="store_true", help="留空 w0 时从 Phi1' 起步")
    ap.add_argument("--color-prime", action="store_true", help="基准图按相切的 μ 着色 Φ₁′")
    ap.add_argument("--field-colors", default=None,
                    help="色带：yellow-blue、blue-red、dark-light 或 Matplotlib 色带名")
    ap.add_argument("--preview", action="store_true", help="仅输出两张无斜率场的基准草图")
    ap.add_argument("-o", "--outdir", default=None, help="输出目录")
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
    if args.start_phi2 or args.start_phi1_prime:
        overrides["startMode"] = "phi2" if args.start_phi2 else "phi1prime"
        if "w0" in overrides:
            ap.error("从指定曲线起步时请留空 w0")
    if args.color_prime:
        overrides["colorPrime"] = True
    if args.field_colors:
        import slope_field
        try:
            slope_field.palette(args.field_colors)
        except KeyError:
            ap.error("未知色带: " + args.field_colors)
        overrides["fieldColors"] = args.field_colors

    # given = 本次显式输入的物理量. 有输入值的量不再画 "随其值变化" 的图;
    # 未输入的量 (含 w0) 一律照常出多曲线扫描图. omega2 等价于给定 kR.
    given = {k for k in INPUT_KEYS if k in overrides}
    if "omega2" in overrides:
        given.add("kR")
    if overrides.get("atPi2"):
        given.add("th0")          # 初始角被专门指定, 不再画 theta0 变化图

    p = P(**overrides)
    for key in INPUT_KEYS:
        if not np.isfinite(p[key]):
            ap.error(key + " 必须为有限数字")
    if min(p["l"], p["m"], p["I"], p["kR"]) <= 0 or p["muS"] < 0:
        ap.error("l、m、I、kR 必须为正，muS 必须非负")
    if overrides.get("atPi2"):
        p["th0"] = np.pi / 2      # 精确 pi/2 (浮点无法由十进制输入精确给出)
        p["centerView"] = True
        if "th0" in overrides:
            print("提示: --at-pi2 优先, 已忽略显式输入的 --th0")
    if centerView(p):
        print("提示: --at-pi2 -> theta0 = pi/2, 视窗 [pi/2-R, pi/2+R], "
              "R = %.6f rad" % viewRadius(p))
    if p["th0"] >= np.pi:
        print("提示: theta0 >= pi, 区间 [theta0, pi] 已退化; 建议 pi/2 < theta0 < pi")
    if extendedView(p):
        print("提示: theta0 > pi/2 -> 视窗切换为 [theta0, pi]")
    if v0of(p) <= 0:
        print("提示: v0 <= 0, 参考解退化为零线; 建议给定正的粉笔速度 (m/s)")

    # ---- 默认 w0 的智能选择 (规则见文档头) ----
    auto_trigger = ("w0" not in given) and (
        any(k in overrides for k in INPUT_KEYS if k != "w0")
        or "omega2" in overrides)
    w0_meta = None
    if "w0" not in given and p.get("startMode", "auto") == "auto":
        used, meta0, _ = autoW0(p)
        if auto_trigger:
            applied = used if meta0["mode"] == "auto" else float(W0_FALLBACK)
            p["w0"] = applied
            meta0["chosen"] = round(float(applied), 6)
            meta0["applied"] = True
            print("w0 auto-select: mode=%s, target=%s, interval=%s -> w0=%.5f"
                  % (meta0["mode"], meta0["target_crossings"],
                     meta0["interval"], applied))
        else:
            meta0["mode"] = "default"
            meta0["chosen"] = float(p["w0"])
            meta0["applied"] = False
        w0_meta = meta0

    outdir = args.outdir or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), outName(overrides))
    os.makedirs(outdir, exist_ok=True)

    import motion_plot as charts
    mp0 = motionParts(p)
    if args.preview:
        outputs = charts.export(p, mp0, outdir, preview=True)
        print("Preview ->", outdir)
        return

    # Use the selected starting mode throughout this run, including scan cases.
    plot_parameters = dict(p)
    if mp0["start_mode"] != "auto":
        p["startMode"] = mp0["start_mode"]
        w0_meta = None
    regular = mp0["start_mode"] == "auto"
    th, u, w = mp0["th"], mp0["u"], mp0["w"]
    xl = viewX(p)
    outputs = charts.export(p, mp0, outdir)
    expected = []
    scans = [("mu", "02_mu_m"), ("F0", "03_F0"), ("th0", "04_theta0"),
             ("w0", "09_w0")]
    if not regular:
        scans.append(("v0", "08_v0"))
    for key, stem in scans:
        expected.extend([stem + "_energy.png", stem + "_phase.png"])
        if key not in given and (regular or key != "w0"):
            outputs.extend(scan_groups([(key, scanVals(key, p))], p, outdir, stem))
    groups = [(k, scanVals(k, p)) for k in ("kR", "I") if k not in given]
    expected.extend(["05_kR_I_energy.png", "05_kR_I_phase.png"])
    if groups:
        outputs.extend(scan_groups(groups, p, outdir, "05_kR_I"))
    expected.extend(["06_summary.png", "07_difference.png", "20_crossings_w0.png"])
    ws, cr0 = [], []
    lo, hi, gmin, vstar, tstar = None, None, None, None, None
    if regular:
        if any(k not in given for k in ("mu", "F0", "th0", "w0")):
            fig06(p, outdir, given)
            outputs.append("06_summary.png")
        fig07(p, th, u, outdir, given)
        outputs.append("07_difference.png")
        expected.append("08_v0.png")
        if "v0" not in given:
            fig08(p, th, u, w, outdir)
            outputs.append("08_v0.png")
        if "w0" not in given:
            fig20(p, outdir, w0_meta)
            outputs.append("20_crossings_w0.png")
        ws = windows(th, u)
        lo, hi = main_window(th, u, p["th0"])
        cr0 = mp0["crossings"]
        gmin, vstar, tstar = gRange(th, u, p, xl)
    elif mp0["theta_plus_prime"] is not None:
        lo, hi = p["th0"], mp0["theta_plus_prime"]
        ws = [(lo, hi)]
    if mp0["start_mode"] != "phi1prime":
        fig19(p, outdir)
        outputs.append("19_slope_field.png")
    skipped = [name for name in expected if name not in outputs]
    # Remove only obsolete images explicitly recorded by the previous run.
    meta_path = os.path.join(outdir, "params.json")
    if os.path.isfile(meta_path):
        try:
            with open(meta_path, encoding="utf-8") as f:
                old = json.load(f).get("outputs", [])
        except (OSError, ValueError, AttributeError):
            old = []
        from re import fullmatch
        generated = (r"(?:01_baseline(?:_energy|_phase)?|"
                     r"02_mu_m(?:_energy|_phase)?|03_F0(?:_energy|_phase)?|"
                     r"04_theta0(?:_energy|_phase)?|05_kR_I(?:_energy|_phase)?|"
                     r"06_summary|07_difference|08_v0(?:_energy|_phase)?|"
                     r"09_w0(?:_energy|_phase)?|09_negative|19_slope_field|20_crossings_w0|"
                     r"zoom_(?:phi1|phi2|phi1_prime|theta_c|theta_f)_(?:energy|phase))\.png")
        for name in old if isinstance(old, list) else []:
            if (isinstance(name, str) and fullmatch(generated, name) and name not in outputs and name.endswith(".png")
                    and name == os.path.basename(name)):
                path = os.path.join(outdir, name)
                if os.path.isfile(path):
                    os.remove(path)
    info = dict(
        inputs=overrides,
        start_mode=mp0["start_mode"],
        initial_w0=mp0["initial_w0"],
        plot_parameters=plot_parameters,
        given_params=sorted(given),
        scan_rule=("given params -> no varying-value figure; "
                   "all others (including w0) get multi-curve scans"),
        skipped_scan_figures=skipped,
        effective_params={k: p[k] for k in
                          ["mu", "muS", "m", "l", "I", "kR", "F0",
                           "th0", "w0", "v0"]} | {"w0": mp0["initial_w0"]},
        w0_rule=("Phi2 / Phi1-prime start -> sqrt(Phi2(theta0)); otherwise "
                 "explicit w0 -> given; all defaults -> 20; other numeric "
                 "inputs without w0 -> midpoint of 2-intersection w0 interval "
                 "(else 1-intersection interval, else fallback 20)"),
        w0_selection=w0_meta,
        w0_crossings_figure=("20_crossings_w0.png" if "20_crossings_w0.png" in outputs
                             else None),
        mu_m=p["mu"], mu_s=p["muS"],
        phi1="u(theta) solved from (theta0,w0) with mu_m",
        phi2="(v0/l)^2*csc(theta)^2",
        phi1_prime="same ODE with mu_m, integrated from the release or initial point",
        theta_c=(round(mp0["theta_c"], 6) if mp0["theta_c"] is not None
                 else None),
        theta_f=(round(mp0["theta_f"], 6) if mp0["theta_f"] is not None
                 else None),
        theta_f_found=bool(mp0["theta_f_found"]),
        theta_c_found=bool(mp0["theta_c_found"]),
        theta_plus_prime=(round(mp0["theta_plus_prime"], 6)
                          if mp0["theta_plus_prime"] is not None else None),
        dot_theta_at_tf=(round(mp0["w_f"], 6) if mp0["w_f"] is not None
                         else None),
        slope_field_equation=("du/dtheta = -(2*I2/I1*u"
                              "+ 2*kR*(theta-theta_alpha)/I1)"),
        slope_field_mu_range=[-p["muS"], p["muS"]],
        slope_field_mu_note=("symmetric about 0; theta_f/tangency still uses "
                             "the +mu_s branch; Phi1/Phi1' still use mu_m"),
        slope_field_shape=("two opposite circular sectors (bowtie) per sample "
                           "point, common centre, equal radius, angle spanned "
                           "continuously by mu in [-mu_s,mu_s]"),
        slope_field_region="baseline and zooms: energy and both phase branches",
        slope_field_cmap=p.get("fieldColors", "yellow-blue"),
        slope_field_curve_coloring="smallest admissible tangent parameter",
        solid_segments=dict(zip(("phi1", "phi2", "phi1_prime"), tripletSegs(p, mp0))),
        slope_field_figures=[name for name in outputs if
                             name.startswith(("01_baseline_", "zoom_", "19_"))],
        scan_figures_have_slope_field=False,
        view_right_rule=("max(viewEnd, theta_plus_prime) + pad; "
                         "no truncation at the zero, y-axis never rescaled"),
        view_right_extended=bool(mp0["theta_plus_prime"] is not None
                                 and xl[1] > baseViewX(p)[1] + 1e-9),
        kR_over_I=p["kR"] / p["I"],
        omega2_default=OMEGA2_0,
        I_over_m_l2=p["I"] / (p["m"] * p["l"] ** 2),
        theta0_default_rule="theta_stop + 0.15*(pi/2 - theta_stop)",
        show_negative_branch=True,
        at_pi2=bool(centerView(p)),
        C=Cof(p) if regular else None, theta_stop=thstop(p), theta0=p["th0"],
        view_mode=viewMode(p),
        view_center=(round(np.pi / 2, 6) if centerView(p) else None),
        view_radius=(round(float(viewRadius(p)), 6) if centerView(p) else None),
        view_window=[round(x, 6) for x in xl],
        view_end=round(float(viewEnd(p)), 6),
        view_end_label=viewEndTxt(p),
        view_end_rule=("atPi2 -> view [pi/2-R,pi/2+R], R=pi/2-theta_stop"
                       if centerView(p) else
                       "theta0>pi/2 -> view [theta0,pi]; "
                       "otherwise [theta0,pi/2]"),
        v0_m_per_s=v0of(p),
        v0_scan_m_per_s=([round(v, 4) for v in scanVals("v0", p)]
                         if "v0" not in given else []),
        v0_critical_m_per_s=round(vstar, 6) if regular else None,
        v0_min_in_view_m_per_s=round(gmin, 6) if regular else None,
        theta_at_critical=round(tstar, 6) if regular else None,
        crossings_baseline=[[round(x, 5), round(y, 5)] for x, y in cr0],
        ref_u="(v0/l)^2*csc(theta)^2",
        scans={k: [float("%.6g" % v) for v in scanVals(k, p)]
               for k in ["mu", "F0", "th0", "kR", "I", "v0", "w0"]
               if k not in given and (regular or k != "w0")},
        physical_window=[round(lo, 4), round(hi, 4)] if lo is not None else None,
        all_windows=[[round(a, 4), round(b, 4)] for a, b in ws],
        outputs=outputs)
    with open(os.path.join(outdir, "params.json"), "w") as f:
        json.dump(info, f, indent=2, ensure_ascii=False)

    print("inputs:", overrides if overrides else "(all defaults)")
    print("given -> skipped varying-value figures:",
          skipped if skipped else "(none)")
    print("kR/I = %.1f s^-2 (kR = %.6g, I = %.6g) ; I/(m*l^2) = %.4f"
          % (p["kR"]/p["I"], p["kR"], p["I"],
             p["I"]/(p["m"]*p["l"]**2)))
    print("theta_stop = %.5f, theta0 = %.5f, view = [%.4f, %.4f]"
          % (thstop(p), p["th0"], xl[0], xl[1]))
    print("initial speed = %.6f rad/s, start mode = %s"
          % (mp0["initial_w0"], mp0["start_mode"]))
    print("intersections in view = %d" % len(cr0))
    print("mu_m=%.2f, mu_s=%.2f (slope-field mu in [-mu_s,mu_s]) ; "
          "theta_c=%s, theta_f=%s (tangency=%s), "
          "theta_+'=%s, dot(theta)|_tf=%s"
          % (p["mu"], p["muS"],
             "%.5f" % mp0["theta_c"] if mp0["theta_c"] is not None else "n/a",
             "%.5f" % mp0["theta_f"] if mp0["theta_f"] is not None else "n/a",
             mp0["theta_f_found"],
             "%.5f" % mp0["theta_plus_prime"]
             if mp0["theta_plus_prime"] is not None else "n/a",
             "%.4f" % mp0["w_f"] if mp0["w_f"] is not None else "n/a"))
    print("%d figures + params.json  ->  %s" % (len(outputs), outdir))


if __name__ == "__main__":
    import sys
    sys.modules.setdefault("theta_sweep", sys.modules[__name__])
    main()
