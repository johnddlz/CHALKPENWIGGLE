#!/usr/bin/env bash
# Linux / macOS: 免打包直接启动图形界面
set -e
cd "$(dirname "$0")"
python3 -c 'import numpy, scipy, matplotlib, PIL, tkinter' 2>/dev/null || {
  echo "缺少依赖，正在安装 ..."
  pip3 install -r requirements.txt
}
exec python3 theta_sweep_gui.py
