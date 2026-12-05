@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo theta_sweep 图形界面 - 正在检查依赖 ...
python -c "import numpy, scipy, matplotlib, PIL, tkinter" >nul 2>nul
if errorlevel 1 (
  echo 缺少运行依赖，正在安装（需要联网）...
  pip install -r requirements.txt
)
where pythonw >nul 2>nul
if errorlevel 1 (
  python theta_sweep_gui.py
) else (
  start "" pythonw theta_sweep_gui.py
)
