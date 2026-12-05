#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ts_gui_backend.py -- CLI 后端 (由入口的 --run-cli 分支调用, 不创建窗口).

GUI 点「运行」时并不在当前进程里画图, 而是启动一个子进程:

    python theta_sweep_gui.py --run-cli theta_sweep --mu 0.55 -o <dir>
    (打包成 exe 后: theta_sweep_gui.exe --run-cli theta_sweep ...)

这样做有三个好处:
  1. 每次运行都是干净的进程, 不会残留 matplotlib 状态 / 图窗;
  2. GUI 主线程不阻塞, 可以实时回显 stdout;
  3. 配置默认值可以在子进程里 patch DEFAULTS, 而【不进入命令行参数】,
     于是给定规则 given / 智能 w0 / 输出目录默认命名完全不受污染.

stdout 会同时写一份到 <outdir>/run.log. 这样即使打包成 --windowed 的 exe
(PyInstaller 下 sys.stdout 可能为 None), 运行记录也不会丢失, GUI 仍能读取.
"""

import os
import sys


class _Tee(object):
    """把 print 同时写到多个流 (忽略失效的流)."""

    def __init__(self, *streams):
        self.streams = [s for s in streams if s is not None]

    def write(self, s):
        for st in self.streams:
            try:
                st.write(s)
                st.flush()
            except Exception:
                pass
        return len(s)

    def flush(self):
        for st in self.streams:
            try:
                st.flush()
            except Exception:
                pass

    def isatty(self):
        return False


def _outdir_from(args):
    for i, a in enumerate(args):
        if a in ("-o", "--outdir") and i + 1 < len(args):
            return os.path.abspath(args[i + 1])
    return None


def run(target, args):
    """执行一次绘图; 返回进程退出码 (0 成功)."""
    import ts_gui_core as core

    if target not in ("theta_sweep", "theta_f2"):
        raise ValueError("未知绘图目标: %s" % target)
    args = list(args)

    # 1) 注入配置默认基准 (patch DEFAULTS, 不进命令行 / 不影响 given)
    cfg = core.config_load()
    core.apply_config(cfg)

    # 2) 准备 stdout: 保留原流 + 写一份日志
    outdir = _outdir_from(args)
    logf = None
    if outdir:
        try:
            os.makedirs(outdir, exist_ok=True)
            logf = open(os.path.join(outdir, "run.log"), "w", encoding="utf-8")
        except OSError:
            logf = None
    orig_out, orig_err = sys.stdout, sys.stderr
    sys.stdout = _Tee(orig_out, logf)
    sys.stderr = _Tee(orig_err, logf)

    try:
        # 3) 用 sys.argv 驱动绘图程序的 argparse (完全等价于命令行直接调用)
        sys.argv = [target + ".py"] + args
        if target == "theta_sweep":
            import theta_sweep
            theta_sweep.main()
        else:
            import theta_f2
            theta_f2.main()
        rc = 0
    except SystemExit as e:
        rc = int(e.code) if e.code else 0
    except Exception as e:
        import traceback
        traceback.print_exc()
        print("运行失败: %s: %s" % (type(e).__name__, e))
        rc = 1
    finally:
        try:
            sys.stdout.flush()
            sys.stderr.flush()
        except Exception:
            pass
        sys.stdout, sys.stderr = orig_out, orig_err
        if logf is not None:
            try:
                logf.close()
            except Exception:
                pass
    return rc


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print("用法: python ts_gui_backend.py <theta_sweep|theta_f2> <绘图参数...>")
        sys.exit(2)
    sys.exit(run(a[0], a[1:]))
