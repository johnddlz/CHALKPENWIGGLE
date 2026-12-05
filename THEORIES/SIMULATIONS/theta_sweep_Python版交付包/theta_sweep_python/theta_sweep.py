#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
theta_sweep.py -- 运行时输入任意参数, 自动生成聚焦 [theta0, pi/2] 的扫描图集.
                 若显式输入 theta0 > pi/2, 则自动改为聚焦 [theta0, pi].
                 --at-pi2 时 theta0 精确取 pi/2, 视窗改为以 pi/2 为中心、
                 半径 R = pi/2 - theta_stop 的 [theta_stop, pi - theta_stop].

运动曲线与斜率场 (baseline 与 scan 图统一采用):
  Phi1   : 以 mu_m (动摩擦系数 = 输入 mu) 直接解出的 u=dot(theta)^2(theta);
  Phi2   : 参考曲线 u_ref = (v0/l)^2 csc^2(theta);
  theta_c: Phi1 与 Phi2 在 theta0 右侧的第一个交点;
  斜率场 : du/dtheta = -(2*I2/I1*u + 2*kR*(theta-theta_alpha)/I1),
           绘制时 mu 取 [-mu_s, mu_s] (以 0 为中心对称); mu_s 为静摩擦系数
           (默认 0.6, 可 --muS 输入); theta_f 仍由 mu=+mu_s 支相切条件定义;
  theta_f: mu_s 支斜率场与 Phi2 相切处, 即 F(theta,Phi2(theta);mu_s)=Phi2'(theta)
           在 theta_c 右侧的第一个根;  dot(theta)|_{t_f} = sqrt(Phi2(theta_f));
  Phi1'  : 以 (theta_f, Phi2(theta_f)) 为初值、仍用 mu_m 积分同一 ODE 的曲线;
  theta_+': Phi1' 在 theta_f 右侧的第一个零点.
  实线/虚线: Phi1 在 [theta0,theta_c] 实线, Phi2 在 [theta_c,theta_f] 实线,
             Phi1' 在 [theta_f,theta_+'] 实线; 三条曲线的其余部分一律虚线.
  baseline 图额外叠加斜率场: 在 theta0 右侧的整个 (theta,u) 平面上按像素等距
  网格铺满"对称双圆扇形" (蝴蝶结). 每个扇形以该点为圆心、固定半径, 由
  mu in [-mu_s,mu_s] 连续扫出的方向角区间构成两个对顶的圆扇形瓣 (画出来是
  两个), 沿角度按该处斜率 (= mu 的单调函数) 连续渐变着色. 只有 Phi2 实线段
  [theta_c,theta_f] 上的扇形彩色 (全程饱和 蓝->紫->红, 中段在白底上仍清晰),
  其余一律灰色明度渐变. 高亮段彩色扇形的直径/间距按该段屏幕像素长度自适应,
  相邻扇形恰好可分辨、互不重叠; 每点另铺深色整体扇形填住细分楔形间的缝,
  保证形状连续; 各扇形下方各垫一小段白底, 扇形之间保留 Phi2 品红实线分隔.
  仅在 theta_f 画一条 mu=+mu_s 方向的相切短线 (该处恰与 Phi2 相切), 加粗 +
  白描边置于最上层, 长度取扇形半径的一半以免压住扇形.
  另出 19_slope_field.png 专门说明.
  scan 各参数变化图不画斜率场, 只画按上述实虚线规则的 Phi1 / Phi2 / Phi1'.
  右边界 = max(viewEnd, theta_+') + 余量 (不在零点处刚好截断, 纵轴不因 csc^2 放缩).

方程 (C 由输入 w0 = dot(theta)_{t=0} 决定, C = w0^2/(2 k_R)):

  dot(theta)^2 = 2 k_R / K(theta) * ( C - Int_{theta0}^{theta} K/I1 (beta-theta_alpha) d beta )
  K(theta)     = exp( Int_{theta0}^{theta} 2 I2/I1 d gamma )      <- 积分因子 (唯一定义)
  I1 = I - r_mu m l^2 cos(theta),   I2 = r_mu m l^2 sin(theta)
  theta_alpha  = r_mu F0 l / k_R + theta0,   r_mu = mu_m sin(theta) - cos(theta)
  theta_stop   = pi/2 - arctan(mu_m)                              <- 自锁角, r_mu=0

参考解 (与原方程并列绘制, 另出一张差值图):

  dot(theta)^2_ref = (v0/l)^2 csc^2(theta)   <- v0: 粉笔与黑板相对速度 (m/s)

本版取消 f1 诊断图: 原 10_f1_baseline.png 与 11..18 共 9 张 f1 分图不再生成,
也不再输出任何 f1 元数据. (独立脚本 theta_f2.m 画的是 f2=2k_R/K, 与本项无关.)

主要展示区间: [theta0, pi/2] (左右各留 0.05 rad 余量); 显式输入 theta0 > pi/2
时自动切换为 [theta0, pi], 其余规则与全部默认值保持不变. 默认段内 sin(theta)~1,
参考解没有极点; 扩展段内 csc^2(theta) 在 theta=pi 发散, 故参考曲线与差值曲线
都按"不拉伸坐标轴"原则只画落在方框内的段. 横纵轴都只按这一段定标.
叠加参考解时不改动坐标轴上下限, 只画落在方框内的那一段, 并标出交点 (若存在).
dot(theta) 只画正支; 用 --show-neg 额外生成 09_negative.png 展示负支/闭合轨道.

参数输入: 所有物理量都可从命令行覆盖; 未给出的用默认值. 扫描图围绕
"当前有效值" 取一族参数 (有输入则围绕输入值, 否则围绕默认值).
扫描图规则: 本次显式输入的物理量不再生成 "随其值变化" 的多曲线图;
所有未输入的量 (包括 w0) 一律照常出多曲线扫描图 (横轴仍为 theta, 不是参数值).
实测约束 kR/I ~ 5500 s^-2: 用 --omega2 直接给出 kR/I, 程序令
kR = omega2 * I (显式 --kR 优先); 未给 --omega2 时 kR 取默认值.

默认 w0 的智能选择 (u 对 w0^2 仿射, 故一次 ODE 积分即可扫描整族 w0):
  (1) 显式输入 w0 -> 用输入值;
  (2) 未输入任何数值参数 (全默认), 或只给 --at-pi2 / --show-neg 等开关
      -> 用默认 w0 = 20 (原始默认值), 不做智能选择;
  (3) 输入了其它数值参数但未输入 w0 -> 对当前 (输入的或默认的) v0 与 l,
      扫描 w0 求使 Phi1 与 Phi2 有 2 个交点的 w0 区间, 取其中点作为默认
      w0 带入 baseline 及后续所有图的计算与绘制; 若无 2 交点区间则取
      1 交点区间中点; 连 1 个交点都没有则仍用原始默认值 20.
  另出 20_crossings_w0.png 展示交点 theta_x 随 w0 的变化 (未输入 w0 时生成).

默认参数 (一组自洽的粉笔尺度; 想整体换初值只改 DEFAULTS 上面那组常量):
  m=0.01 kg, l=0.05 m, I=m*l^2/3=8.3333e-6 kg*m^2,
  kR=5500*I=0.045833 N*m, F0=0.25 N, w0=20 rad/s, v0=0.95 m/s,
  mu_m=0.4 (动摩擦), mu_s=0.6 (静摩擦)
  theta0 = theta_stop + 0.15*(pi/2-theta_stop) = 1.247366 rad
  F0 / v0 / theta0 三者配套, 使默认视窗内 Phi1 与 Phi2 恰有 2 个交点
  (theta_c=1.2529 > theta0, theta_f=1.2829, theta_+'=1.5416).

用法:
  python3 theta_sweep.py                          # 全部默认 -> sweep_default/
  python3 theta_sweep.py 20                      # 只给 w0 -> sweep_w0_20/
  python3 theta_sweep.py --mu 0.55 --omega2 6000 # -> sweep_mu_0.55_omega2_6000/
  python3 theta_sweep.py --I 1e-5 --omega2 5500  # 改 I 但保持实测刚度比
  python3 theta_sweep.py --v0 0.9                # 视窗内出现 2 个交点
  python3 theta_sweep.py --th0 2.2               # theta0>pi/2 -> 视窗 [theta0, pi]
  python3 theta_sweep.py --at-pi2                # theta0 精确 = pi/2 -> 中心视窗
  python3 theta_sweep.py --at-pi2 --mu 0.55       # 半径随 mu_m 变 (R = arctan(mu_m))
  python3 theta_sweep.py --muS 0.75              # 静摩擦系数 (影响斜率场/theta_f)
  python3 theta_sweep.py --show-neg              # 额外出负支专用图
  python3 theta_sweep.py 20 -o mydir             # 显式指定输出目录

输出目录: 按实际输入的参数自动命名 sweep_<key>_<val>_..., 未输入任何参数时为
          sweep_default/; -o 显式指定时优先. 目录位于脚本所在目录.
输出: <outdir>/01_baseline.png ... 08_v0.png, 09_w0.png,
      19_slope_field.png, 20_crossings_w0.png (+ 09_negative.png), params.json
  19_slope_field.png 为斜率场专用说明图 (扇形 + 相切条件诊断), 不属于 scan 图.
  20_crossings_w0.png 为交点 theta_x 随 w0 变化的轨迹图, 只在未输入 w0 时生成.
  09_w0.png 为 dot(theta)^2 / dot(theta) 随初始角速度 w0 变化的 5 条曲线图,
  只在未输入 w0 时生成; 09_negative.png 是 --show-neg 时的可选负支专用图.
  f1 的 10..18 号图已取消, 编号缺号不重排.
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
FIELD_MU_LO = -1.0       # 斜率场 mu 下限 = FIELD_MU_LO * mu_s (以 0 为中心对称)
FIELD_MU_HI = 1.0        # 斜率场 mu 上限 = FIELD_MU_HI * mu_s
FIELD_NMU = 32           # mu in [-mu_s,mu_s] 的连续细分段数 (扇形沿角度连续)
FIELD_LEN_PX = 40.0      # 全平面灰色圆扇形直径 (显示像素); 半径 R = L/2
FIELD_GRID_PX = 92.0     # 全平面斜率场网格的像素间距
FIELD_HL_LEN_MAX_PX = 34.0   # 曲线上彩色扇形直径上限 (显示像素)
FIELD_HL_LEN_MIN_PX = 10.0   # 曲线上彩色扇形直径下限
FIELD_HL_SEG_FRAC = 0.47     # 直径 <= 高亮段屏幕像素长度 * 该系数
FIELD_HL_GAP = 1.20          # 相邻彩色扇形中心距 / 直径 (恰好可分辨、互不重叠)
FIELD_HL_NMU = 6         # 高亮段彩色扇形楔形数 (少: 每段弧宽 >1px, 避免亚像素碎片)
FIELD_HL_BASE = "#452050"  # 高亮段整体底衬扇形色 (与渐变中段协调, 填缝不突兀)
W0_SCAN_N = 801              # 智能 w0 扫描的采样点数
W0_FALLBACK = W00            # 智能 w0 无交点时的兜底 (原始默认值 20)
FIELD_ARC_K = 8          # 每个楔形圆弧上的采样点数 (保证是真正的圆扇形)
# 彩色扇形用"全程高饱和"的 蓝 -> 紫 -> 红 渐变. 不用 coolwarm: 它的中点接近
# 纯白, 在白色画布上几乎不可见, 会把本就很窄的 mu 扇形割裂成断续的细针,
# 使"哪个扇形对应什么颜色"无法分辨.
from matplotlib.colors import LinearSegmentedColormap as _LSC
FIELD_CMAP_OBJ = _LSC.from_list(
    "fieldMu",
    [(0.13, 0.36, 0.88), (0.60, 0.22, 0.72), (0.90, 0.17, 0.14)], N=256)
FIELD_CMAP = "fieldMu (saturated blue->purple->red)"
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


def findThetaF(p, tc):
    """theta_c 右侧第一个相切点; 找不到返回 None (调用方做降级)."""
    from scipy.optimize import brentq
    grid = np.linspace(tc + 1e-4, np.pi - 0.02, 2400)
    vals = np.array([tangencyResidual(x, p) for x in grid])
    for i in range(len(grid) - 1):
        if (np.isfinite(vals[i]) and np.isfinite(vals[i + 1])
                and vals[i] * vals[i + 1] < 0):
            return float(brentq(lambda x: tangencyResidual(x, p),
                                grid[i], grid[i + 1], xtol=1e-12))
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
    key = tuple(float(p[k]) for k in _MKEYS) + (bool(centerView(p)),)
    if key in _MCACHE:
        return _MCACHE[key]
    th, u, w, q, K = solve(p)
    xl0 = baseViewX(p)
    cr = crossings(th, u, p, *xl0)
    tc = cr[0][0] if cr else None
    uc = cr[0][1] if cr else None
    tf, uf, wf, tf_found = None, None, None, False
    tpp = None
    u1p = np.full(th.shape, np.nan)
    if tc is not None:
        tf = findThetaF(p, tc)
        tf_found = tf is not None
        t_init = tf if tf is not None else tc   # 无相切点 -> 从 theta_c 起
        uf = sRefU(t_init, p)
        wf = float(np.sqrt(max(uf, 0.0)))
        u1p = integrateFrom(p, t_init, uf, th)
        tpp = firstZeroRight(th, u1p, t_init)
        tf = t_init                             # 降级时 theta_f = theta_c
    w1p = np.where(np.isfinite(u1p) & (u1p >= 0),
                   np.sqrt(np.maximum(u1p, 0.0)), np.nan)
    mp = dict(th=th, u=u, w=w, q=q, K=K,
              crossings=cr, theta_c=tc, u_c=uc,
              theta_f=tf, u_f=uf, w_f=wf, theta_f_found=tf_found,
              theta_c_found=tc is not None,
              u1p=u1p, w1p=w1p, theta_plus_prime=tpp,
              base_view=xl0)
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
        return
    th = np.asarray(th, dtype=float)
    if lo is None or hi is None or hi < lo:
        lo = hi = float(th[0]) - 1.0
    i0 = int(np.clip(np.searchsorted(th, lo), 0, len(th) - 1))
    i1 = int(np.clip(np.searchsorted(th, hi), 0, len(th) - 1))
    if i1 < i0:
        i0, i1 = i1, i0
    for sl in (slice(0, i0 + 1), slice(i1, None)):
        ax.plot(th[sl], np.where(ok[sl], y[sl], np.nan),
                color=color, ls="--", lw=0.85 * lw, alpha=dash_alpha,
                zorder=zorder - 0.5)
    ax.plot(th[i0:i1 + 1],
            np.where(ok[i0:i1 + 1], y[i0:i1 + 1], np.nan),
            color=color, ls="-", lw=lw, alpha=solid_alpha,
            label=label, zorder=zorder)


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
    return c1, c2, c1p


def tripletSegs(p, mp):
    """三条曲线各自的实线区间: [theta0,theta_c], [theta_c,theta_f],
    [theta_f,theta_+'] (None 表示无交点/无相切点, 全部虚线)."""
    tc, tf, tpp = mp["theta_c"], mp["theta_f"], mp["theta_plus_prime"]
    return [(p["th0"], tc), (tc, tf), (tf, tpp)]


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


def fieldMus(p, n=FIELD_NMU):
    """斜率场绘制用的 mu 网格: [-mu_s, mu_s] 上 n+1 个连续取值."""
    return np.linspace(FIELD_MU_LO * p["muS"], FIELD_MU_HI * p["muS"], n + 1)


def slopeBounds(p, mp, xl, ylim=None):
    """配色归一化用的斜率范围: 覆盖整个显示平面与 mu in [-mu_s,mu_s].

    扇形内每个角度方向对应一个 mu (斜率是 mu 的单调函数), 用全局范围着色,
    因此不同点、同一扇形内不同方向的颜色/明度都各不相同且连续.
    """
    mus = fieldMus(p, 10)
    if ylim is None:
        ylim = (-100.0, 600.0)
    xs = np.linspace(max(xl[0], 0.05), min(xl[1], np.pi - 0.02), 16)
    us = np.linspace(ylim[0], ylim[1], 9)
    vals = []
    for x in xs:
        if abs(np.sin(x)) < 0.06:
            continue
        for u in us:
            for mu in mus:
                v = float(slopeField(x, u, mu, p))
                if np.isfinite(v):
                    vals.append(v)
    if not vals:
        return -1.0, 1.0
    lo, hi = float(min(vals)), float(max(vals))
    d = hi - lo if hi > lo else 1.0
    return lo - 0.04 * d, hi + 0.04 * d


def fanColor(zmu, gray=False):
    """mu 在 [-mu_s,mu_s] 内的归一化位置 -> 颜色/明度.

    因 F(theta,u;mu) 对 mu 单调, 这等价于"在 mu 族内按斜率渐变着色": 扇形内
    每个角度方向 (一个 mu 值) 颜色/明度各不相同, 且沿角度连续渐变; 两个对顶
    瓣取同一 zmu, 故关于圆心对称. 彩色: 全程高饱和 蓝(-mu_s) -> 紫(0)
    -> 红(+mu_s), 中点在白底上依然清晰可见; 灰色: 明度 0.24 -> 0.86.
    """
    z = float(np.clip(zmu, 0.0, 1.0))
    if gray:
        g = 0.24 + 0.62 * z
        return (g, g, g)
    return FIELD_CMAP_OBJ(z)


def fanWedge(X, Y, R, a, b, K=FIELD_ARC_K):
    """以 (X,Y) 为圆心、半径 R、圆心角 [a,b] 的真圆扇形 (显示像素坐标).

    返回 [圆心, 圆弧采样点..., 圆心] 的闭合多边形顶点; 圆弧边保证是圆扇形.
    """
    t = np.linspace(a, b, K)
    arc = np.column_stack([X + R * np.cos(t), Y + R * np.sin(t)])
    return np.vstack([[X, Y], arc, [X, Y]])


def drawSlopeField(ax, fig, p, mp, nmu=FIELD_NMU,
                   L=FIELD_LEN_PX, show_short=True):
    """theta0 右侧整个平面上的"对称双圆扇形"斜率场.

    每个采样点以自身为圆心、固定半径 R, 把 mu in [-mu_s,mu_s] 连续扫出的屏幕
    方向角区间 [phi(-mu_s), phi(+mu_s)] 细分成 nmu 个首尾相接的楔形, 沿角度按
    该处斜率 (= mu 的单调函数) 连续着色; 再画一个整体旋转 180 度的对顶瓣,
    合起来就是关于圆心中心对称的"蝴蝶结"圆扇形 (画出来是两个扇形, 像不同
    颜色的偏振光在不同方向上). 两瓣半径处处等长, 圆弧边是真正的圆扇形.

    (1) baseline (a) 面板整个 theta > theta0 的显示平面按像素等距网格铺满灰色
        明度渐变扇形 (直径 FIELD_LEN_PX);
    (2) Phi2 实线段 [theta_c,theta_f] 上另铺一排彩色扇形: 直径与间距按该段
        在屏幕上的像素长度自适应 (直径 = min(上限, 段长*系数), 中心距 =
        FIELD_HL_GAP*直径), 因此相邻扇形恰好可分辨、互不重叠, 且各自的颜色
        (由该点在 mu 族中的位置决定) 能逐一对应. 高亮段用较少的楔形数
        (FIELD_HL_NMU) 并先铺一个覆盖整个 mu 方向角区间的深色底衬扇形,
        防止窄扇形被切成亚像素细针后断裂; 彩色改用全程饱和的蓝->紫->红,
        使每个角度方向的颜色在白底上都清晰可辨;
    (3) 高亮段只画彩色扇形, 不再逐点叠短线 (避免与扇形混淆); 仅 theta_f
        处的相切短线特别加粗画在最上层 (zorder 高于曲线/扇形/交点圆),
        保证颜色显示在曲线上层;
    (4) theta_f 处该方向恰为 mu_s 支场方向 (F(theta_f;mu_s)=Phi2'(theta_f)),
        那条相切短线单独加粗/白描边并置于最上层, 长度取扇形半径的一半,
        醒目又不会压住彩色扇形; 其余各点不再逐点叠短线.
    scan 各参数变化图不调用本函数.
    """
    from matplotlib.collections import PolyCollection
    from matplotlib.transforms import IdentityTransform
    from matplotlib.lines import Line2D

    # 扇形/短线一律用显示坐标(像素)绘制; canvas dpi 必须与 savefig 一致,
    # 否则 transData.transform 得到的像素坐标在保存时会被整体缩放而错位.
    fig.set_dpi(SAVE_DPI)
    fig.canvas.draw()
    box = ax.get_window_extent()
    Wpx, Hpx = box.width, box.height
    xlo, xhi = ax.get_xlim()
    ylo, yhi = ax.get_ylim()
    lo, hi = slopeBounds(p, mp, [xlo, xhi], (ylo, yhi))
    if Wpx <= 0 or Hpx <= 0:
        return lo, hi
    ratio = (Hpx / (yhi - ylo)) / (Wpx / (xhi - xlo))   # (px/u)/(px/rad)
    trans = ax.transData
    ident = IdentityTransform()
    tc, tf = mp["theta_c"], mp["theta_f"]
    R = 0.5 * L
    mus = fieldMus(p, nmu)
    zmu = ((mus + p["muS"]) / (2.0 * p["muS"]) if p["muS"] > 0
           else np.linspace(0.0, 1.0, nmu + 1))
    # 高亮段单独用较少的楔形数: 该处 mu 族在屏幕上只张开约 10~16 度, 若仍用
    # FIELD_NMU=32 段, 每段不足 0.5 度, 在 Rhl 尺度下是亚像素, 会碎成断续细针.
    mus_hl = fieldMus(p, FIELD_HL_NMU)
    zmu_hl = ((mus_hl + p["muS"]) / (2.0 * p["muS"]) if p["muS"] > 0
              else np.linspace(0.0, 1.0, FIELD_HL_NMU + 1))

    def add_fans(points, colored, zorder, alpha, R,
                 mus_use=None, zmu_use=None, whole=False, whole_color=None):
        """批量画双瓣圆扇形.

        whole=False: 相邻 mu 段楔形首尾相接, 沿角度按 mu 连续渐变着色;
        whole=True : 只画一个覆盖整个 mu 方向角区间的底衬扇形 (填缝), 保证
                     窄扇形在亚像素楔形之间也不断裂、轮廓完整.
        """
        mu_ = mus if mus_use is None else mus_use
        zm_ = zmu if zmu_use is None else zmu_use
        nseg = len(mu_) - 1
        verts, cols = [], []
        for (x, u) in points:
            if abs(np.sin(x)) < 0.02:
                continue
            X, Y = trans.transform((x, u))
            sl = np.array([float(slopeField(x, u, mu, p)) for mu in mu_])
            ph = np.arctan(sl * ratio)
            if whole:
                a, b = float(ph.min()), float(ph.max())
                if b - a < 1e-4:
                    continue
                verts.append(fanWedge(X, Y, R, a, b))
                verts.append(fanWedge(X, Y, R, a + np.pi, b + np.pi))
                cols += [whole_color, whole_color]
                continue
            for j in range(nseg):
                a, b = ph[j], ph[j + 1]
                if b < a:
                    a, b = b, a
                if b - a < 1e-4:
                    continue
                col = fanColor(0.5 * (zm_[j] + zm_[j + 1]),
                               gray=not colored)
                verts.append(fanWedge(X, Y, R, a, b))              # 瓣 1
                verts.append(fanWedge(X, Y, R, a + np.pi, b + np.pi))  # 对顶瓣 2
                cols.append(col)
                cols.append(col)
        if not verts:
            return
        pc = PolyCollection(verts, facecolors=cols, edgecolors="none",
                            zorder=zorder, alpha=alpha, transform=ident,
                            clip_on=True)
        ax.add_collection(pc)

    # (1) 整个 theta0 右侧平面: 灰色明度渐变双扇形
    dx = FIELD_GRID_PX * (xhi - xlo) / Wpx
    dy = FIELD_GRID_PX * (yhi - ylo) / Hpx
    gx = np.arange(max(xlo, p["th0"]) + 0.45 * dx, xhi, dx)
    gy = np.arange(ylo + 0.55 * dy, yhi, dy)
    grid_pts = [(float(x), float(u)) for x in gx for u in gy]
    add_fans(grid_pts, colored=False, zorder=1.2, alpha=0.82, R=R)

    # (2) Phi2 实线段 [theta_c,theta_f]: 彩色双扇形, 尺寸/间距按该段在屏幕
    #     上的像素长度自适应 -> 相邻扇形恰好可分辨、互不重叠.
    hl_pts = []
    Rhl = 0.5 * FIELD_HL_LEN_MIN_PX
    if tc is not None and tf is not None and tf > tc:
        seg_px = (tf - tc) * Wpx / (xhi - xlo)
        Lhl = float(np.clip(FIELD_HL_SEG_FRAC * seg_px,
                            FIELD_HL_LEN_MIN_PX, FIELD_HL_LEN_MAX_PX))
        Rhl = 0.5 * Lhl
        step_px = FIELD_HL_GAP * Lhl
        dx = step_px * (xhi - xlo) / Wpx
        xs = np.arange(tc + 0.5 * dx, tf + 1e-12, dx)
        if len(xs) == 0:
            xs = np.array([0.5 * (tc + tf)])
        for x in xs:
            u = sRefU(float(x), p)
            if np.isfinite(u) and ylo <= u <= yhi:
                hl_pts.append((float(x), float(u)))
        # 每个彩色扇形正下方各铺一小段白底衬 (长度略小于扇形直径): 扇形
        # 之间保留 Phi2 品红实线作为分隔, 既让每个扇形颜色纯净、彼此恰好
        # 可分辨, 又使实线分段本身保持可见 ("实线上彩色绘出").
        hp = 0.42 * Lhl * (xhi - xlo) / Wpx
        for (hx, _hu) in hl_pts:
            xx = np.linspace(hx - hp, hx + hp, 12)
            uu = np.array([sRefU(float(v), p) for v in xx])
            ax.plot(xx, uu, color="w", lw=2.8, zorder=3.3,
                    solid_capstyle="round", clip_on=True)
        # 深色整体底衬扇形: 填住窄扇形细分后楔形之间的亚像素缝, 保证每个
        # 扇形都呈现为连续完整的双圆扇形轮廓 (而不是断续的彩色细针).
        add_fans(hl_pts, colored=False, zorder=3.5, alpha=0.92, R=Rhl,
                 mus_use=mus_hl, whole=True, whole_color=FIELD_HL_BASE)
        # 彩色扇形画在曲线/底衬之上, 每点按 mu 族位置渐变着色; 中心距 =
        # FIELD_HL_GAP*直径, 相邻扇形恰好可分辨、互不重叠.
        add_fans(hl_pts, colored=True, zorder=3.6, alpha=1.0, R=Rhl,
                 mus_use=mus_hl, zmu_use=zmu_hl)

        # (3) 只在 theta_f 画一条"相切短线": mu_s 支与 Phi2 相切
        #     (F=Phi2'), 取 mu 族中该方向对应的颜色 (红端), 加粗 + 白描边
        #     并置于最上层 (zorder 高于曲线 / 扇形 / 交点圆 / 标注), 保证
        #     颜色显示在曲线上层. 长度约为扇形半径的一半, 醒目但不压住扇形;
        #     其余各点只画彩色扇形, 不逐点叠短线, 避免混淆而无法逐一分辨.
        if show_short:
            if (mp.get("theta_f_found") and tf >= xlo and tf <= xhi):
                x, u = tf, sRefU(tf, p)
                if np.isfinite(u):
                    X, Y = trans.transform((x, u))
                    phi = np.arctan(float(dRefU(x, p)) * ratio)
                    col = fanColor(1.0)      # mu_s 端 = 相切方向的颜色 (红端)
                    rr = 0.45 * Rhl          # 约为扇形半径的一半: 够醒目但不压住扇形
                    ex, ey = rr * np.cos(phi), rr * np.sin(phi)
                    ax.add_line(Line2D(
                        [X - ex, X + ex], [Y - ey, Y + ey], transform=ident,
                        color="w", lw=3.4, solid_capstyle="round",
                        zorder=12, clip_on=True))
                    ax.add_line(Line2D(
                        [X - ex, X + ex], [Y - ey, Y + ey], transform=ident,
                        color=col, lw=2.2, solid_capstyle="round",
                        zorder=13, clip_on=True))
    return lo, hi

# ============================================================ 参考解与差值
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
    if len(i) == 0:
        return []
    f = -d1[i] / (d2[i] - d1[i])
    tc = th[i] + f * (th[i + 1] - th[i])
    uc = u[i] + f * (u[i + 1] - u[i])
    return [(float(a), float(b)) for a, b in zip(tc, uc)]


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
def fig01(p, th, u, w, outdir):
    """baseline: Phi1/Phi2/Phi1' 按实虚线规则 + Phi2 上的 mu 族斜率场."""
    mp = motionParts(p)
    xl = viewX(p)
    u1, u2, u1p = tripletCurves(p, mp, th, "u")
    w1, w2, w1p = tripletCurves(p, mp, th, "w")
    uv = [clipView(th, x, xl) for x in (u1, u2, u1p)]
    wv = [clipView(th, x, xl) for x in (w1, w2, w1p)]
    segs = tripletSegs(p, mp)
    cr = mp["crossings"]
    tc, tf, tpp = mp["theta_c"], mp["theta_f"], mp["theta_plus_prime"]

    fig, ax = plt.subplots(1, 2, figsize=(14.6, 6.0))
    fig.suptitle(
        r"Baseline (view %s): $\Phi_1,\Phi_2,\Phi_1'$ + "
        r"$\mu\in[-\mu_s,\mu_s]$ slope field" % viewLabel(p)
        + r"   |   $\mu_m=%.2f$, $\mu_s=%.2f$, $\dot\theta_{t=0}=%.2f$"
        % (p["mu"], p["muS"], p["w0"]), fontsize=11.4)

    a = ax[0]
    style(a, r"$\dot\theta^2$")
    a.set_xlim(*xl)
    a.set_ylim(*ylims_motion(uv[0], uv[2], "u"))
    drawTriplet(a, th, uv, segs, [PHI1, PHI2, PHI1P],
                labels=[r"$\Phi_1$ (solid on $[\theta_0,\theta_c]$)",
                        r"$\Phi_2$ (solid on $[\theta_c,\theta_f]$)",
                        r"$\Phi_1'$ (solid on $[\theta_f,\theta_+']$)"],
                lw=2.3)
    a.axhline(p["w0"] ** 2, color=GREY, ls="--", lw=0.9, alpha=0.7)
    a.plot([p["th0"]], [p["w0"] ** 2], "o", color=PHI1, ms=7, zorder=7)
    if cr:
        markCross(a, cr, text=False, ms=7.0)
    marks(a, p, *a.get_ylim())
    fieldMarks(a, p, mp, *a.get_ylim())
    a.set_title(r"(a) $\dot\theta^2(\theta)$; symmetric two-lobe fans "
                r"over the whole $\theta>\theta_0$ plane", fontsize=10.6)

    b = ax[1]
    style(b, r"$\dot\theta$", neg_shade=False)
    b.set_xlim(*xl)
    b.set_ylim(*ylims_motion(wv[0], wv[2], "w"))
    drawTriplet(b, th, wv, segs, [PHI1, PHI2, PHI1P], lw=2.3)
    b.axhline(p["w0"], color=GREY, ls="--", lw=0.9)
    b.plot([p["th0"]], [p["w0"]], "o", color=PHI1, ms=7, zorder=7)
    if cr:
        markCross(b, [(x, np.sqrt(max(y, 0.0))) for x, y in cr],
                  text=False, ms=6.0)
    marks(b, p, *b.get_ylim())
    fieldMarks(b, p, mp, *b.get_ylim())
    b.set_title(r"(b) $\dot\theta(\theta)$ (positive branch)", fontsize=10.8)

    # 图例与说明统一放在图外底部, 不遮挡曲线与扇形
    from matplotlib.lines import Line2D as _L2D
    from matplotlib.patches import Patch as _Patch
    labs = [r"$\Phi_1$", r"$\Phi_2$", r"$\Phi_1'$",
            r"coloured fans + tangent tick $[\theta_c,\theta_f]$",
            r"grey fans (elsewhere): brightness by $\mu$",
            "dashed = inactive part of each curve"]
    # 显式构造 6 个 handle: 降级时 Phi1' 全为 NaN, 由 axes 收集 handle 会缺项,
    # 导致 legend 的 handles 与 labels 错位.
    handles = [
        _L2D([0], [0], color=PHI1, ls="-", lw=2.3),
        _L2D([0], [0], color=PHI2, ls="-", lw=2.3),
        _L2D([0], [0], color=PHI1P, ls="-", lw=2.3),
        _Patch(facecolor=FIELD_CMAP_OBJ(0.85), edgecolor="none"),
        _Patch(facecolor="0.62", edgecolor="none"),
        _L2D([0], [0], color=GREY, ls="--", lw=1.2),
    ]
    fig.legend(handles, labs, loc="lower center", ncol=3, fontsize=8.2,
               frameon=False, bbox_to_anchor=(0.5, 0.012))
    note = (r"$\theta_c=%s$, $\theta_f=%s$, $\theta_+'=%s$, "
            r"$\dot\theta|_{t_f}=%s$;  right edge $=\max(%s,\theta_+')+$pad"
            % (("%.4f" % tc) if tc is not None else "n/a",
               ("%.4f" % tf) if tf is not None else "n/a",
               ("%.4f" % tpp) if tpp is not None else "n/a",
               ("%.3f" % mp["w_f"]) if mp["w_f"] is not None else "n/a",
               viewEndSym(p)))
    if not mp["theta_c_found"]:
        note += "   [no intersection: no theta_c / theta_f / Phi1']"
    elif not mp["theta_f_found"]:
        note += r"   [no tangency: $\theta_f\equiv\theta_c$]"
    fig.tight_layout(rect=[0, 0.075, 1, 0.90])
    slo, shi = drawSlopeField(a, fig, p, mp)
    a.text(0.015, 0.030,
           note + "\n"
           + r"fans: 2 symmetric sectors/point, $\mu\in[-\mu_s,\mu_s]$, "
             r"blue$\to$purple$\to$red / dark$\to$light; tangent tick at $\theta_f$",
           transform=a.transAxes, fontsize=7.7, color="0.25",
           ha="left", va="bottom",
           bbox=dict(fc="w", ec="none", alpha=0.90, pad=0.4), zorder=9)
    savefig(fig, outdir, "01_baseline.png")


# ============================================================ 图 2-4 单参数扫描
def case_label(key, v, q):
    if key == "mu":
        return r"$\mu_m=%.2f,\ \theta_{\mathrm{stop}}=%.3f$" % (v, thstop(q))
    if key == "w0":
        return r"$w_0=%.2f$" % v
    sym = {"F0": "F_0", "th0": "\\theta_0", "kR": "k_R", "I": "I"}[key]
    return r"$%s=%.3f$" % (sym, v)


def scan_panel(key, vals, p, outdir, fname, title, note=""):
    """参数变化图: 每个取值画 Phi1/Phi1' 的实虚线分段, 共用一条 Phi2.

    按需求, scan 图不画斜率场; Phi1 在 [theta0,theta_c] 实线,
    Phi1' 在 [theta_f,theta_+'] 实线, Phi2 在 [theta_c,theta_f] 实线,
    每条曲线的其余部分一律虚线.
    """
    xl = viewX(p)
    mp0 = motionParts(p)
    t0 = mp0["th"]
    u20 = clipView(t0, tripletCurves(p, mp0, t0, "u")[1], xl)
    w20 = clipView(t0, tripletCurves(p, mp0, t0, "w")[1], xl)
    seg0 = tripletSegs(p, mp0)
    cases = []
    for v in vals:
        q = P(**dict(p, **{key: v}))
        mq = motionParts(q)
        t = mq["th"]
        au = tripletCurves(q, mq, t, "u")
        aw = tripletCurves(q, mq, t, "w")
        cases.append((v, q, mq, t,
                      [clipView(t, x, xl) for x in au],
                      [clipView(t, x, xl) for x in aw]))

    fig, ax = plt.subplots(1, 2, figsize=(13.6, 5.9))
    fig.suptitle(title + note, fontsize=11.6)
    # 这些扫描参数都不改变 v0/l, 故 Phi2 只有一条 (按基准相切段实线)
    drawTriplet(ax[0], t0, [None, u20, None], seg0, [PHI2] * 3,
                labels=[None, r"$\Phi_2$ (solid $[\theta_c,\theta_f]$)", None],
                lw=1.8)
    drawTriplet(ax[1], t0, [None, w20, None], seg0, [PHI2] * 3,
                lw=1.8, dash_alpha=0.45)
    for j, (v, q, mq, t, us, ws) in enumerate(cases):
        c = COLORS[j % len(COLORS)]
        lab = case_label(key, v, q)
        segs = tripletSegs(q, mq)
        drawTriplet(ax[0], t, [us[0], None, us[2]], segs, [c] * 3,
                    labels=[lab, None, None], lw=1.8, dash_alpha=0.30)
        drawTriplet(ax[1], t, [ws[0], None, ws[2]], segs, [c] * 3,
                    lw=1.8, dash_alpha=0.30)
        cr = mq["crossings"]
        if cr:
            ax[0].plot([x for x, _ in cr], [y for _, y in cr], "o",
                       ms=4.8, mfc="w", mec=CROSS, mew=1.5,
                       linestyle="None", zorder=9)
    for k, yl in enumerate([r"$\dot\theta^2$", r"$\dot\theta$"]):
        style(ax[k], yl, neg_shade=(k == 0))
        ax[k].set_xlim(*xl)
    ax[0].set_ylim(*ylims_motion([c[4][0] for c in cases],
                                 [c[4][2] for c in cases], "u"))
    ax[1].set_ylim(*ylims_motion([c[5][0] for c in cases],
                                 [c[5][2] for c in cases], "w"))
    for k in (0, 1):
        marks(ax[k], p, *ax[k].get_ylim())
    if key != "w0":
        # w0 扫描时每条曲线的起点就是各自的 w0^2, 再画固定基线水平线会误导
        ax[0].axhline(p["w0"] ** 2, color=GREY, ls="--", lw=0.9)
    ax[0].set_title(r"(a) $\dot\theta^2(\theta)$: solid = active segment, "
                    r"$\circ$: $\Phi_1\cap\Phi_2$", fontsize=10.4)
    ax[1].set_title(r"(b) $\dot\theta(\theta)$ (positive branch only)",
                    fontsize=10.4)
    fig.tight_layout(rect=[0, 0.10, 1, 0.92])
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=min(6, max(1, len(l))),
               fontsize=7.9, frameon=False, bbox_to_anchor=(0.5, 0.012))
    savefig(fig, outdir, fname)


# ============================================================ 图 5  k_R 与 I
def fig05(p, outdir, given=()):
    """kR / I 各扫 5 值; 与 scan_panel 同一套 Phi1/Phi2/Phi1' 实虚线规则,
    不画斜率场. 每个参数占一行 (u 与 w 两列)."""
    xl = viewX(p)
    groups = [(k, scanVals(k, p), sym) for k, sym in
              [("kR", r"$k_R$"), ("I", r"$I$")] if k not in given]
    if not groups:
        return False
    mp0 = motionParts(p)
    t0 = mp0["th"]
    u20 = clipView(t0, tripletCurves(p, mp0, t0, "u")[1], xl)
    w20 = clipView(t0, tripletCurves(p, mp0, t0, "w")[1], xl)
    seg0 = tripletSegs(p, mp0)
    nr = len(groups)
    fig, ax = plt.subplots(nr, 2, figsize=(13.4, 4.3 * nr), squeeze=False)
    lab = " and ".join(sym for _, _, sym in groups)
    fig.suptitle(r"Varying %s  (view %s, $\dot\theta_{t=0}=%.3f$)"
                 % (lab, viewLabel(p), p["w0"]), fontsize=11.6)
    for row, (key, vals, sym) in enumerate(groups):
        cases = []
        for v in vals:
            q = P(**dict(p, **{key: v}))
            mq = motionParts(q)
            t = mq["th"]
            au = tripletCurves(q, mq, t, "u")
            aw = tripletCurves(q, mq, t, "w")
            cases.append((v, q, mq, t,
                          [clipView(t, x, xl) for x in au],
                          [clipView(t, x, xl) for x in aw]))
        for col in (0, 1):
            a = ax[row, col]
            style(a, r"$\dot\theta^2$" if col == 0 else r"$\dot\theta$",
                  neg_shade=(col == 0))
            a.set_xlim(*xl)
            curves2 = [None, u20 if col == 0 else w20, None]
            drawTriplet(a, t0, curves2, seg0, [PHI2] * 3,
                        labels=[None, r"$\Phi_2$", None], lw=1.7)
            for j, (v, q, mq, t, us, ws) in enumerate(cases):
                c = COLORS[j % len(COLORS)]
                series = us if col == 0 else ws
                lab2 = r"$%s=%.3f$" % (sym.strip("$"), v)
                drawTriplet(a, t, [series[0], None, series[2]],
                            tripletSegs(q, mq), [c] * 3,
                            labels=[lab2, None, None], lw=1.8,
                            dash_alpha=0.30)
                if col == 0:
                    cr = mq["crossings"]
                    if cr:
                        a.plot([x for x, _ in cr], [y for _, y in cr], "o",
                               ms=4.6, mfc="w", mec=CROSS, mew=1.4,
                               linestyle="None", zorder=9)
            if col == 0:
                a.set_ylim(*ylims_motion([c[4][0] for c in cases],
                                         [c[4][2] for c in cases], "u"))
                a.axhline(p["w0"] ** 2, color=GREY, ls="--", lw=0.9)
            else:
                a.set_ylim(*ylims_motion([c[5][0] for c in cases],
                                         [c[5][2] for c in cases], "w"))
            marks(a, p, *a.get_ylim())
            a.legend(fontsize=7.6, loc="lower left", framealpha=0.92)
            a.set_title(r"(%c) %s sweep: $\dot\theta%s$"
                        % (97 + row * 2 + col, sym,
                           "^2" if col == 0 else ""), fontsize=10.2)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    savefig(fig, outdir, "05_kR_I.png")
    return True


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
def fig09(p, th, u, w, outdir):
    """--show-neg 时才生成: 完整物理窗口下的 +/- sqrt(u) 闭合轨道."""
    lo, hi = main_window(th, u, p["th0"])
    u_m = clipw(th, u, lo, hi)
    w_m = clipw(th, w, lo, hi)
    mx = _finite_max([w_m])

    fig, a = plt.subplots(1, 1, figsize=(8.8, 5.6))
    fig.suptitle(r"Dedicated figure: negative branch / closed orbit  "
                 r"(full physical window $[\theta_-,\theta_+]$)", fontsize=11.8)
    style(a, r"$\dot\theta$", neg_shade=False)
    a.plot(th, w_m, color=BLUE, lw=2.3, label=r"$+\sqrt{\dot\theta^2}$")
    a.plot(th, -w_m, color=BLUE, lw=2.3, ls="--", alpha=0.8,
           label=r"$-\sqrt{\dot\theta^2}$")
    a.set_xlim(lo - 0.25, hi + 0.25)
    a.set_ylim(-1.18 * mx, 1.18 * mx)
    for s in (+1, -1):
        a.plot([lo, hi], [0, 0], "o", color=BLUE, ms=5.5, zorder=5)
        a.plot([p["th0"]], [s * p["w0"]], "o", color=BLUE, ms=7, zorder=5)
    a.axvline(p["th0"], color="k", ls="--", lw=1.1)
    xe = viewEnd(p)
    if lo - 0.25 <= xe <= hi + 0.25:
        a.axvline(xe, color=GREY, ls=":", lw=1.1)
    # theta_stop 可能落在完整物理窗口之外 (theta0>pi/2 时尤其如此),
    # 只在框内才画竖线与文字, 避免标签飘到图外
    ts_in = lo - 0.25 <= thstop(p) <= hi + 0.25
    if ts_in:
        a.axvline(thstop(p), color=GREY, ls="--", lw=1.1)
    ymx = 1.18 * mx
    a.text(p["th0"] + 0.02, 0.93 * ymx, r"$\theta_0$", fontsize=9)
    if lo - 0.25 <= xe <= hi + 0.25:
        a.text(xe + 0.02, 0.86 * ymx, r"$%s$" % viewEndSym(p), fontsize=9,
               color=GREY)
    if ts_in:
        a.text(thstop(p) + 0.02, 0.79 * ymx,
               r"$\theta_{\mathrm{stop}}$", fontsize=9, color=GREY)
    a.legend(fontsize=9.5, loc="best", framealpha=0.95)
    a.set_title(r"$\dot\theta(\theta_\pm)=0$;  "
                r"$\dot\theta(\theta_0)=\pm w_0$", fontsize=10.5)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    savefig(fig, outdir, "09_negative.png")


# ============================================================ 图 19  斜率场说明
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
    a.set_ylim(*ylims_motion(uv[0], uv[2], "u"))
    drawTriplet(a, th, uv, segs, [PHI1, PHI2, PHI1P],
                labels=[r"$\Phi_1$", r"$\Phi_2$", r"$\Phi_1'$"], lw=1.9)
    marks(a, p, *a.get_ylim())
    fieldMarks(a, p, mp, *a.get_ylim())
    a.set_title(r"(a) symmetric two-lobe circular fans over the whole "
                r"$\theta>\theta_0$ plane", fontsize=10.2)
    a.legend(fontsize=8.0, loc="upper right", framealpha=0.94)

    b = ax[1]
    tg = np.linspace(xl[0], min(xl[1], np.pi - 0.02), 900)
    mus = fieldMus(p, 8)                    # [-mu_s, mu_s] 上的一族方向
    allv = []
    for j, mu in enumerate(mus):
        fv = np.array([float(slopeField(t, sRefU(t, p), mu, p))
                       if abs(np.sin(t)) > 0.06 else np.nan for t in tg])
        b.plot(tg, fv, color=plt.get_cmap("viridis")(j / max(1, len(mus) - 1)),
               lw=1.6, label=(r"$\mu=%.2f$" % mu) if j in (0, len(mus) // 2,
                                                           len(mus) - 1) else None,
               zorder=3)
        allv.append(fv[np.isfinite(fv)])
    dref = np.array([float(dRefU(t, p)) if abs(np.sin(t)) > 0.06 else np.nan
                     for t in tg])
    b.plot(tg, dref, color="k", lw=2.2, label=r"$\Phi_2'(\theta)$", zorder=5)
    allv.append(dref[np.isfinite(dref)])
    vals = np.concatenate(allv) if allv else np.array([-1.0, 1.0])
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
        cax, cmap=FIELD_CMAP_OBJ,
        norm=mpl.colors.Normalize(vmin=-p["muS"], vmax=p["muS"]),
        orientation="horizontal")
    cb.ax.set_title(r"fan colour / grey brightness = $\mu\in[-\mu_s,\mu_s]$ "
                    r"(blue$\to$purple$\to$red, dark$\to$light; "
                    r"$\mu_s$ end is tangent to $\Phi_2$ at $\theta_f$)",
                    fontsize=7.8, pad=3)
    cb.ax.tick_params(labelsize=7.2)
    drawSlopeField(a, fig, p, mp)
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
    if overrides.get("showNeg"):
        parts.append("neg")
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
    ap.add_argument("--show-neg", action="store_true",
                    help="额外生成 09_negative.png (负支/闭合轨道专用图)")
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
    if args.show_neg:
        overrides["showNeg"] = True

    # given = 本次显式输入的物理量. 有输入值的量不再画 "随其值变化" 的图;
    # 未输入的量 (含 w0) 一律照常出多曲线扫描图. omega2 等价于给定 kR.
    given = {k for k in INPUT_KEYS if k in overrides}
    if "omega2" in overrides:
        given.add("kR")
    if overrides.get("atPi2"):
        given.add("th0")          # 初始角被专门指定, 不再画 theta0 变化图

    p = P(**overrides)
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
    if "w0" not in given:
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

    mp0 = motionParts(p)          # 一次积分, viewX 与所有图共用其缓存结果
    th, u, w = mp0["th"], mp0["u"], mp0["w"]
    xl = viewX(p)
    fig01(p, th, u, w, outdir)
    if "mu" not in given:
        scan_panel("mu", scanVals("mu", p), p, outdir, "02_mu_m.png",
                   r"Varying friction $\mu_m$ (view %s)" % viewLabel(p),
                   r"   [$\dot\theta_{t=0}=%.2f$]" % p["w0"])
    if "F0" not in given:
        scan_panel("F0", scanVals("F0", p), p, outdir, "03_F0.png",
                   r"Varying drive $F_0$ (view %s)" % viewLabel(p),
                   r"   [$\dot\theta_{t=0}=%.2f$]" % p["w0"])
    if "th0" not in given:
        scan_panel("th0", scanVals("th0", p), p, outdir, "04_theta0.png",
                   r"Varying $\theta_0\in(\theta_{\mathrm{stop}},%s)$"
                   % viewEndSym(p),
                   r"   [$\dot\theta_{t=0}=%.2f$]" % p["w0"])
    if "w0" not in given:
        # dot(theta)^2 / dot(theta) 随初始角速度 w0 变化的 5 条曲线;
        # 未输入 w0 时必须生成, 输入 w0 时整张跳过 (20_crossings_w0 同规则).
        scan_panel("w0", scanVals("w0", p), p, outdir, "09_w0.png",
                   r"Varying initial angular velocity $w_0=\dot\theta_{t=0}$ "
                   r"(view %s)" % viewLabel(p))
    fig05(p, outdir, given)
    fig06(p, outdir, given)
    fig07(p, th, u, outdir, given)
    if "v0" not in given:
        fig08(p, th, u, w, outdir)
    fig19(p, outdir)
    if "w0" not in given:
        fig20(p, outdir, w0_meta)
    if p["showNeg"]:
        fig09(p, th, u, w, outdir)

    ws = windows(th, u)
    lo, hi = main_window(th, u, p["th0"])
    cr0 = crossings(th, u, p, *xl)
    gmin, vstar, tstar = gRange(th, u, p, xl)
    outputs = ["01_baseline.png"]
    if "mu" not in given:
        outputs.append("02_mu_m.png")
    if "F0" not in given:
        outputs.append("03_F0.png")
    if "th0" not in given:
        outputs.append("04_theta0.png")
    if any(k not in given for k in ("kR", "I")):
        outputs.append("05_kR_I.png")
    if any(k not in given for k in ("mu", "F0", "th0", "w0")):
        outputs.append("06_summary.png")
    outputs.append("07_difference.png")
    if "v0" not in given:
        outputs.append("08_v0.png")
    if "w0" not in given:
        outputs.append("09_w0.png")
    outputs.append("19_slope_field.png")
    if "w0" not in given:
        outputs.append("20_crossings_w0.png")
    if p["showNeg"]:
        outputs.append("09_negative.png")
    all_scan_files = ["02_mu_m.png", "03_F0.png", "04_theta0.png",
                      "05_kR_I.png", "06_summary.png", "07_difference.png",
                      "08_v0.png", "09_w0.png"]
    skipped = [f for f in all_scan_files if f not in outputs]
    info = dict(
        inputs=overrides,
        given_params=sorted(given),
        scan_rule=("given params -> no varying-value figure; "
                   "all others (including w0) get multi-curve scans"),
        skipped_scan_figures=skipped,
        effective_params={k: p[k] for k in
                          ["mu", "muS", "m", "l", "I", "kR", "F0",
                           "th0", "w0", "v0"]},
        w0_rule=("explicit w0 -> given; all defaults -> 20; other numeric "
                 "inputs without w0 -> midpoint of 2-intersection w0 interval "
                 "(else 1-intersection interval, else fallback 20)"),
        w0_selection=w0_meta,
        w0_crossings_figure=("20_crossings_w0.png" if "w0" not in given
                             else None),
        mu_m=p["mu"], mu_s=p["muS"],
        phi1="u(theta) solved from (theta0,w0) with mu_m",
        phi2="(v0/l)^2*csc(theta)^2",
        phi1_prime="same ODE with mu_m, integrated from (theta_f, Phi2(theta_f))",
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
        slope_field_region=("whole theta>theta0 part of the (theta,u) plane "
                            "in the baseline (a) panel, pixel-spaced grid"),
        slope_field_colour_key=("mu position in [-mu_s,mu_s] (monotone in the "
                                "slope): fully saturated blue->purple->red "
                                "when coloured (no near-white midpoint), "
                                "grey brightness dark->light elsewhere"),
        slope_field_coloured_on="Phi2 solid segment [theta_c,theta_f]",
        slope_field_tangent_tick=("only at theta_f: the tangency direction "
                                  "(F(.;mu_s)=Phi2') drawn longer/thicker with "
                                  "a white halo on top of curves/fans; no "
                                  "per-point ticks elsewhere"),
        slope_field_nmu=FIELD_NMU,
        slope_field_cmap=FIELD_CMAP,
        slope_field_hl_nmu=FIELD_HL_NMU,
        slope_field_hl_base=FIELD_HL_BASE,
        slope_field_hl_fan_px_max=FIELD_HL_LEN_MAX_PX,
        slope_field_hl_fan_px_min=FIELD_HL_LEN_MIN_PX,
        slope_field_hl_fan_px_frac=FIELD_HL_SEG_FRAC,
        slope_field_hl_gap=FIELD_HL_GAP,
        slope_field_hl_note=("highlight fans are pixel-sized to be just "
                             "resolvable and non-overlapping; a dark whole-"
                             "sector underlay fills sub-pixel wedge gaps"),
        slope_field_highlight=[mp0["theta_c"], mp0["theta_f"]],
        solid_segments=dict(phi1="[theta0,theta_c]",
                            phi2="[theta_c,theta_f]",
                            phi1_prime="[theta_f,theta_plus_prime]"),
        slope_field_figures=["01_baseline.png", "19_slope_field.png"],
        scan_figures_have_slope_field=False,
        view_right_rule=("max(viewEnd, theta_plus_prime) + pad; "
                         "no truncation at the zero, y-axis never rescaled"),
        view_right_extended=bool(mp0["theta_plus_prime"] is not None
                                 and xl[1] > baseViewX(p)[1] + 1e-9),
        kR_over_I=p["kR"] / p["I"],
        omega2_default=OMEGA2_0,
        I_over_m_l2=p["I"] / (p["m"] * p["l"] ** 2),
        theta0_default_rule="theta_stop + 0.15*(pi/2 - theta_stop)",
        show_negative_branch=bool(p["showNeg"]),
        at_pi2=bool(centerView(p)),
        C=Cof(p), theta_stop=thstop(p), theta0=p["th0"],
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
        v0_critical_m_per_s=round(vstar, 6),
        v0_min_in_view_m_per_s=round(gmin, 6),
        theta_at_critical=round(tstar, 6),
        crossings_baseline=[[round(x, 5), round(y, 5)] for x, y in cr0],
        ref_u="(v0/l)^2*csc(theta)^2",
        scans={k: [float("%.6g" % v) for v in scanVals(k, p)]
               for k in ["mu", "F0", "th0", "kR", "I", "v0", "w0"]
               if k not in given},
        physical_window=[round(lo, 4), round(hi, 4)],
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
    print("dot(theta)_{t=0} = %.4f  ->  C = %.6f" % (p["w0"], Cof(p)))
    print("v0 = %.4f m/s ; view-limited v0* = %.5f m/s, g_min = %.5f m/s"
          % (v0of(p), vstar, gmin))
    print("physical window = [%.4f, %.4f] ; intersections in view = %d"
          % (lo, hi, len(cr0)))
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
    main()
