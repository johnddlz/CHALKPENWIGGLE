#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
theta_sweep_run_gui.py -- 参数输入与运行界面.

页面刻意保持简洁: 参数区只标注变量名 (mu, muS, v0 ...), 含义放悬停提示;
输入框初始全部留空 = 不输入该参数, 沿用配置默认值与默认命名规则.

「运行」是唯一调用绘图函数的地方:
    ts_gui_core.build_args()  ->  ts_gui_core.backend_command()
    -> subprocess Popen( theta_sweep_gui.py --run-cli ... )
    -> ts_gui_backend.run() -> theta_sweep.main() / theta_f2.main()
绘图在子进程 + 后台线程里完成, 界面不阻塞, stdout 实时回显到状态栏.
"""

import os
import tempfile
from pathlib import Path
import queue
import subprocess
import threading
import tkinter as tk

import ts_gui_core as core
import ts_gui_ui as ui


TARGETS = ("theta_sweep", "theta_f2")


def open_window(parent):
    w = tk.Toplevel(parent)
    w.title("输入参数并运行")
    w.resizable(False, False)
    ui.center(w, 790, 660)

    root = tk.Frame(w, padx=16, pady=12)
    root.pack(fill="both", expand=True)

    # ------------------------------------------------------------ 顶部行
    top = tk.Frame(root)
    top.pack(fill="x", pady=(0, 10))
    tk.Label(top, text="目标", font=("TkDefaultFont", 9)).grid(row=0, column=0,
                                                              sticky="w")
    target_var = tk.StringVar(value=TARGETS[0])
    om = tk.OptionMenu(top, target_var, *TARGETS)
    om.config(width=14)
    om.grid(row=0, column=1, sticky="w", padx=(6, 24))
    ui.Tooltip(om, "选择要调用的绘图程序: theta_sweep (主图集) / theta_f2 (f2 曲线)")

    tk.Label(top, text="输出文件夹名", font=("TkDefaultFont", 9)).grid(
        row=0, column=2, sticky="w")
    out_var = tk.StringVar(value="")
    out_entry = tk.Entry(top, textvariable=out_var, width=30)
    out_entry._ts_key = "outDirName"
    out_entry.grid(row=0, column=3, sticky="w", padx=6)
    ui.Tooltip(out_entry, "留空 = 按默认规则命名 (sweep_default / f2_default 等);\n"
                          "填写则使用该名字, 放在配置页指定的输出根目录下.")

    # ------------------------------------------------------------ 参数网格
    grid = tk.LabelFrame(root, text="参数（留空 = 不输入）", padx=10, pady=8)
    grid.pack(fill="x")
    sp = [s for s in core.spec() if s["kind"] == "float"]
    vars_num = {}
    entries = {}
    nrow = (len(sp) + 1) // 2
    for i, s in enumerate(sp):
        r, c = i % nrow, i // nrow
        x = 10 + c * 380
        lab = tk.Label(grid, text=s["key"], width=9, anchor="w",
                       font=("TkDefaultFont", 10))
        lab.place(x=x, y=8 + r * 34)
        var = tk.StringVar(value="")
        ent = tk.Entry(grid, textvariable=var, width=22)
        ent._ts_key = s["key"]
        ent.place(x=x + 78, y=8 + r * 34)
        hint = "%s  |  默认 %s" % (s["hint"],
               "派生" if s["default"] is None else "%.6g" % s["default"])
        ui.Tooltip(lab, hint)
        ui.Tooltip(ent, hint)
        vars_num[s["key"]] = var
        entries[s["key"]] = ent
    grid.configure(height=8 + nrow * 34 + 8)
    grid.pack_propagate(False)

    # ------------------------------------------------------------ 开关
    sw = tk.Frame(root)
    sw.pack(fill="x", pady=(8, 4))
    vars_bool = {}
    cfg0 = core.config_load()
    for key, text in (("atPi2", "atPi2"), ("colorPrime", "按 μ 着色 Φ₁′")):
        v = tk.BooleanVar(value=bool(cfg0.get(key, False)))
        cb = tk.Checkbutton(sw, text=text, variable=v,
                            font=("TkDefaultFont", 10))
        cb._ts_key = key
        cb.pack(side="left", padx=(0, 22))
        hint = next(s["hint"] for s in core.spec() if s["key"] == key)
        ui.Tooltip(cb, hint + "  |  初始状态来自配置页")
        vars_bool[key] = v
        if key == "colorPrime":
            prime_button = cb

    start_labels = {"自动起步": "auto", "从 Φ₂ 起步": "phi2", "从 Φ₁′ 起步": "phi1prime"}
    start_var = tk.StringVar(value="自动起步")
    start_menu = tk.OptionMenu(sw, start_var, *start_labels)
    start_menu.pack(side="left", padx=(0, 12))
    tk.Label(sw, text="色带").pack(side="left")
    from tkinter import ttk
    color_var = tk.StringVar(value="yellow-blue")
    color_menu = ttk.Combobox(sw, textvariable=color_var, width=16,
                              values=("yellow-blue", "blue-red", "dark-light"))
    color_menu.pack(side="left", padx=5)

    # ------------------------------------------------------------ 按钮行
    btns = tk.Frame(root)
    btns.pack(fill="x", pady=(4, 8))
    labels = ("运行", "清空", "预览", "交互图", "使用文档", "打开输出目录")
    buttons = {}
    for i, t in enumerate(labels):
        b = tk.Button(btns, text=t, width=11, height=1)
        b._ts_text = t
        b.grid(row=0, column=i, padx=3, sticky="ew")
        buttons[t] = b
    for i in range(len(labels)):
        btns.columnconfigure(i, weight=1)

    # ------------------------------------------------------------ 状态栏
    status_frame = tk.LabelFrame(root, text="运行状态", padx=6, pady=6)
    status_frame.pack(fill="both", expand=True)
    sb = tk.Scrollbar(status_frame)
    sb.pack(side="right", fill="y")
    status = tk.Text(status_frame, height=9, wrap="word",
                     yscrollcommand=sb.set, font=("TkDefaultFont", 9),
                     bg="#f7f7f7")
    status.pack(side="left", fill="both", expand=True)
    sb.config(command=status.yview)

    state = {"last_outdir": "", "last_motion_dir": "", "running": False}
    q = queue.Queue()

    def say(line=""):
        status.configure(state="normal")
        status.insert("end", line.rstrip("\n") + "\n")
        status.see("end")
        status.configure(state="disabled")

    def clear_status():
        status.configure(state="normal")
        status.delete("1.0", "end")
        status.configure(state="disabled")

    def on_target_change(_v=None):
        use_muS = target_var.get() == "theta_sweep"
        prime_button.configure(state="normal" if use_muS else "disabled")
        start_menu.configure(state="normal" if use_muS else "disabled")
        color_menu.configure(state="normal" if use_muS else "disabled")
        buttons["预览"].configure(state="normal" if use_muS and not state.get("previewing") else "disabled")
        ent = entries["muS"]
        ent.configure(state="normal" if use_muS else "disabled")
        if not use_muS:
            vars_num["muS"].set("")

    target_var.trace_add("write", lambda *_: on_target_change())

    def on_clear():
        for v in vars_num.values():
            v.set("")
        # 复选框不是「输入值」而是「初始勾选状态」, 清空时恢复配置页设定
        cfg_now = core.config_load()
        for k, v in vars_bool.items():
            v.set(bool(cfg_now.get(k, False)))
        start_var.set("自动起步")
        color_var.set("yellow-blue")
        out_var.set("")
        on_target_change()
        clear_status()
        say("已清空。留空 = 不输入该参数；输出文件夹名留空 = 按默认规则命名。")
        say("详细规则见「使用文档」。")

    def get_request():
        cfg = core.config_load()
        inp = {k: v.get() for k, v in vars_num.items()}
        inp.update({k: bool(v.get()) for k, v in vars_bool.items()})
        inp["outDirName"] = out_var.get()
        inp["startMode"] = start_labels[start_var.get()]
        inp["fieldColors"] = color_var.get()
        return core.build_args(cfg, inp, target_var.get())

    def on_run():
        if state["running"]:
            return
        try:
            b = get_request()
        except ValueError as e:
            clear_status()
            say("输入有误: %s" % e)
            return

        target = b["target"]
        state["running"] = True
        buttons["运行"].configure(state="disabled")
        clear_status()
        say("目标: %s" % target)
        say(b["summary"])
        say("输出: %s" % b["outdir"])
        say("正在运行，请稍候 …")
        say("-" * 60)

        def worker():
            # 子线程绝不直接碰 Tk 控件: 只往队列里放消息, 由主线程 poll() 取.
            cmd = core.backend_command(target, b["args"])
            lines = []
            try:
                p = subprocess.Popen(cmd, **ui.popen_kwargs())
                for line in p.stdout:
                    lines.append(line.rstrip("\n"))
                    q.put(("line", line))
                p.wait()
                rc = p.returncode
            except Exception as e:
                rc = 1
                msg = "启动失败: %s\n" % e
                lines.append(msg.strip())
                q.put(("line", msg))
            q.put(("done", (rc, lines, b)))

        threading.Thread(target=worker, daemon=True).start()

    def finish(rc, lines, b):
        state["running"] = False
        buttons["运行"].configure(state="normal")
        state["last_outdir"] = b["outdir"]
        if rc == 0 and b["target"] == "theta_sweep":
            state["last_motion_dir"] = b["outdir"]
        # windowed exe 下管道可能为空, 回落读 run.log
        if not lines:
            log = os.path.join(b["outdir"], "run.log")
            if os.path.isfile(log):
                try:
                    with open(log, "r", encoding="utf-8", errors="replace") as f:
                        for line in f:
                            say(line)
                except OSError:
                    pass
        say("-" * 60)
        try:
            pngs = [f for f in os.listdir(b["outdir"]) if f.endswith(".png")]
            n = len(pngs)
            has_json = os.path.isfile(os.path.join(b["outdir"], "params.json"))
        except OSError:
            n, has_json = 0, False
        if rc == 0:
            say("完成: %d 张图%s  ->  %s"
                % (n, " + params.json" if has_json else "", b["outdir"]))
        else:
            say("运行失败 (退出码 %d)。请检查上面的错误信息。" % rc)

    def on_preview():
        try:
            b = get_request()
        except Exception:
            say("绘图失败")
            return
        state["previewing"] = True
        buttons["预览"].configure(state="disabled")
        say("正在生成基准草图 …")

        def worker():
            images = None
            try:
                with tempfile.TemporaryDirectory(prefix="theta_preview_") as tmp:
                    args = b["args"][:-2] + ["--preview", "-o", tmp]
                    result = subprocess.run(core.backend_command("theta_sweep", args),
                                            **ui.popen_kwargs())
                    if result.returncode == 0:
                        images = [(Path(tmp) / ("01_baseline_" + kind + ".png")).read_bytes()
                                  for kind in ("energy", "phase")]
            except Exception:
                pass
            q.put(("preview", images))

        threading.Thread(target=worker, daemon=True).start()

    def on_view():
        from tkinter import filedialog
        from motion_plot import open_viewer
        path = state["last_motion_dir"]
        if not path or not os.path.isfile(os.path.join(path, "params.json")):
            path = filedialog.askdirectory(parent=w, title="选择主图集输出目录")
        if path:
            try:
                open_viewer(w, path)
            except Exception:
                say("绘图失败")

    def poll():
        """主线程定时取队列, 唯一接触 Tk 控件的地方."""
        if not w.winfo_exists():
            return
        try:
            while True:
                kind, payload = q.get_nowait()
                if kind == "line":
                    say(payload)
                elif kind == "done":
                    finish(*payload)
                elif kind == "preview":
                    state["previewing"] = False
                    on_target_change()
                    try:
                        if payload is None:
                            raise ValueError("preview failed")
                        ui.preview_images(w, payload)
                    except Exception:
                        say("绘图失败")
        except queue.Empty:
            pass
        w.after(60, poll)

    buttons["运行"].configure(command=on_run)
    buttons["清空"].configure(command=on_clear)
    buttons["预览"].configure(command=on_preview)
    buttons["交互图"].configure(command=on_view)
    buttons["使用文档"].configure(command=lambda: ui.help_window(w))
    buttons["打开输出目录"].configure(
        command=lambda: ui.open_dir(state["last_outdir"]))

    on_target_change()
    on_clear()
    w.after(60, poll)
    return w
