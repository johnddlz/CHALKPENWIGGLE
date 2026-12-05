@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === theta_sweep 依赖安装 ===
where py >nul 2>nul
if errorlevel 1 (set PY=python) else (set PY=py)
echo 使用解释器：
%PY% -c "import sys;print('  '+sys.executable)"
%PY% -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple
%PY% -m pip install -r requirements.txt pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
  echo 安装失败：请检查网络，或去掉 -i 后的镜像地址改用官方源重试。
  pause
  exit /b 1
)
%PY% -c "import numpy, scipy, matplotlib, PIL, tkinter, PyInstaller; print('依赖检查 OK')"
echo.
echo 依赖已就绪：双击 启动GUI.bat 打开界面，双击 生成EXE.bat 生成 dist\theta_sweep_gui.exe
echo 若打包出的 exe 报 No module named scipy，先运行：%PY% build_exe.py --check
pause
