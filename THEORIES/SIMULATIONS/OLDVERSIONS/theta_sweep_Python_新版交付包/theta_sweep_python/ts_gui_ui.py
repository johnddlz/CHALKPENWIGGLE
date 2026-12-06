#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ts_gui_ui.py -- tkinter 窗口辅助层 (三个界面共用, 不含任何绘图逻辑).

提供: 窗口居中、轻量 Tooltip、使用文档只读窗口、baseline PNG 预览窗口、
      目录/文件浏览、打开系统文件管理器.
只用标准库 tkinter + Pillow (预览图缩放), 保证跨平台与 PyInstaller 兼容.
"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import filedialog


def center(win, w, h):
    """把窗口摆到屏幕中央."""
    try:
        win.update_idletasks()
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        x, y = max(0, (sw - w) // 2), max(0, (sh - h) // 2)
        win.geometry("%dx%d+%d+%d" % (w, h, x, y))
    except Exception:
        pass


class Tooltip(object):
    """悬停提示: 运行页只标变量名, 含义全部放这里, 不占页面空间."""

    def __init__(self, widget, text):
        self.widget, self.text, self.tip = widget, text, None
        widget.bind("<Enter>", self._show)
        widget.bind("<Leave>", self._hide)

    def _show(self, _event=None):
        if self.tip or not self.text:
            return
        try:
            x = self.widget.winfo_rootx() + 12
            y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
            self.tip = tk.Toplevel(self.widget)
            self.tip.wm_overrideredirect(True)
            self.tip.wm_geometry("+%d+%d" % (x, y))
            tk.Label(self.tip, text=self.text, justify="left",
                     background="#ffffe0", relief="solid", borderwidth=1,
                     font=("TkDefaultFont", 9), padx=6, pady=4).pack()
        except Exception:
            self.tip = None

    def _hide(self, _event=None):
        if self.tip is not None:
            try:
                self.tip.destroy()
            except Exception:
                pass
            self.tip = None


def help_window(parent):
    """独立的只读使用文档窗口 (内容直接读 GUI_使用文档.md)."""
    import ts_gui_core as core
    w = tk.Toplevel(parent)
    w.title("使用文档 · GUI_使用文档.md")
    center(w, 780, 580)
    frame = tk.Frame(w)
    frame.pack(fill="both", expand=True)
    sb = tk.Scrollbar(frame)
    sb.pack(side="right", fill="y")
    txt = tk.Text(frame, wrap="word", yscrollcommand=sb.set,
                  font=("TkDefaultFont", 10), padx=10, pady=8)
    txt.pack(side="left", fill="both", expand=True)
    sb.config(command=txt.yview)
    txt.insert("1.0", core.help_text())
    txt.configure(state="disabled")
    tk.Button(w, text="关闭", command=w.destroy, width=12).pack(pady=6)
    return w


def preview_window(parent, cfg=None):
    """baseline PNG 独立预览窗口."""
    import ts_gui_core as core
    p = core.preview_file(cfg)
    w = tk.Toplevel(parent)
    w.title("baseline 预览")
    if not os.path.isfile(p):
        tk.Label(w, text="未找到预览图:\n%s\n\n可在「配置默认值」里设置预览图路径。"
                 % p, justify="left", padx=16, pady=16).pack()
        tk.Button(w, text="关闭", command=w.destroy, width=12).pack(pady=8)
        return w
    try:
        from PIL import Image, ImageTk
        img = Image.open(p).convert("RGB")
        img.thumbnail((940, 660))
        photo = ImageTk.PhotoImage(img)
        lbl = tk.Label(w, image=photo)
        lbl.image = photo            # 保持引用, 防止被 GC
        lbl.pack(padx=8, pady=8)
        center(w, min(960, img.width + 20), min(700, img.height + 60))
    except Exception as e:
        tk.Label(w, text="无法打开预览图: %s" % e, padx=16, pady=16).pack()
    tk.Button(w, text="关闭", command=w.destroy, width=12).pack(pady=6)
    return w


def preview_images(parent, images):
    """Display the two drafts created by the isolated plotting process."""
    from io import BytesIO
    from tkinter import ttk
    from PIL import Image, ImageTk

    photos = []
    for data in images:
        with Image.open(BytesIO(data)) as source:
            im = source.convert("RGB")
            im.thumbnail((950, 650))
            photos.append(im)
    window = tk.Toplevel(parent)
    window.title("本次参数 · 基准草图")
    tabs = ttk.Notebook(window)
    tabs.pack(fill="both", expand=True)
    for label, im in zip(("能量图", "相图"), photos):
        photo = ImageTk.PhotoImage(im, master=window)
        panel = tk.Label(tabs, image=photo)
        panel.image = photo
        tabs.add(panel, text=label)


def browse_dir(var):
    d = filedialog.askdirectory(title="选择输出根目录")
    if d:
        var.set(d)


def browse_file(var):
    f = filedialog.askopenfilename(
        title="选择预览图片",
        filetypes=[("PNG 图片", "*.png"), ("所有文件", "*.*")])
    if f:
        var.set(f)


def open_dir(path):
    """在系统文件管理器里打开目录."""
    if not path:
        return
    if not os.path.isdir(path):
        path = os.path.dirname(os.path.abspath(path))
    try:
        if sys.platform.startswith("win"):
            os.startfile(path)                       # noqa: S606 (Windows only)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
    except Exception:
        pass


def popen_kwargs():
    """GUI 启动绘图子进程的参数; Windows 下避免弹出多余控制台窗口."""
    kw = dict(stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
              text=True, encoding="utf-8", errors="replace", bufsize=1)
    if os.name == "nt":
        kw["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    return kw
