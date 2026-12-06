#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ts_gui_core.py -- 图形界面的共享核心 (纯逻辑层, 不创建任何窗口).

职责 (与 MATLAB 版 ts_gui_core.m 对应, 但用 Python 习惯的函数式 API):
  * SPEC            参数表: 绘图函数参数 <-> GUI 控件的【唯一映射】
  * 配置读写        纯文本 key=value 文件 (load / save / default / path)
  * build_args      组装命令行参数: 区分 config 默认基准与用户显式输入
  * 输出目录命名    复用 theta_sweep.outName / theta_f2.outName (唯一规则来源)
  * check_sync      自动比对参数表与两个绘图模块, 防止改了绘图代码忘了改 GUI
  * doc/preview     路径解析 (兼容 PyInstaller frozen 模式)

关键原则 —— config 与显式输入必须分离:
  配置页的默认值【不能】当作命令行参数传进去. 否则绘图程序会把它们
  当成 given (显式输入), 从而跳过所有扫描图、破坏智能 w0、并把输出目录
  命名成 sweep_mu_0.4_m_0.01_... . 默认基准由 ts_gui_backend 在子进程里
  patch theta_sweep.DEFAULTS 注入, 完全不进入 given / outName.

本文件刻意不顶层 import matplotlib / tkinter, 保证 GUI 启动快且可单测.
"""

import os
import sys
import json

# ------------------------------------------------------------------ 路径
def app_root():
    """程序资源所在目录: 源码模式 = 本文件目录; frozen = exe 同目录优先."""
    if getattr(sys, "frozen", False):
        d = os.path.dirname(os.path.abspath(sys.executable))
        if os.path.isdir(d):
            return d
        return getattr(sys, "_MEIPASS", d)
    return os.path.dirname(os.path.abspath(__file__))


def config_path():
    """配置文件路径; 环境变量 THETA_SWEEP_GUI_CONFIG 可覆盖.

    放在用户配置目录而非程序目录, 这样打包成 .exe 后仍可写.
    """
    env = os.environ.get("THETA_SWEEP_GUI_CONFIG", "").strip()
    if env:
        return env
    home = os.path.expanduser("~")
    if sys.platform.startswith("win"):
        d = os.environ.get("APPDATA") or os.path.join(home, "AppData", "Roaming")
        d = os.path.join(d, "theta_sweep_py")
    elif sys.platform == "darwin":
        d = os.path.join(home, "Library", "Application Support", "theta_sweep_py")
    else:
        d = os.environ.get("XDG_CONFIG_HOME") or os.path.join(home, ".config")
        d = os.path.join(d, "theta_sweep_py")
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        d = home
    return os.path.join(d, "theta_sweep_gui_config.txt")


def _resource(name):
    """先找 exe/脚本同目录, 再找 PyInstaller 解包目录 _MEIPASS."""
    p = os.path.join(app_root(), name)
    if os.path.isfile(p):
        return p
    mp = getattr(sys, "_MEIPASS", None)
    if mp:
        p2 = os.path.join(mp, name)
        if os.path.isfile(p2):
            return p2
    return p


def doc_file():
    return _resource("GUI_使用文档.md")


def help_text():
    p = doc_file()
    if os.path.isfile(p):
        with open(p, "r", encoding="utf-8") as f:
            return f.read()
    return ("未找到使用文档: %s\n请确认 GUI_使用文档.md 与程序文件位于同一目录." % p)


def preview_file(cfg=None):
    cfg = cfg or {}
    p = str(cfg.get("previewImage", "") or "").strip()
    if not p:
        p = os.path.join("sweep_default", "01_baseline_energy.png")
    if os.path.isabs(p):
        return p
    full = _resource(p)
    return full


# ------------------------------------------------------------------ 参数表
def _spec_raw():
    """唯一同步点: 绘图函数参数 <-> GUI 控件.

    key      命令行参数名 (= 绘图程序 --key / inputParser 名)
    kind     float | bool
    targets  哪些绘图程序接受该参数
    hint     运行页输入框的 tooltip (页面本身只显示变量名)
    config   该参数是否出现在配置页的数值默认值区
    """
    return [
        dict(key="mu",    kind="float", targets=("theta_sweep", "theta_f2"),
             hint="动摩擦系数 mu_m", config=True),
        dict(key="muS",   kind="float", targets=("theta_sweep",),
             hint="静摩擦系数 mu_s (斜率场 mu 范围 [-mu_s, mu_s])", config=True),
        dict(key="m",     kind="float", targets=("theta_sweep", "theta_f2"),
             hint="粉笔质量 (kg)", config=True),
        dict(key="l",     kind="float", targets=("theta_sweep", "theta_f2"),
             hint="粉笔长度 (m)", config=True),
        dict(key="I",     kind="float", targets=("theta_sweep", "theta_f2"),
             hint="转动惯量 (kg*m^2), 默认 m*l^2/3", config=True),
        dict(key="kR",    kind="float", targets=("theta_sweep", "theta_f2"),
             hint="刚度 kR (N*m), 默认 5500*I", config=True),
        dict(key="omega2", kind="float", targets=("theta_sweep", "theta_f2"),
             hint="实测刚度比 kR/I (s^-2); 给出时令 kR = omega2*I", config=False),
        dict(key="F0",    kind="float", targets=("theta_sweep", "theta_f2"),
             hint="初始力 F0 (N)", config=True),
        dict(key="th0",   kind="float", targets=("theta_sweep", "theta_f2"),
             hint="初始角 theta0 (rad); 留空按自锁角派生", config=True),
        dict(key="v0",    kind="float", targets=("theta_sweep", "theta_f2"),
             hint="粉笔与黑板相对速度 v0 (m/s)", config=True),
        dict(key="w0",    kind="float", targets=("theta_sweep", "theta_f2"),
             hint="初始角速度 dot(theta)_0 (rad/s)", config=True),
        dict(key="atPi2", kind="bool", targets=("theta_sweep", "theta_f2"),
             hint="theta0 精确取 pi/2, 视窗以 pi/2 为中心", config=True),
        dict(key="colorPrime", kind="bool", targets=("theta_sweep",),
             hint="基准图按斜率场相切参数 μ 着色 Φ₁′", config=True),
        dict(key="startMode", kind="choice", targets=("theta_sweep",),
             hint="显式选择起步曲线时请留空 w0", config=False),
        dict(key="fieldColors", kind="choice", targets=("theta_sweep",),
             hint="曲线上扇形及切线参数色带", config=False),
    ]


def spec():
    """参数表 (含当前默认值), 默认值从 theta_sweep.DEFAULTS 现场读取."""
    import theta_sweep as ts
    out = []
    for s in _spec_raw():
        d = dict(s)
        k = d["key"]
        if s["kind"] == "bool":
            d["default"] = False
        elif k == "omega2":
            d["default"] = float(ts.DEFAULTS["kR"] / ts.DEFAULTS["I"])
        else:
            v = ts.DEFAULTS.get(k, None)
            d["default"] = None if v is None else float(v)
        out.append(d)
    return out


def num_keys(target=None):
    sp = spec()
    return [s["key"] for s in sp
            if s["kind"] == "float" and (target is None or target in s["targets"])]


def config_num_keys():
    return [s["key"] for s in spec() if s["config"] and s["kind"] == "float"]


def config_bool_keys():
    return [s["key"] for s in spec() if s["config"] and s["kind"] == "bool"]


CONFIG_PATH_KEYS = ("outRoot", "outDirName", "previewImage")


def default_config():
    """配置页的出厂默认值 (数值部分来自 theta_sweep.DEFAULTS)."""
    import theta_sweep as ts
    cfg = {}
    for k in config_num_keys():
        v = ts.DEFAULTS.get(k, None)
        cfg[k] = "" if v is None else repr(float(v))
    for k in config_bool_keys():
        cfg[k] = False
    cfg["outRoot"] = ""            # 空 = 程序所在目录
    cfg["outDirName"] = ""         # 空 = 按默认规则命名
    cfg["previewImage"] = ""       # 空 = sweep_default/01_baseline_energy.png
    return cfg


# ------------------------------------------------------------------ 配置读写
def config_load():
    """读配置; 文件不存在则写出厂默认 (首次运行自动创建)."""
    p = config_path()
    cfg = default_config()
    if not os.path.isfile(p):
        try:
            config_save(cfg)
        except OSError:
            pass
        return cfg
    try:
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k, v = k.strip(), v.strip()
                if k in cfg:
                    cfg[k] = v
    except (OSError, UnicodeDecodeError):
        return default_config()
    for k in config_bool_keys():
        cfg[k] = str(cfg[k]).strip().lower() in ("1", "true", "yes", "on")
    return cfg


def config_save(cfg):
    p = config_path()
    d = os.path.dirname(os.path.abspath(p))
    if d:
        os.makedirs(d, exist_ok=True)
    lines = [
        "# theta_sweep 图形界面默认配置 (纯文本 key=value, 可直接手改)",
        "# 这些值是【默认基准】, 不会被视为显式输入, 不影响扫描图与智能 w0.",
    ]
    for k in config_num_keys() + config_bool_keys() + list(CONFIG_PATH_KEYS):
        v = cfg.get(k, "")
        if isinstance(v, bool):
            v = "true" if v else "false"
        lines.append("%s=%s" % (k, v))
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return p


_ORIGINAL_DEFAULTS = None


def _original_defaults():
    """记录绘图模块未被 patch 过的出厂默认基准, 便于空配置值精确还原."""
    global _ORIGINAL_DEFAULTS
    import theta_sweep as ts
    if _ORIGINAL_DEFAULTS is None:
        _ORIGINAL_DEFAULTS = dict(ts.DEFAULTS)
    return _ORIGINAL_DEFAULTS


def apply_config(cfg):
    """把配置默认值注入绘图模块 (只应由 ts_gui_backend 在子进程里调用).

    theta_f2.py 复用同一个 ts.DEFAULTS, 所以 patch 一处两个程序同时生效.
    """
    import theta_sweep as ts
    orig = _original_defaults()
    changed = {}
    for k in config_num_keys():
        v = str(cfg.get(k, "")).strip()
        if v == "":
            ts.DEFAULTS[k] = orig.get(k)      # 空 = 恢复出厂 (th0 为 None -> 派生)
            changed[k] = ts.DEFAULTS[k]
            continue
        try:
            fv = float(v)
        except ValueError:
            raise ValueError("配置默认值 %s 不是有效数字: %r" % (k, v))
        ts.DEFAULTS[k] = fv
        changed[k] = fv
    return changed


# ------------------------------------------------------------------ 参数组装
def _to_float(key, val):
    if val is None:
        return None
    s = str(val).strip()
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        raise ValueError("参数 %s 不是有效数字: %r" % (key, val))


def build_args(cfg, inp, target="theta_sweep"):
    """组装绘图程序的命令行参数.

    cfg   配置页默认值 (不进 args, 由 backend patch 注入)
    inp   运行页输入: 各参数名 -> 字符串/布尔; 留空 = 不输入.
          额外键 outDirName = 输出文件夹特别命名 (留空按默认规则)
    target theta_sweep | theta_f2

    返回 dict(args, overrides, outdir, name, summary, target).
    """
    if target not in ("theta_sweep", "theta_f2"):
        raise ValueError("未知绘图目标: %s" % target)
    cfg = cfg or {}
    inp = inp or {}

    overrides = {}
    args = []
    for s in spec():
        k = s["key"]
        if target not in s["targets"]:
            continue
        raw = inp.get(k, None)
        if s["kind"] == "float":
            v = _to_float(k, raw)
            if v is None:
                continue
            overrides[k] = v
            args += ["--%s" % k, "%.12g" % v]
        elif s["kind"] == "choice":
            value = str(raw or "").strip()
            if k == "startMode" and value in ("phi2", "phi1prime"):
                overrides[k] = value
                args.append("--start-phi2" if value == "phi2" else "--start-phi1-prime")
            elif k == "fieldColors" and value and value != "yellow-blue":
                import slope_field
                try:
                    slope_field.palette(value)
                except KeyError:
                    raise ValueError("未知色带: " + value) from None
                overrides[k] = value
                args += ["--field-colors", value]
        else:
            on = bool(raw)
            if not on:
                continue
            overrides[k] = True
            args.append({"atPi2": "--at-pi2", "colorPrime": "--color-prime"}[k])

    if "startMode" in overrides and "w0" in overrides:
        raise ValueError("选择起步曲线时请留空 w0")

    # 输出目录: 特别命名优先; 否则复用绘图程序自己的命名规则 (唯一来源)
    special = str(inp.get("outDirName", "") or "").strip()
    if special:
        name = special
    else:
        if target == "theta_sweep":
            import theta_sweep as ts
            name = ts.outName(overrides)
        else:
            import theta_f2 as f2
            name = f2.outName(overrides)
    root = str(cfg.get("outRoot", "") or "").strip()
    if not root:
        root = app_root()
    outdir = os.path.abspath(os.path.join(root, name))
    args += ["-o", outdir]

    parts = ["%s=%s" % (k, "%.6g" % v) if isinstance(v, float) else k if v is True else "%s=%s" % (k, v)
             for k, v in overrides.items()]
    summary = ("默认基准 + 显式输入: " + ", ".join(parts)) if parts \
        else "全部留空: 使用默认基准与默认命名规则"
    return dict(args=args, overrides=overrides, outdir=outdir,
                name=name, summary=summary, target=target)


def check_sync():
    """比对参数表与两个绘图模块, 返回 dict(ok, missing, extra, cfg_ok, message)."""
    import theta_sweep as ts
    import theta_f2 as f2
    sp = spec()
    r = dict(ok=False, missing=[], extra=[], cfg_ok=True, message="")
    # theta_sweep: 数值参数 (omega2 是便利入口, 不在 INPUT_KEYS 中)
    gui_ts = set(s["key"] for s in sp
                 if s["kind"] == "float" and "theta_sweep" in s["targets"]
                 and s["key"] != "omega2")
    real_ts = set(ts.INPUT_KEYS)
    r["missing"] = sorted(real_ts - gui_ts)
    r["extra"] = sorted(gui_ts - real_ts)
    # theta_f2: 应等于 theta_sweep 去掉 muS
    gui_f2 = set(s["key"] for s in sp
                 if s["kind"] == "float" and "theta_f2" in s["targets"]
                 and s["key"] != "omega2")
    real_f2 = set(f2.INPUT_KEYS)
    r["missing"] += ["theta_f2:" + k for k in sorted(real_f2 - gui_f2)]
    r["extra"] += ["theta_f2:" + k for k in sorted(gui_f2 - real_f2)]
    # 配置字段一致性
    cfg = default_config()
    needed = set(config_num_keys() + config_bool_keys() + list(CONFIG_PATH_KEYS))
    if set(cfg.keys()) != needed:
        r["cfg_ok"] = False
    r["ok"] = not r["missing"] and not r["extra"] and r["cfg_ok"]
    if r["ok"]:
        r["message"] = ("参数表与 theta_sweep.py / theta_f2.py 一致 (%d 项); 配置字段一致"
                        % len(gui_ts))
    else:
        r["message"] = ("参数表需同步: 新增=%s ; 多余=%s ; 配置字段=%s"
                        % (r["missing"] or "无", r["extra"] or "无",
                           "OK" if r["cfg_ok"] else "需同步"))
    return r


def backend_command(target, args):
    """GUI 点「运行」时要启动的子进程命令.

    源码模式 : python theta_sweep_gui.py --run-cli <target> <绘图参数>
    frozen   : theta_sweep_gui.exe --run-cli <target> <绘图参数>
    同一个入口文件兼任 GUI 与 CLI 后端, 所以打包成 exe 后子进程仍能绘图
    (PyInstaller 不能把 matplotlib 主程序当独立 exe 再单独调用).
    """
    if getattr(sys, "frozen", False):
        return [sys.executable, "--run-cli", target] + list(args)
    entry = os.path.join(app_root(), "theta_sweep_gui.py")
    return [sys.executable, entry, "--run-cli", target] + list(args)


# ------------------------------------------------------------------ 操作码入口
def op(name, *args):
    """类 MATLAB 的操作码分派, 方便脚本化测试."""
    table = {
        "spec": spec, "num_keys": num_keys,
        "config_num_keys": config_num_keys, "config_bool_keys": config_bool_keys,
        "config_path": config_path, "config_default": default_config,
        "config_load": config_load, "config_save": config_save,
        "apply_config": apply_config, "build_args": build_args,
        "check_sync": check_sync, "doc_file": doc_file,
        "preview_file": preview_file, "help_text": help_text,
        "app_root": app_root, "backend_command": backend_command,
    }
    if name not in table:
        raise KeyError("未知操作码: %s" % name)
    return table[name](*args)


if __name__ == "__main__":
    # 命令行自检: python ts_gui_core.py check_sync
    import pprint
    which = sys.argv[1] if len(sys.argv) > 1 else "check_sync"
    pprint.pprint(op(which))
