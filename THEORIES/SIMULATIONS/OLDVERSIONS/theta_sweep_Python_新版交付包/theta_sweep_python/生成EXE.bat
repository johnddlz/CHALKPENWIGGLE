@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === 生成独立 exe（PyInstaller，首次约需 1-3 分钟）===
where py >nul 2>nul
if errorlevel 1 (set PY=python) else (set PY=py)
echo 使用解释器（装依赖与打包必须是同一个）：
%PY% -c "import sys;print('  '+sys.executable)"
echo 正在把依赖装到上面这个解释器 ...
%PY% -m pip install -r requirements.txt pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
  echo 依赖安装失败：请检查网络，或去掉 -i 后的镜像地址重试。
  pause
  exit /b 1
)
echo 清理旧产物 ...
if exist dist rmdir /s /q dist
if exist _pyibuild rmdir /s /q _pyibuild
%PY% build_exe.py
if errorlevel 1 (
  echo 打包失败，请按上方提示处理（常见原因：解释器不一致 / 缺 scipy）。
  pause
  exit /b 1
)
echo.
echo 产物在 dist\ 目录，双击 theta_sweep_gui.exe 即可运行。
echo 建议先验证：dist\theta_sweep_gui.exe --run-cli theta_sweep -o "%TEMP%\ts_smoke"
pause
