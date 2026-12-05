@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo theta_sweep 图形界面 - 正在检查依赖 ...
where py >nul 2>nul
if errorlevel 1 (set PY=python) else (set PY=py)
%PY% -c "import numpy, scipy, matplotlib, PIL, tkinter" >nul 2>nul
if errorlevel 1 (
  echo 缺少运行依赖，正在安装（需要联网）...
  %PY% -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
)
echo 使用解释器：
%PY% -c "import sys;print(sys.executable)"
%PY% theta_sweep_gui.py
