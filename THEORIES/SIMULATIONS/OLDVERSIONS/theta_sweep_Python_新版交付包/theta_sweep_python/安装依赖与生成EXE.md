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
| `matplotlib`                       | 绘制主图集与 f2 PNG              | 必须           | `>=3.7`                  | 3.11.2      | `>=3.11`         | pip                                                                                |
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

> **必须在包目录里执行**，因为 `-r requirements.txt` 和 `py build_exe.py` 都按「当前目录」找文件。
> 以管理员身份打开 cmd 时默认停在 `C:\Windows\System32`，这两条会报
> `Could not open requirements file` / `can't open file`；**安装依赖不需要管理员权限**，普通 cmd 即可。
> 若坚持用管理员 cmd：先 `cd /d "<解压目录>\theta_sweep_python"`，或直接双击
> `安装依赖.bat`（脚本内 `cd /d "%~dp0"` 会自动切到自身所在目录，与你在哪打开 cmd 无关）。
> 也可改用下面「方案 B」的不依赖当前目录写法。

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

**方案 B：不在包目录 / 用管理员 cmd 也能跑**（把 `<解压目录>` 换成实际路径）：

```bat
:: 前两条 pip 与工作目录无关，可原样执行
py -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple
py -m pip install numpy scipy matplotlib Pillow pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple
py -c "import numpy, scipy, matplotlib, PIL, tkinter, PyInstaller; print('依赖检查 OK')"

:: 打包脚本给绝对路径即可（脚本按自身位置定位资源，dist 仍落在包目录）
py "<解压目录>\theta_sweep_python\build_exe.py"
```

说明：显式列出包名可替代 `-r requirements.txt`（装到的是满足下限的最新版，效果等价）；
`build_exe.py` 内部用 `os.path.dirname(__file__)` 定位入口、文档与 `dist/`，所以从任意目录
用绝对路径调用都正常。GUI 的资源定位（`app_root()`）同样基于程序文件所在目录，
所以也能从任意目录启动：`py "<解压目录>\theta_sweep_python\theta_sweep_gui.py"`；
绘图输出目录固定在脚本所在目录，不会落到 cmd 的当前目录。
当然，先 `cd /d` 到包目录最省事，或直接双击 `安装依赖.bat` / `启动GUI.bat`。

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
`sweep_default\01_baseline_energy.png` 是「使用文档」「预览」按钮要用的，别只拷 exe。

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
| 管理员 cmd 里 `Could not open requirements file` / `can't open file 'build_exe.py'` | 默认在 `C:\Windows\System32`，先 `cd /d "<解压目录>\theta_sweep_python"`，或用本文方案 B / 双击 `安装依赖.bat` |
| 管理员装完，普通身份运行却提示 `No module named numpy` | 提升时若换了管理员账户，`py` 可能指向另一个解释器；统一用同一身份、普通 cmd 安装即可 |
| 不在包目录、也不想 `cd` | pip 两条命令与目录无关；`-r requirements.txt` 换成显式包名，`build_exe.py` 用绝对路径（方案 B） |
| exe 弹 `No module named 'scipy'` / `Failed to execute script ...` | **exe 内部**缺依赖，与源码能否 import 无关；按第 6 节重新打包 |
| `py` 与 `python` 指向不同路径 | 全部统一用 `py`，并用 `py build_exe.py --check` 核对打包解释器 |
| 验证 exe 时 `dir` 显示「找不到文件」 | `--windowed` exe 不等待 cmd，先用 `start /wait`；目录仍不存在说明 exe 没跑到后端，见 6.2 |
| exe 双击没反应                     | 用 `py build_exe.py --console` 重打一版看报错；或检查是否被杀毒软件拦截                         |
| exe 在别的电脑提示缺 DLL              | 目标机安装 VC++ 运行库（见第 1 节）                                                     |
| 「使用文档」「预览」按钮打不开               | 把两份 `.md` 与 `sweep_default\01_baseline_energy.png` 复制到 exe 同目录                    |

---

## 5. 装一次之后：包在哪里、以后还能不能直接用

**结论：不是写进系统 PATH，但装一次就长期有效**，以后这台电脑上任何目录、任何 Python
脚本都可以直接 `import numpy` / `import scipy` / `import matplotlib` / `import PIL`，
不需要再装一遍，也不需要把当前目录切到包目录。

### 5.1 PATH 与 Python 包是两回事

| | 作用 | 谁在用它 |
|---|---|---|
| **系统 PATH** | 找「可执行命令」，如 `py`、`python`、`pyinstaller.exe` | cmd / 资源管理器 |
| **site-packages** | 放 Python 模块（`.py` 与 `.pyd`），pip 装在这里 | Python 解释器按 `sys.path` 查找模块 |

`py -m pip install ...` 装的是**模块**，落在某个 Python 解释器的 `site-packages` 里，
与 PATH 无关。唯一和 PATH 沾边的是少数包附带的命令行脚本（如 `pyinstaller.exe`、
`pip.exe`），它们被放进 `Scripts` 目录；本项目全部用 `py -m pip`、`py build_exe.py`
（脚本内部也是 `sys.executable -m PyInstaller`），**不依赖 `Scripts` 在 PATH 里**，所以不用动 PATH。

### 5.2 查一下装到哪了

```bat
py -c "import sys, numpy, PyInstaller; print('解释器:',sys.executable); print('numpy:',numpy.__version__,numpy.__file__); print('PyInstaller:',PyInstaller.__file__)"
py -m pip show numpy
py -m pip list
```

`Location` 字段就是包所在目录。常见位置：

- 系统级 Python（装在 `C:\Program Files\Python312\`）→ `C:\Program Files\Python312\Lib\site-packages\`
- 用户级安装 → `C:\Users\<用户名>\AppData\Roaming\Python\Python312\site-packages\`

### 5.3 以后怎么用

- **任何脚本**：直接 `import numpy, scipy, matplotlib, PIL`，只要用同一个 `py` / `python` 运行。
- **本项目**：`py "<解压目录>\theta_sweep_python\theta_sweep_gui.py"` 或 `py "<解压目录>\theta_sweep_python\build_exe.py"`，
  从任意目录都能跑（资源路径基于脚本自身位置，见第 2 节方案 B）。
- **换电脑**：把 `dist\` 整个文件夹拷过去双击 exe，那台电脑什么都不用装；若要用源码，
  在新电脑执行一次 `py -m pip install -r requirements.txt`（或第 3 节的离线 wheels）。

### 5.4 什么情况下会「找不到包」

| 情况 | 原因 | 处理 |
|---|---|---|
| 换/升级了 Python 版本（3.12 → 3.13） | 新解释器有新的 site-packages | 新版本上重装一次：`py -3.13 -m pip install -r requirements.txt` |
| 换了 Windows 账户，或用管理员账号装、普通账号跑 | 用户级包只对那个账户可见 | 用同一个账户装+用；或管理员装到系统级 site-packages |
| 激活了 venv / conda 虚拟环境 | 环境隔离，看不到全局包 | 在环境里重装，或创建环境时加 `--system-site-packages` |
| 卸载/重装 Python 到别的路径 | 原 site-packages 已不在 | 重装依赖 |

想记录这次装到的确切版本，方便以后一键还原：

```bat
py -m pip freeze > requirements-lock.txt
:: 以后还原
py -m pip install -r requirements-lock.txt
```

### 5.5 想直接敲 `pyinstaller` 命令才需要动 PATH（本项目不需要）

查 `Scripts` 目录：

```bat
py -c "import sys,os,site; print(os.path.join(sys.prefix,'Scripts')); print(os.path.join(os.path.dirname(site.getusersitepackages()),'Scripts'))"
```

要加的话走图形界面：`Win+R` → `sysdm.cpl` → 高级 → 环境变量 → 用户变量 `Path` → 新建，
把上面查到的 `Scripts` 路径粘进去，重开 cmd 生效。**不建议用 `setx PATH "%PATH%;..."`**
（容易截断或重复展开现有 PATH）。更省事的做法是永远用 `py -m PyInstaller`，
等价于 `pyinstaller` 命令，且完全不依赖 PATH。

---

## 6. exe 报 `No module named 'scipy'` 怎么办

**现象**：双击 `dist\theta_sweep_gui.exe` 弹 "Unhandled exception in script /
Failed to execute script 'theta_sweep_gui' ... No module named 'scipy'"，
但在源码目录执行 `py -c "import numpy, scipy, ..."` 却输出「依赖检查 OK」。

**原因**：traceback 里的 `pyimod02_importers.py` 是 PyInstaller 冻结环境的导入器，
说明是 **exe 内部缺模块**，不是系统 Python 缺包。两个成因：

1. **打包解释器与装依赖的解释器不是同一个**（最常见）。旧版 `生成EXE.bat` 用裸
   `python` / `pip`，若依赖是用 `py` 装的，PyInstaller 找不到 scipy 时只打 warning、
   不报错，于是生成一个缺包的 exe。
2. scipy 版本很新而 PyInstaller 的 hook 漏收了子模块 / 动态库。

启动台一打开就走 `launch → config_load → default_config → import theta_sweep →
from scipy.integrate import solve_ivp`，所以 exe 缺 scipy 会在**窗口出现之前**就崩溃。

### 6.1 解决步骤（按顺序做）

```bat
:: ① 核对两个命令是不是同一个解释器（输出路径必须完全一致）
py -c "import sys;print('py     ->',sys.executable)"
python -c "import sys;print('python ->',sys.executable)"

:: ② 用【同一个解释器】装齐依赖（全部用 py，不要再混用 python / pip）
py -m pip install -r requirements.txt pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple

:: ③ 打包前自检：必须显示「依赖自检 : OK (... scipy x.y.z ...)」
py build_exe.py --check

:: ④ 删掉旧产物重新打包（或直接双击 生成EXE.bat，它现在会自动做 ①-④）
if exist dist rmdir /s /q dist
if exist _pyibuild rmdir /s /q _pyibuild
py build_exe.py
```

新版 `build_exe.py` 加了两道保险：打包前 `preflight()` 逐个 import
`numpy / scipy / matplotlib / PIL / tkinter`，缺任何一个就**中止打包并打印修复命令**；
打包参数里加了 `--collect-all scipy`，强制把 scipy 的子模块与动态库收进 exe。
三个 `.bat` 也已统一改用同一个解释器（`py` 优先，回退 `python`），pip 一律走
`%PY% -m pip`，不再出现「装到 A、打包用 B」。

> 打包日志里若有 `Failed to collect submodules for
> 'scipy._lib.array_api_compat.dask.array' ... No module named 'dask'`，
> 这是 scipy 的可选 dask 兼容层，本项目完全用不到，**属无害警告，可忽略**。

### 6.2 验证新 exe 真的带齐依赖（重要）

> **默认打的是 `--onefile --windowed`，GUI 子系统程序在 cmd 里会立即返回提示符**，
> exe 其实还在后台自解压、导包、画图。若敲完命令马上 `dir`，往往显示「找不到文件」，
> 那可能只是查得太早，但**也不能算成功**。必须用 `start /wait` 等待进程结束：

```bat
if exist "%TEMP%\ts_smoke" rmdir /s /q "%TEMP%\ts_smoke"
start /wait "" "dist\theta_sweep_gui.exe" --run-cli theta_sweep -o "%TEMP%\ts_smoke"
echo 退出码=%errorlevel%
dir "%TEMP%\ts_smoke"
type "%TEMP%\ts_smoke\run.log"
```

`ts_gui_backend.run()` 一进入就会先 `os.makedirs(outdir)` 并写 `run.log`，
所以判据很干脆：

| 现象 | 结论 |
| --- | --- |
| 目录里有 **27 张 PNG + `params.json` + `run.log`**，`run.log` 末行为 `27 figures + params.json -> ...` | ✅ 成功，exe 依赖齐全 |
| 目录只有 `run.log`，内容是 traceback（`No module named 'scipy'` 等） | ❌ exe 内部缺依赖，回到 6.1 重新打包 |
| **目录根本不存在**（`dir` 显示「找不到文件」） | ❌ exe 没跑到后端：启动即崩溃（弹窗可能被忽略）、用的是旧 exe，或没等它结束 |
| 退出码非 0 | ❌ 失败，看 `run.log` |

想看实时 stdout，可以打一个带控制台的版本（`--console` 会覆盖同名产物）：

```bat
if exist dist rmdir /s /q dist
py build_exe.py --console
dist\theta_sweep_gui.exe --run-cli theta_sweep -o "%TEMP%\ts_smoke"
```

最贴近实际使用的验证是**直接双击 exe**：能打开启动台 →「输入参数并运行」→「运行」，
状态栏显示「完成: 27 张图 + params.json -> 目录」即成功。
源码能 import 成功不能证明 exe 带齐依赖，GUI 或上面的冒烟测试至少做一个。
若 `dist\theta_sweep_gui.exe` 的时间戳还是旧的，说明 6.1 第 ④ 步没生效，
先删掉 `dist\` / `_pyibuild\` 再重新打包。

### 6.3 用的是别人拷来的 exe

onefile exe 本应自带全部依赖；若仍报错，说明那个 exe 打包时就漏了。
删掉 `dist\`，按 6.1 在自己机器上重新打包一次即可。

---

## 7. 附：`安装依赖.bat` 的内容

包内已附同名脚本，内容与下面一致，可直接双击，无需手敲：

```bat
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
```
