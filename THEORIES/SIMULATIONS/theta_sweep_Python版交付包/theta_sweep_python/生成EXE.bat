@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === 生成独立 exe（PyInstaller，首次约需 1-3 分钟）===
python -c "import numpy, scipy, matplotlib, PIL" >nul 2>nul
if errorlevel 1 pip install -r requirements.txt
python -c "import PyInstaller" >nul 2>nul
if errorlevel 1 (
  echo 正在安装 PyInstaller（需要联网）...
  pip install pyinstaller
)
python build_exe.py
echo.
echo 产物在 dist\ 目录，双击 theta_sweep_gui.exe 即可运行。
pause
