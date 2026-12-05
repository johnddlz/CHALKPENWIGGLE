# theta_sweep Python 版 · 依赖包信息与 cmd 安装命令

> 适用：`theta_sweep_python/`（纯 Python 图形界面交付包，不含 `.m` 文件）。  
> **如果只是运行已经打包好的 `dist/theta_sweep_gui.exe`，目标电脑什么都不用装**，直接双击即可；  
> 本文是给「要自己装依赖 / 要自己生成 exe」的电脑看的。

---

## 1. 需要哪些软件（包信息一览）

| 软件 / 包                             | 作用                             | 是否必须         | 本包要求的版本                  | 查询到的最新稳定版   | 该最新版对 Python 的要求 | 获取方式                                                                               |
| ---------------------------------- | ------------------------------ | ------------ | ------------------------ | ----------- | ---------------- | ---------------------------------------------------------------------------------- |
| **Python 3.12（64 位）**              | 解释器；自带 `tkinter` 图形界面库         | 必须（生成 exe 时） | `>=3.9`，**推荐 3.12 64 位** | 3.12.x      | —                | [python.org 下载页](https://www.python.org/downloads/windows/)                        |
| `numpy`                            | 数值数组、向量化求根                     | 必须           | `>=1.24`                 | 2.5.5       | `>=3.12`         | pip                                                                                |
| `scipy`                            | `solve_ivp` / `brentq` 微分方程与求根 | 必须           | `>=1.10`                 | 1.18.1      | `>=3.12`         | pip                                                                                |
| `matplotlib`                       | 绘制 11 张 / 9 张 PNG              | 必须           | `>=3.7`                  | 3.11.2      | `>=3.11`         | pip                                                                                |
| `Pillow`（导入名 `PIL`）                | GUI 里显示 baseline 预览图           | 必须（用界面时）     | `>=9.0`                  | 13.0.0      | `>=3.11`         | pip                                                                                |
| `tkinter`                          | 三窗口界面                          | 必须（用界面时）     | 随 Python 自带              | 随 Python 自带 | —                | **不要 pip 装**；Windows 安装时勾选 `tcl/tk and IDLE`；Linux 用 `sudo apt install python3-tk` |
| **PyInstaller**（导入名 `PyInstaller`） | 把界面打成独立 `.exe`                 | 仅生成 exe 时需要  | 无下限，建议 6.x               | 6.22.3      | `>=3.8, <3.16`   | pip                                                                                |

补充说明：

- 上表「最新稳定版」是本次查询 PyPI 的结果，仅用于核对；**下面的命令不锁版本号**，  
  `pip` 会按你本机 Python 版本自动挑选兼容的最高版本。装 Python 3.9/3.10/3.11 时，  
  `numpy`/`scipy` 会自动回退到兼容的旧版，功能不受影响；装 **3.12** 可直接用上全套最新版。
- `requirements.txt` 里已写好运行依赖（`numpy>=1.24`、`scipy>=1.10`、  
  `matplotlib>=3.7`、`Pillow>=9.0`），**不含** `pyinstaller`（只在打包时才需要）。
- 实际下载的 wheel 还会自动带上这些间接依赖：`contourpy`、`cycler`、`fonttools`、  
  `kiwisolver`、`packaging`、`pyparsing`、`python-dateutil`、`six`、  
  `altgraph`、`pyinstaller-hooks-contrib`、`packaging`、`pefile` 等，**无需手动安装**。
- Windows 上生成的 exe 依赖 **Microsoft Visual C++ 运行库**，Win10/11 一般已自带；  
  若目标机报缺 `VCRUNTIME140.dll`，装 [最新 VC++ Redistributable](https://learn.microsoft.com/cpp/windows/latest-supported-vc-redist) 即可。
- Windows 官方 Python 安装包请务必勾选 **「Add Python to PATH」** 和 **「tcl/tk and IDLE」**。

单包下载页面（想手动下 wheel 时用）：  
[numpy](https://pypi.org/project/numpy/#files) · [scipy](https://pypi.org/project/scipy/#files) ·  
[matplotlib](https://pypi.org/project/matplotlib/#files) · [Pillow](https://pypi.org/project/Pillow/#files) ·  
[pyinstaller](https://pypi.org/project/pyinstaller/#files)

---

## 2. cmd 命令行（推荐，复制即用）

**打开方式**：解压 `theta_sweep_Python版交付包.zip`，进入 `theta_sweep_python` 文件夹，  
在地址栏输入 `cmd` 回车，就在当前目录打开了命令提示符。逐行执行：

```bat
:: 0. 确认 Python 可用（应显示 Python 3.9 以上）
py --version

:: 1. 升级 pip
py -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple

:: 2. 一次装齐运行依赖 + 打包工具（清华镜像，国内更快）
py -m pip install -r requirements.txt pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple

:: 3. 验证全部装好
py -c "import numpy, scipy, matplotlib, PIL, tkinter, PyInstaller; print('依赖检查 OK')"

:: 4. 打开界面 / 生成 exe（二选一或都做）
py theta_sweep_gui.py
py build_exe.py
```

> 若 `py` 提示「不是内部或外部命令」，把上面所有 `py` 换成 `python` 再执行  
> （说明安装时没装 py 启动器，但 Python 本体在 PATH 里）。  
> 公司网络连不上镜像时，去掉 `-i https://pypi.tuna.tsinghua.edu.cn/simple` 用官方源；  
> 或换 `https://mirrors.aliyun.com/pypi/simple/`。

**已经做好的一键脚本**（在包目录里）：

```bat
安装依赖.bat        :: 自动完成上面 1–3 步
启动GUI.bat        :: 检查依赖后打开启动台（缺依赖会自动装）
生成EXE.bat        :: 检查依赖 + 自动装 pyinstaller + 打包
```

### 只要能跑界面、不想装 PyInstaller

```bat
py -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
py theta_sweep_gui.py
```

### 只装打包工具（依赖已装好时）

```bat
py -m pip install pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple
py build_exe.py --console        :: 保留控制台，方便看调试输出
py build_exe.py --onedir         :: 目录版，启动更快
```

`build_exe.py` 产物在 `dist\`：Windows 为 `theta_sweep_gui.exe`（默认  
`--onefile --windowed`）。**把整个 `dist` 文件夹拷走**，同目录的两份 `.md` 与  
`sweep_default\01_baseline.png` 是「使用文档」「预览」按钮要用的，别只拷 exe。

> PyInstaller **不能跨平台编译**：在 Windows 上跑才得到 `.exe`；在 Linux 上跑只能得到  
> Linux 可执行文件。生成一次之后，别的 Windows 电脑无需安装本文任何软件。

---

## 3. 离线下载（先把包下到本地，再拷到无网电脑装）

在有网的电脑上，同样在 `theta_sweep_python` 目录打开 cmd：

```bat
:: 3.1 把所有 whl 下载到 wheels 文件夹（含 pyinstaller 及其间接依赖）
py -m pip download -d wheels --only-binary=:all: -r requirements.txt pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple

:: 3.2 把整个包目录（含 wheels）拷到目标电脑后，离线安装
py -m pip install --no-index --find-links=wheels -r requirements.txt pyinstaller
```

注意：离线电脑的 Python **大版本和位数要与下载时一致**（如都是 3.12 64 位），  
否则 wheel 不兼容。先在有网电脑执行 `py -c "import sys;print(sys.version)"` 记下版本。

---

## 4. 常见问题

| 现象                            | 处理                                                                         |
| ----------------------------- | -------------------------------------------------------------------------- |
| `'py' 不是内部或外部命令`              | 换用 `python`；或重装 Python 并勾选 **Add Python to PATH**                          |
| `No module named tkinter`     | Windows：重装 Python 勾选 `tcl/tk and IDLE`；Linux：`sudo apt install python3-tk` |
| `No module named PyInstaller` | 执行 `py -m pip install pyinstaller`，或双击 `生成EXE.bat`                         |
| 下载慢 / 超时                      | 用 `-i https://pypi.tuna.tsinghua.edu.cn/simple`，或加 `--timeout 60`          |
| 装完 `import numpy` 仍报错         | 32 位 Python 与 64 位 wheel 混装；统一用 64 位 Python                                |
| exe 双击没反应                     | 用 `py build_exe.py --console` 重打一版看报错；或检查是否被杀毒软件拦截                         |
| exe 在别的电脑提示缺 DLL              | 目标机安装 VC++ 运行库（见第 1 节）                                                     |
| 「使用文档」「预览」按钮打不开               | 把两份 `.md` 与 `sweep_default\01_baseline.png` 复制到 exe 同目录                    |

---

## 5. 附：`安装依赖.bat` 的内容

包内已附同名脚本，内容与下面一致，可直接双击，无需手敲：

```bat
@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === theta_sweep 依赖安装 ===
where py >nul 2>nul
if errorlevel 1 (set PY=python) else (set PY=py)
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
pause
```
