# theta_sweep 图形界面 · 使用文档（Python 版）

本包是**纯 Python** 实现，不需要 MATLAB。绘图、界面、打包全部用 Python 标准库 + numpy / scipy / matplotlib / Pillow 完成。

只需要在电脑上安装一次 Python 3.9 或更高版本。

---

## 1. 最快上手（三选一）

### 方式 A：免打包，直接打开界面

- **Windows**：双击 `启动GUI.bat`
- **Linux / macOS**：终端里运行 `./启动GUI.sh`
- **任意系统**：命令行运行 `python theta_sweep_gui.py`

第一次运行会自动检查并安装依赖（需要联网一次），然后弹出启动台窗口。

### 方式 B：生成独立 exe，之后双击运行

- **Windows**：双击 `生成EXE.bat`
- 或手动：`pip install pyinstaller` 然后 `python build_exe.py`

产物在 `dist/`，Windows 下是 `theta_sweep_gui.exe`。**生成之后可以把 `dist/` 整个文件夹拷到任何 Windows 电脑，双击 exe 就能用**，那台电脑不需要装 Python。

> 注意：PyInstaller 不能跨平台编译。要 Windows 的 `.exe`，就在 Windows 上运行 `生成EXE.bat`；在 Linux 上运行只会得到 Linux 可执行文件。

### 方式 C：完全不用界面，直接命令行

```bash
python theta_sweep.py                      # 主图集，默认输出到 sweep_default/
python theta_sweep.py --mu 0.55 -o OUT     # 给定 mu，输出到指定目录
python theta_f2.py                         # f2 图集，默认 f2_default/
python theta_f2.py --omega2 6000 -o OUT
```

界面本质上就是帮你拼出这些命令，所以命令行与界面结果完全一致。

---

## 2. 三个界面

运行 `theta_sweep_gui.py` 后是**启动台**，只有四个按钮：

| 按钮 | 作用 |
|---|---|
| 输入参数并运行 | 打开运行页 |
| 配置默认值 | 打开配置页 |
| 使用文档 | 弹独立只读窗口显示本文 |
| baseline 预览 | 弹独立窗口显示 `sweep_default/01_baseline.png` |

### 2.1 运行页（刻意保持简洁）

页面只标注变量名，含义放在**鼠标悬停提示**里，不占页面空间。所有输入框初始为空。

- **留空 = 不输入该参数**，程序用配置页设定的默认基准。
- 顶部「目标」下拉可选 `theta_sweep`（主图集，11 张）或 `theta_f2`（f2 图集，9 张）。
- 顶部「输出文件夹名」留空 = 按默认规则命名；填写则用你给的名字。
- 两个复选框 `atPi2`、`showNeg` 的**初始勾选状态**来自配置页。
- 按钮：`运行` / `清空` / `预览` / `使用文档` / `打开输出目录`。

点「运行」后，状态栏会实时显示绘图程序的输出，结束后显示「完成: N 张图 + params.json -> 目录」。绘图在后台子进程里进行，界面不会卡住。

### 2.2 配置页

可编辑各参数默认值、开关初始状态、输出根目录、默认输出文件夹名、预览图路径。

按钮：`保存` / `恢复出厂` / `重算 I / kR` / `使用文档`。

「重算 I / kR」按当前 `m`、`l` 计算 `I = m*l²/3` 与 `kR = 5500*I`。

---

## 3. 参数表（变量名 → 含义）

| 变量名 | 含义 | 出厂默认 |
|---|---|---|
| `mu` | 动摩擦系数 μ_m | 0.4 |
| `muS` | 静摩擦系数 μ_s（仅 `theta_sweep` 有效） | 0.6 |
| `m` | 粉笔质量 (kg) | 0.01 |
| `l` | 粉笔长度 (m) | 0.05 |
| `I` | 转动惯量 (kg·m²) | m·l²/3 |
| `kR` | 刚度 (N·m) | 5500·I |
| `omega2` | 实测刚度比 kR/I (s⁻²)，给出时令 kR = omega2·I | 5500 |
| `F0` | 初始力 (N) | 0.25 |
| `th0` | 初始角 (rad)；留空 = 由自锁角派生 | 派生 |
| `v0` | 粉笔与黑板相对速度 (m/s) | 0.95 |
| `w0` | 初始角速度 (rad/s) | 20 |
| `atPi2` | θ₀ 精确取 π/2，视窗以 π/2 为中心 | 关 |
| `showNeg` | 额外生成负支 / 闭合轨道图 | 关 |

切到 `theta_f2` 目标时，`muS` 输入框会自动禁用（该程序不使用它）。

---

## 4. 输出目录命名规则

| 情况 | 目录名 |
|---|---|
| 全部留空（运行页） | `sweep_default`（f2 目标为 `f2_default`） |
| 输入了参数 | `sweep_mu_0.55_v0_0.9` 这类，按固定顺序拼接 |
| 勾选 `atPi2` / `showNeg` | 追加 `pi2` / `neg` |
| 填写了「输出文件夹名」 | 直接用该名字 |

目录放在**输出根目录**下：配置页 `outRoot` 留空时是程序所在目录（exe 模式下就是 exe 同目录）。

「输出文件夹名」属于**特别命名**，优先级高于默认规则。

---

## 5. 配置文件

- 位置：用户配置目录，Windows 为 `%APPDATA%\theta_sweep_py\theta_sweep_gui_config.txt`，Linux 为 `~/.config/theta_sweep_py/`，macOS 为 `~/Library/Application Support/theta_sweep_py/`。
- 可用环境变量 `THETA_SWEEP_GUI_CONFIG` 指定任意路径。
- 格式：纯文本 `键=值`，UTF-8，可直接用记事本修改。首次运行自动创建。
- 字段：`mu muS m l I kR F0 th0 v0 w0 atPi2 showNeg outRoot outDirName previewImage`。
- `th0` 留空表示按自锁角派生；数值字段留空表示恢复出厂默认。

### 为什么要分成「默认基准」和「本次输入」

这是本设计最关键的一点：

- **配置页的默认值**不会当成命令行参数传给绘图程序，而是由后端在子进程里注入 `theta_sweep.DEFAULTS`。它**不计入 `given`**。
- **运行页填的值**才是显式输入，会计入 `given`。

因此配置默认值不会导致「所有参数都被显式输入」的误判：扫描图照常生成、智能 w0 照常触发、目录名仍按默认规则。若把默认值当普通参数传进去，这三件事全都会被破坏。

---

## 6. 输出内容

- `theta_sweep` 默认 11 张：`01_baseline`、`02_mu_m`、`03_F0`、`04_theta0`、`05_kR_I`、`06_summary`、`07_difference`、`08_v0`、`09_w0`、`19_slope_field`、`20_crossings_w0`，加 `params.json`。
- `theta_f2` 默认 9 张：`01_f2_baseline`、`02_f2_integrating_factor`、`03`–`08` 参数扫描、`09_f2_invariant`，加 `params.json`。
- 本次显式输入的物理量不再生成对应「随其值变化」的扫描图。
- 每次运行额外写一个 `run.log`，完整记录本次 stdout（打包成无控制台 exe 时尤其有用）。
- 未输入 `w0` 时会额外生成 `20_crossings_w0.png`，并按智能规则挑选默认 w0。

---

## 7. 常见问题

**Q：双击 bat 没反应 / 提示缺依赖？**
安装 Python 3.9+ 并勾选「Add Python to PATH」，然后手动执行 `pip install -r requirements.txt`。

**Q：生成的 exe 在别的电脑上打不开？**
把 `dist/` **整个文件夹**一起拷贝，不要只拷 exe。同目录下的两份 `.md` 和 `sweep_default/01_baseline.png` 是「使用文档」「预览」按钮要用的。

**Q：exe 里点「运行」后状态栏没有实时输出？**
无控制台（`--windowed`）的 exe 拿不到管道输出，程序会自动读 `输出目录/run.log` 显示。结果行「完成: N 张图」始终会显示。想看到实时输出可用 `python build_exe.py --console`。

**Q：改了绘图代码，界面要跟着改吗？**
要。这是硬性约定，见 `GUI_调用流程.md` 第 5 节。启动台底部会显示一致性自检结果，出现「【需同步】」就说明参数表需要更新。

**Q：原来的 MATLAB 文件呢？**
本包是纯 Python 替代，不含任何 `.m` 文件；原有的 `theta_sweep.m` / `theta_f2.m` 仍保留在原工作目录，互不影响。

**Q：怎么验证界面和绘图程序是否同步？**
命令行运行 `python ts_gui_core.py check_sync`，或直接看启动台底部状态。

**Q：双击 exe 弹 "No module named 'scipy'" / "Failed to execute script"？**
这是 **exe 内部**缺依赖，不是本机 Python 没装（源码目录 `import scipy` 仍会成功）。
多半是装依赖用 `py`、打包却用了另一个 `python`。先运行 `py build_exe.py --check`
查看打包解释器，再按 `安装依赖与生成EXE.md` 第 6 节统一解释器并重新打包；
新版打包脚本已加打包前依赖自检与 `--collect-all scipy`。
