#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
theta_sweep_gui.py -- 【唯一入口】theta_sweep 图集的图形界面启动台.

两种运行方式 (同一个文件, 打包成 .exe 后依然成立):

  1) 直接运行 / 双击 exe        -> 打开下面的启动台窗口
       python theta_sweep_gui.py
  2) 带 --run-cli               -> 不窗口, 作为绘图后端执行 (GUI 内部调用)
       python theta_sweep_gui.py --run-cli theta_sweep --mu 0.55 -o OUT
       theta_sweep_gui.exe      --run-cli theta_f2      -o OUT

启动台只做选择, 不含任何绘图逻辑:
    「输入参数并运行」 -> theta_sweep_run_gui.open_window()
    「配置默认值」     -> theta_sweep_config_gui.open_window()
    「使用文档」       -> ts_gui_ui.help_window()
    「baseline 预览」  -> ts_gui_ui.preview_window()

调用链与同步规则见 GUI_调用流程.md.
"""

import sys
import os


# ------------------------------------------------------------------ CLI 后端
def run_cli(argv):
    import ts_gui_backend as backend
    if not argv:
        print("用法: theta_sweep_gui --run-cli <theta_sweep|theta_f2> <绘图参数...>")
        return 2
    return backend.run(argv[0], argv[1:])


# ------------------------------------------------------------------ 启动台
def launch():
    import tkinter as tk
    import ts_gui_core as core
    import ts_gui_ui as ui

    cfg = core.config_load()          # 首次运行自动写出配置文件
    sync = core.check_sync()          # 参数表与绘图程序是否一致

    root = tk.Tk()
    root.title("theta_sweep · 图形界面")
    root.resizable(False, False)
    ui.center(root, 480, 320)

    frm = tk.Frame(root, padx=18, pady=14)
    frm.pack(fill="both", expand=True)

    tk.Label(frm, text="theta_sweep 图集 · 图形界面",
             font=("TkDefaultFont", 14, "bold"), anchor="w").pack(fill="x")
    tk.Label(frm, text="选择要进行的操作（绘图由 theta_sweep / theta_f2 完成）",
             font=("TkDefaultFont", 9), fg="#595959", anchor="w").pack(fill="x", pady=(2, 14))

    def open_run():
        import theta_sweep_run_gui
        theta_sweep_run_gui.open_window(root)

    def open_config():
        import theta_sweep_config_gui
        theta_sweep_config_gui.open_window(root)

    btns = [
        ("输入参数并运行", open_run),
        ("配置默认值", open_config),
    ]
    for text, cb in btns:
        b = tk.Button(frm, text=text, height=2, font=("TkDefaultFont", 11),
                      command=cb)
        b.pack(fill="x", pady=4)

    row = tk.Frame(frm)
    row.pack(fill="x", pady=(6, 12))
    tk.Button(row, text="使用文档", height=2, width=20,
              command=lambda: ui.help_window(root)).pack(side="left", expand=True,
                                                          fill="x", padx=(0, 4))
    tk.Button(row, text="baseline 预览", height=2, width=20,
              command=lambda: ui.preview_window(root, cfg)).pack(side="left",
                                                                 expand=True,
                                                                 fill="x",
                                                                 padx=(4, 0))

    sync_txt = ("参数表: " + sync["message"]) if sync["ok"] \
        else ("【需同步】" + sync["message"] + " —— 请更新 ts_gui_core.py 的 SPEC")
    info = tk.Label(frm, justify="left", anchor="w", fg="#4d4d4d",
                    font=("TkDefaultFont", 8), wraplength=440,
                    text=("配置: %s\n%s\n调用流程: GUI_调用流程.md"
                          % (core.config_path(), sync_txt)))
    info.pack(fill="x", side="bottom", pady=(8, 0))

    root.mainloop()
    return 0


# ------------------------------------------------------------------ 入口
def main():
    # PyInstaller --windowed 下 sys.stdout/stderr 可能为 None, 先兜底
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w")
    if len(sys.argv) == 3 and sys.argv[1] == "--view":
        import tkinter as tk
        from motion_plot import open_viewer
        root = tk.Tk()
        root.withdraw()
        try:
            window = open_viewer(root, sys.argv[2])
        except Exception as error:
            print("绘图失败", error)
            from tkinter import messagebox
            messagebox.showerror("theta_sweep", "绘图失败", parent=root)
            root.destroy()
            return 1
        window.protocol("WM_DELETE_WINDOW", root.destroy)
        root.mainloop()
        return 0
    if "--run-cli" in sys.argv:
        i = sys.argv.index("--run-cli")
        return run_cli(sys.argv[i + 1:])
    return launch()


if __name__ == "__main__":
    sys.exit(main())
