#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
theta_sweep_config_gui.py -- 默认值配置界面.

可编辑: 各物理参数默认值、开关初始勾选状态、输出根目录 outRoot、
        默认输出文件夹名 outDirName、预览图路径 previewImage.
保存 -> ts_gui_core.config_save() 写纯文本 key=value 配置文件.

这是「默认基准」而不是「本次输入」: 它不会被视为 given, 因此不会跳过
扫描图、不会破坏智能 w0、也不会改变默认目录命名规则.
配置页允许比运行页详细 (用户只要求运行页简洁).
"""

import tkinter as tk

import ts_gui_core as core
import ts_gui_ui as ui


def open_window(parent):
    w = tk.Toplevel(parent)
    w.title("配置默认值")
    w.resizable(False, False)
    ui.center(w, 790, 660)

    root = tk.Frame(w, padx=16, pady=12)
    root.pack(fill="both", expand=True)

    num_keys = core.config_num_keys()
    bool_keys = core.config_bool_keys()
    vars_num, vars_bool, vars_path = {}, {}, {}

    # ------------------------------------------------------------ 数值默认值
    box = tk.LabelFrame(root, text="物理参数默认值（留空 = 出厂默认；th0 留空 = 自锁角派生）",
                        padx=10, pady=8)
    box.pack(fill="x")
    nrow = (len(num_keys) + 1) // 2
    for i, k in enumerate(num_keys):
        r, c = i % nrow, i // nrow
        x = 10 + c * 380
        tk.Label(box, text=k, width=9, anchor="w",
                 font=("TkDefaultFont", 10)).place(x=x, y=8 + r * 34)
        v = tk.StringVar(value="")
        e = tk.Entry(box, textvariable=v, width=22)
        e._ts_key = k
        e.place(x=x + 78, y=8 + r * 34)
        vars_num[k] = v
    box.configure(height=8 + nrow * 34 + 8)
    box.pack_propagate(False)

    # ------------------------------------------------------------ 开关初始状态
    sw = tk.LabelFrame(root, text="运行页开关的初始勾选状态", padx=10, pady=6)
    sw.pack(fill="x", pady=(8, 4))
    for k in bool_keys:
        v = tk.BooleanVar(value=False)
        cb = tk.Checkbutton(sw, text="按 μ 着色 Φ₁′" if k == "colorPrime" else k, variable=v,
                            font=("TkDefaultFont", 10))
        cb._ts_key = k
        cb.pack(side="left", padx=(0, 24))
        vars_bool[k] = v

    # ------------------------------------------------------------ 路径 / 命名
    path = tk.LabelFrame(root, text="输出与预览", padx=10, pady=8)
    path.pack(fill="x", pady=(4, 8))
    items = [
        ("outRoot", "输出根目录（留空 = 程序所在目录）", True),
        ("outDirName", "默认输出文件夹名（留空 = 按默认规则命名）", False),
        ("previewImage", "baseline 预览图（留空 = sweep_default/01_baseline_energy.png）", True),
    ]
    for r, (k, text, browse) in enumerate(items):
        tk.Label(path, text=k, width=13, anchor="w",
                 font=("TkDefaultFont", 10)).grid(row=r, column=0, sticky="w", pady=3)
        v = tk.StringVar(value="")
        ent = tk.Entry(path, textvariable=v, width=46)
        ent._ts_key = k
        ent.grid(row=r, column=1, sticky="w", padx=6, pady=3)
        ui.Tooltip(ent, text)
        vars_path[k] = v
        if browse:
            fn = (lambda var=v: ui.browse_dir(var)) if k == "outRoot" \
                else (lambda var=v: ui.browse_file(var))
            tk.Button(path, text="浏览 …", width=9, command=fn).grid(
                row=r, column=2, padx=4)

    # ------------------------------------------------------------ 按钮
    btns = tk.Frame(root)
    btns.pack(fill="x", pady=(2, 8))
    labels = ("保存", "恢复出厂", "重算 I / kR", "使用文档")
    buttons = {}
    for i, t in enumerate(labels):
        b = tk.Button(btns, text=t, width=16, height=1)
        b._ts_text = t
        b.grid(row=0, column=i, padx=4, sticky="ew")
        buttons[t] = b
    for i in range(len(labels)):
        btns.columnconfigure(i, weight=1)

    status = tk.Label(root, justify="left", anchor="w", wraplength=750,
                      bg="#f2f2f2", relief="groove", padx=10, pady=8,
                      font=("TkDefaultFont", 9),
                      text=("配置文件: %s\n保存后，运行界面会以这些值作为默认基准。"
                            % core.config_path()))
    status.pack(fill="both", expand=True, side="bottom")

    def say(msg):
        status.configure(text=("配置文件: %s\n%s" % (core.config_path(), msg)))

    def fill(cfg):
        for k, v in vars_num.items():
            v.set(str(cfg.get(k, "") or ""))
        for k, v in vars_bool.items():
            v.set(bool(cfg.get(k, False)))
        for k, v in vars_path.items():
            v.set(str(cfg.get(k, "") or ""))

    def collect():
        cfg = core.default_config()
        for k, v in vars_num.items():
            cfg[k] = v.get().strip()
        for k, v in vars_bool.items():
            cfg[k] = bool(v.get())
        for k, v in vars_path.items():
            cfg[k] = v.get().strip()
        return cfg

    def on_save():
        cfg = collect()
        # 数值合法性校验 (空值允许, 表示恢复出厂)
        for k in num_keys:
            s = str(cfg.get(k, "")).strip()
            if s:
                try:
                    float(s)
                except ValueError:
                    say("保存失败: %s 不是有效数字: %r" % (k, s))
                    return
        try:
            p = core.config_save(cfg)
        except OSError as e:
            say("保存失败: %s" % e)
            return
        say("已保存 -> %s\n数值默认值在下次运行时读取。开关初始状态在重新打开运行页或点击「清空」后生效。" % p)

    def on_reset():
        fill(core.default_config())
        say("已恢复出厂默认值（尚未保存，点「保存」写入配置文件）。")

    def on_recalc():
        cfg = collect()
        try:
            m = float(cfg["m"]) if str(cfg["m"]).strip() \
                else float(core.default_config()["m"])
            l = float(cfg["l"]) if str(cfg["l"]).strip() \
                else float(core.default_config()["l"])
            I = m * l ** 2 / 3.0
            kR = 5500.0 * I
        except (ValueError, KeyError) as e:
            say("重算失败: m / l 需为有效数字 (%s)" % e)
            return
        vars_num["I"].set(repr(I))
        vars_num["kR"].set(repr(kR))
        say("已按 I = m*l^2/3、kR = 5500*I 重算: I=%g, kR=%g（尚未保存）" % (I, kR))

    buttons["保存"].configure(command=on_save)
    buttons["恢复出厂"].configure(command=on_reset)
    buttons["重算 I / kR"].configure(command=on_recalc)
    buttons["使用文档"].configure(command=lambda: ui.help_window(w))

    fill(core.config_load())
    return w
