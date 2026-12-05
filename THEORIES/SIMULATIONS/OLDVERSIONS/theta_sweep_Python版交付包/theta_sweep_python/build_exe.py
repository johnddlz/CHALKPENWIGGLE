#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_exe.py -- 一键把图形界面打包成独立可执行程序 (需要 PyInstaller).

    python build_exe.py                  # 默认 --onefile --windowed
    python build_exe.py --onedir         # 目录版, 启动更快
    python build_exe.py --console        # 保留控制台窗口 (调试 stdout 用)
    python build_exe.py --install        # 自动 pip install pyinstaller

产物在 dist/ :
    Windows : dist/theta_sweep_gui.exe
    Linux   : dist/theta_sweep_gui      (需同目录下的依赖文件)

注意:
  * PyInstaller 【不能交叉编译】. 要 Windows 的 .exe 就在 Windows 上跑本脚本;
    在 Linux 上跑出来的只能是 Linux 可执行文件.
  * 打包后双击 exe 即可打开启动台; 同一个 exe 带 --run-cli 时充当绘图后端,
    所以 GUI 里点「运行」仍然可用, 不需要第二个 exe.
  * 本脚本会把两份 .md 文档与 baseline 预览图复制到 exe 同目录, 同时用
    --add-data 附加一份, 保证「使用文档」和「预览」按钮在解压任意位置都能用.
"""

import os
import sys
import shutil
import argparse
import importlib.util
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = "theta_sweep_gui.py"
HIDDEN = [
    "ts_gui_core", "ts_gui_backend", "ts_gui_ui",
    "theta_sweep_run_gui", "theta_sweep_config_gui",
    "theta_sweep", "theta_f2",
    "scipy.integrate", "scipy._lib", "numpy", "PIL.ImageTk",
    "matplotlib.backends.backend_agg",
]
RESOURCES = ["GUI_使用文档.md", "GUI_调用流程.md"]
PREVIEW = os.path.join("sweep_default", "01_baseline.png")


def ensure_pyinstaller(do_install):
    if importlib.util.find_spec("PyInstaller") is not None:
        return True
    print("未检测到 PyInstaller。")
    if not do_install:
        print("请先执行:  pip install pyinstaller")
        print("或运行:    python build_exe.py --install")
        return False
    print("正在安装 PyInstaller …")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install",
                               "pyinstaller"])
    except Exception as e:
        print("安装失败: %s" % e)
        print("请手动执行 pip install pyinstaller (需要联网一次)。")
        return False
    return importlib.util.find_spec("PyInstaller") is not None


def main():
    ap = argparse.ArgumentParser(description="打包 theta_sweep 图形界面为 exe")
    ap.add_argument("--onedir", action="store_true", help="目录版 (启动更快)")
    ap.add_argument("--console", action="store_true", help="保留控制台窗口")
    ap.add_argument("--install", action="store_true", help="自动安装 PyInstaller")
    ap.add_argument("--name", default="theta_sweep_gui")
    a = ap.parse_args()

    if not os.path.isfile(os.path.join(HERE, ENTRY)):
        print("错误: 未找到入口 %s, 请在解压目录内运行本脚本。" % ENTRY)
        return 2
    if not ensure_pyinstaller(a.install):
        return 2

    dist = os.path.join(HERE, "dist")
    work = os.path.join(HERE, "_pyibuild")
    sep = os.pathsep
    cmd = [
        sys.executable, "-m", "PyInstaller", "--noconfirm",
        "--onedir" if a.onedir else "--onefile",
        "--console" if a.console else "--windowed",
        "--name", a.name,
        "--distpath", dist, "--workpath", work, "--specpath", work,
        "--collect-data", "matplotlib",
    ]
    for h in HIDDEN:
        cmd += ["--hidden-import", h]
    # 源路径必须绝对: PyInstaller 会按 spec 文件目录解析相对路径
    for r in RESOURCES:
        src = os.path.join(HERE, r)
        if os.path.isfile(src):
            cmd += ["--add-data", src + sep + "."]
        else:
            print("提示: 资源不存在, --add-data 跳过 %s" % r)
    src_png = os.path.join(HERE, PREVIEW)
    if os.path.isfile(src_png):
        cmd += ["--add-data", src_png + sep + "sweep_default"]
    cmd.append(ENTRY)

    print("打包命令:")
    print("  " + " ".join(cmd))
    print("正在打包 (首次约需 1–3 分钟) …")
    try:
        subprocess.check_call(cmd, cwd=HERE)
    except Exception as e:
        print("打包失败: %s" % e)
        return 1

    # exe 同目录也放一份资源, 便于用户直接看到/修改
    target = os.path.join(dist, a.name) if a.onedir else dist
    os.makedirs(target, exist_ok=True)
    for r in RESOURCES:
        src = os.path.join(HERE, r)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(target, r))
    src_png = os.path.join(HERE, PREVIEW)
    if os.path.isfile(src_png):
        d = os.path.join(target, "sweep_default")
        os.makedirs(d, exist_ok=True)
        shutil.copy2(src_png, os.path.join(d, "01_baseline.png"))

    exe = os.path.join(target, a.name + (".exe" if os.name == "nt" else ""))
    print("")
    print("打包完成 -> %s" % target)
    if os.path.isfile(exe):
        print("可执行文件: %s" % exe)
    else:
        print("可执行文件应位于上述目录 (文件名 %s)" % a.name)
    print("双击即可打开启动台; 配置文件写在用户配置目录, 可写。")
    print("若「使用文档」或「预览」找不到, 把两份 .md 与 sweep_default/ ")
    print("复制到 exe 同目录即可。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
