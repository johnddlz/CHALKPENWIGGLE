# theta_sweep 项目 · 给接手 AI 的上下文与工作提示词

> **给接手 AI 的第一条指令**：你收到三份材料 —— 本文件、`theta_sweep.md`、  
> `theta_sweep_python` 交付包（目录或 `theta_sweep_Python版交付包.zip`）。  
> **本文件是最高优先级的协作手册**：`theta_sweep.md` 是数学与代码的技术文档，  
> 交付包是可运行源码。请先完整读完本文件再动手；本文件记录的是对话中形成、  
> 但技术文档里没有的**约定、坑、用户偏好与交付格式**。
>
> 项目主线已完成、用户已确认「exe 能打开且正常运行」，**当前没有未解决的技术问题**。  
> 除非用户明确提出新需求，不要重跑、重做或重构已完成的任何部分。

---

## 0. 交接状态卡

| 项                   | 状态                                                                                                            |
| ------------------- | ------------------------------------------------------------------------------------------------------------- |
| 交接时间                | 2026-12-05                                                                                                    |
| 主线                  | **纯 Python 版**（tkinter GUI + PyInstaller exe）已全部完成并实机验证                                                       |
| 用户最新确认              | `dist\theta_sweep_gui.exe` 能打开启动台、能正常运行出图                                                                     |
| 未解决事项               | 无                                                                                                             |
| 当前工作目录（用户侧，Windows） | `E:\大学文件\竞赛\IYPTTOCUPTTOGPT\CHALKPENWIGGLE\THEORIES\SIMULATIONS\theta_sweep_Python版交付包_V2\theta_sweep_python` |
| 用户 `%TEMP%`         | `D:\Temp`（不是默认的 C 盘）                                                                                          |
| 主文档                 | `/workspace/theta_sweep.md`，6664 行 / 约 310 KB，含完整数学推导与三份内嵌源码                                                  |
| 两个交付 zip            | `theta_sweep_Python版交付包.zip`（31 条目，纯 Python）、`theta_sweep_GUI_交付包.zip`（26 条目，MATLAB GUI）                      |
| MATLAB 版            | 保留、仍可用，与 Python 版算法一致；**不是当前主线**                                                                              |
| 关键约束                | 见第 9 节；违反会破坏向下兼容与交付一致性                                                                                        |

---

## 1. 你会拿到的三份材料，分别是什么

| 材料                           | 内容                                                                                                                      | 怎么用                                             |
| ---------------------------- | ----------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------- |
| **本文件**                      | 协作手册：历史、架构、不变量、坑、SOP、用户偏好                                                                                               | 先读，决定「改什么 / 同步什么 / 怎么验证」                        |
| **`theta_sweep.md`**         | 技术主文档。第 1 节方程与符号、第 2 节运行、3 扫描矩阵、4 输出图像、5 判读、6 示例、7 完整代码、8 实现要点、9 图形界面与交付包（9.1 MATLAB / 9.2 Python）                      | 查数学定义、图集编号、参数表、调用示例；7.1/7.2/7.3 是**逐字节一致的源码快照** |
| **`theta_sweep_python` 交付包** | 可运行源码 + 界面 + 打包脚本 + 文档 + `sweep_default/` 预览图。顶层平铺 18 个文件，`sweep_default/` 12 个文件（11 PNG + `params.json`），**不含任何 `.m`** | 实际修改对象；解压即用                                     |

注意：`theta_sweep.md` 在 Python 包内也有一份副本（内容一致）；包内 7.2/7.3 是历史 MATLAB 源码快照，**不代表包里有 `.m` 文件**，不要据此认为 Python 包依赖 MATLAB。

---

## 2. 项目是什么（物理 / 数学骨架）

粉笔在黑板上滑动-转动的自锁问题。令 $u(\theta)=\dot\theta^2(\theta)$：

- $\Phi_1 = u$；$\Phi_2 = (v_0/l)^2\csc^2\theta$（$v_0$ 是**手持粉笔与黑板的相对速度**，约 1 m/s）；  
  ${\Phi_1}'$ 是以 $(\theta_f,\Phi_2(\theta_f))$ 为初值重新积分得到的延拓分支。
- 关键角：$\theta_c$（$\Phi_1\cap\Phi_2$）、$\theta_f$（相切点）、${\theta_+}'$（${\Phi_1}'$ 首个零点）；  
  曲线按三段画实线、其余虚线。
- $K$ 为积分因子：$q'=2I_2/I_1$，$y'=K(\theta-\theta_\alpha)/I_1$，$K=e^q$，$u=2k_R(C-y)/K$。  
  用 `solve_ivp`（MATLAB 为 `ode45`）一次扫过，避免双重积分插值误差。
- $f_2(\theta)=2k_R/K(\theta)$ 是独立脚本 `theta_f2.py` / `theta_f2.m` 的主题，与 $w_0,v_0,F_0$ 无关。
- 斜率场：$\mu\in[-\mu_s,\mu_s]$ 在 $(\theta,u)$ 平面扫出**对称双圆扇形（蝴蝶结）**，  
  按屏幕像素换算方向角；`baseline` 的 $\Phi_2$ 实线段 $[\theta_c,\theta_f]$ 另铺彩色扇形。
- 实测约束 $k_R/I=5500\ \mathrm{s^{-2}}$，$I$ 默认 $ml^2/3$ 但仍是独立输入。

完整推导、符号表、判读方法见 `theta_sweep.md` 第 1、5 节。

---

## 3. 历史演进与已定决策（不要再翻案）

| 阶段         | 决策                                                                                                                                                                  |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 早期 MATLAB  | 方程负号、初值曲线、`K` 积分因子推导、标题/标签/θ 轴零点修正、差值图、参数输入与默认值、输出目录按输入命名、`--at-pi2` 中心视窗、$\theta_0>\pi/2$ 扩展视窗                                                                     |
| 实测重标定      | $k_R/I=5500$ 后整套默认值重设，$F_0$ 由 0.5 降到 **0.25** 并同步下调 $v_0$、$\theta_0$，保证默认 **2 个交点**                                                                                 |
| `f1`       | 曾加过 $f_1=u'+2k_R(\theta-\theta_0)/I$ 的 9 张分图，**#61 已彻底取消**；编号 10–18 永久缺号、不重排，`params.json` 不再有任何 `f1_*` 字段                                                          |
| 斜率场重画      | $\mu$ 上下限改为 $[-\mu_s,\mu_s]$；高亮扇形改为**像素自适应**尺寸、全程高饱和蓝→紫→红 `fieldMu`（不用中点为白的 coolwarm）、深色底衬、逐扇形白底衬；**只在 $\theta_f$ 画一条相切短线**（加粗、白描边、最上层，长度为扇形半径一半）                   |
| 智能 $w_0$   | 显式输入 $w_0$ 用输入值；全默认或只给开关用 20；输入其它**数值**参数却未给 $w_0$ 时，按当前 $v_0,l$ 扫出 2 交点 $w_0$ 区间取中点 → 无则 1 交点区间中点 → 再无则回退 20；新增 `20_crossings_w0.png`                              |
| MATLAB GUI | 用户要求「不再在命令行敲函数」：启动台 / 参数输入与运行 / 默认值配置三程序 + 文档 + `mcc` 打包；配置与本次输入分离、启动台显示一致性自检                                                                                       |
| 纯 Python 版 | 用户要求「用 Python 代替 MATLAB 实现全部流程，输出 zip，解压后可直接生成 exe」：已完成，**主线**。不含 `.m`，tkinter + PyInstaller                                                                        |
| 本轮收尾       | 主文档补齐 Python GUI 章节；整理依赖包信息与 cmd；澄清管理员 cmd / PATH / site-packages；修复 exe 缺 scipy（preflight + `--collect-all scipy` + 三个 bat 统一解释器）；修正 windowed exe 验证命令；用户确认 exe 正常 |

**不要重做的决定**：`f1` 不恢复；默认 2 交点不改动；编号缺号不重排；`config` 默认值不计入 `given`；绘图与界面分离；唯一入口双模式。

---

## 4. 代码库地图

### 4.1 `/workspace` 顶层（工作区）

- `theta_sweep.md` — 主文档（本文件之外最重要的材料）
- `theta_sweep.py` — Python 主绘图程序（与包内、与文档 7.1 **逐字节一致**，96161 B / 2159 行）
- `theta_sweep.m`、`theta_f2.m` — MATLAB 绘图程序（历史版，仍维护同步）
- MATLAB GUI：`theta_sweep_gui.m`、`theta_sweep_run_gui.m`、`theta_sweep_config_gui.m`、`ts_gui_core.m`、`ts_gui_ui.m`、`make_gui_exe.m`、`GUI_使用文档.md`、`GUI_调用流程.md`
- `theta_sweep_python/` — Python 交付目录（下节详列）
- `安装依赖与生成EXE.md` — 依赖与打包说明（顶层主本，包内有副本）
- `theta_sweep_Python版交付包.zip`（31 条目）、`theta_sweep_GUI_交付包.zip`（26 条目）
- `sweep_*` / `f2_*` 目录 — 历史测试图集，勿当交付物

### 4.2 `theta_sweep_python/` 文件职责

| 层    | 文件                                                               | 职责                                                                                                            |
| ---- | ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| 绘图   | `theta_sweep.py`                                                 | 主图集 11 张；数学、ODE、`argparse`、`DEFAULTS`、`INPUT_KEYS`、`outName`、`main()`；**包内零改动**                               |
| 绘图   | `theta_f2.py`                                                    | $f_2$ 图集 9 张，复用 `theta_sweep` 的数学函数与 `DEFAULTS`                                                               |
| 入口   | `theta_sweep_gui.py`                                             | **唯一入口**：无参数 → `launch()` 启动台；`--run-cli <target> <args>` → `ts_gui_backend.run()`                            |
| 界面   | `theta_sweep_run_gui.py`                                         | 参数输入与运行页（只标变量名，含义在 tooltip）                                                                                   |
| 界面   | `theta_sweep_config_gui.py`                                      | 默认值配置页                                                                                                        |
| 界面辅助 | `ts_gui_ui.py`                                                   | 居中、tooltip、使用文档窗口、baseline 预览、路径浏览                                                                            |
| 逻辑   | `ts_gui_core.py`                                                 | `SPEC`/`_spec_raw()`、配置读写、`build_args()`、`outName` 调用、`check_sync()`、`app_root()`、`backend_command()`、文档/预览路径 |
| 后端   | `ts_gui_backend.py`                                              | `apply_config()` 注入默认值；`_Tee` 写 `run.log`；`sys.argv` 驱动绘图 `main()`                                            |
| 打包   | `build_exe.py`                                                   | PyInstaller 一键打包；`preflight()`、`--check`、`--collect-all scipy`、资源 `--add-data`                                |
| 部署   | `启动GUI.bat`、`生成EXE.bat`、`启动GUI.sh`、`安装依赖.bat`、`requirements.txt` | 一键启动 / 打包 / 装依赖                                                                                               |
| 文档   | `GUI_使用文档.md`、`GUI_调用流程.md`、`安装依赖与生成EXE.md`、`theta_sweep.md`     | 操作、同步规则、依赖、主文档副本                                                                                              |
| 资源   | `sweep_default/`                                                 | 11 PNG + `params.json`；「预览」按钮与 `--add-data` 的源                                                                |

`requirements.txt`：`numpy>=1.24`、`scipy>=1.10`、`matplotlib>=3.7`、`Pillow>=9.0`；**不含** `pyinstaller`（仅打包时需要）。`tkinter` 是标准库，不用 pip 装。

### 4.3 两个 zip 的差别

|          | Python 版（主线）                      | MATLAB 版           |
| -------- | --------------------------------- | ------------------ |
| 顶层目录     | `theta_sweep_python/`             | `theta_sweep_gui/` |
| 条目数      | 31（1 目录 + 18 文件 + 12 预览文件）        | 26                 |
| 是否含 `.m` | **否**                             | 是                  |
| 是否含主文档   | 是（包内副本）                           | 是                  |
| 适用       | Python 3.9+，可生成免装 Python 的 `.exe` | 有 MATLAB R2016b+   |

---

## 5. 架构与调用链（核心思路）

```text
双击 exe / 启动GUI.bat / python theta_sweep_gui.py
  -> theta_sweep_gui.py                 唯一入口
       ├─ 无参数 -> launch() 启动台 (tkinter)
       │     ├─ 输入参数并运行 -> theta_sweep_run_gui.open_window()
       │     ├─ 配置默认值     -> theta_sweep_config_gui.open_window()
       │     ├─ 使用文档       -> ts_gui_ui.help_window()
       │     └─ baseline 预览  -> ts_gui_ui.preview_window()
       └─ --run-cli <target> <参数> -> ts_gui_backend.run()
              ├─ config_load() + apply_config()  (patch ts.DEFAULTS，不进命令行)
              ├─ _outdir_from(args) -> os.makedirs + run.log
              ├─ sys.argv = [target+".py"] + args
              └─ theta_sweep.main() / theta_f2.main() -> 11 / 9 张图 + params.json
  界面层共用 ts_gui_core.py（参数表/配置/命名/自检）与 ts_gui_ui.py
```

设计要点：

1. **同一个 exe 兼作绘图后端**。PyInstaller 只能有一个入口，GUI 点「运行」时由  
   `ts_gui_core.backend_command()` 启动子进程：源码模式  
   `python theta_sweep_gui.py --run-cli theta_sweep --mu 0.55 -o OUT`，冻结模式  
   `theta_sweep_gui.exe --run-cli theta_sweep --mu 0.55 -o OUT`（`sys.frozen` 时用 `sys.executable`）。
2. **默认值与显式输入是两条通道**。配置页默认值由 `apply_config()` 在子进程里 patch  
   `theta_sweep.DEFAULTS`，**不计入 `given`**；运行页填的值才作为命令行参数计入 `given`。  
   若把默认值当普通参数传进去，会破坏「扫描图过滤 / 智能 $w_0$ / 目录命名」三件事。  
   `theta_f2.py` 复用同一份 `DEFAULTS`，patch 一处两程序同时生效 —— **默认参数只有一份**。
3. **线程模型**：worker 线程只写 `queue.Queue`，主线程 `after()` 轮询刷新；  
   **子线程绝不碰 Tk 控件**（曾因直接 `after()` 报 `main thread is not in main loop`）。
4. **stdout 三层兜底**（`--windowed` 下 `sys.stdout` 可能为 `None`）：  
   `theta_sweep_gui.main()` 把空流指向 `os.devnull` → `ts_gui_backend.run()` 用 `_Tee`  
   同时写 `<outdir>/run.log` → 运行页若拿不到管道输出则读 `run.log` 回显。
5. **资源定位**：`app_root()` = `os.path.dirname(os.path.abspath(__file__))`；冻结时  
   exe 同目录优先，否则 `sys._MEIPASS`。`build_exe.py` 既用 `--add-data` 附加两份 GUI 文档  
   与 `01_baseline.png`，又把同样文件复制到 exe 同目录，保证「使用文档」「预览」在任意位置可用。
6. **跨平台**：`build_exe.py` 用 `sys.executable -m PyInstaller`；`--add-data` 的**源路径必须绝对**  
   （相对路径会按 spec 目录解析而失败）。PyInstaller **不能交叉编译**，Windows `.exe` 只能在  
   Windows 上生成；Linux 产出 ELF。

---

## 6. 关键常量、图集与规则（不变量）

### 6.1 默认值（`theta_sweep.py` 顶部 / `DEFAULTS`）

```python
F00, W00, V00 = 0.25, 20.0, 0.95
TH0_FRAC = 0.15          # th0 = theta_stop + TH0_FRAC*(pi/2 - theta_stop)
mu_m = 0.4, mu_s = 0.6, m = 0.01, l = 0.05, I = 8.3333e-6, kR = 0.0458333
omega2 = kR/I = 5500
```

- $\theta_{stop}=1.19029$，$\theta_0=1.247366$；默认 2 交点 $1.252876\,(=\theta_c)$ / $1.294050$；  
  $\theta_f=1.282888$，${\theta_+}'=1.541566$；$g_{\min}=0.03494$、$v_0^*=0.95311$（$\theta^*=1.27364$）。
- 这组值是**配套的**：改 $F_0$ 必须同步调 $v_0,\theta_0$，否则失去 2 交点。
- `uw = u0 + (wc**2 - w0**2)/K` 是 `fig20()` 求交点分支的仿射扫描技巧。

### 6.2 图集（文件名固定编号，跳过即缺号、不重排）

- 主程序全默认 **11 张**：`01_baseline`、`02_mu_m`、`03_F0`、`04_theta0`、`05_kR_I`、  
  `06_summary`、`07_difference`、`08_v0`、`09_w0`、`19_slope_field`、`20_crossings_w0` + `params.json`。
- `--show-neg` 追加 `09_negative.png`（12 张，与 `09_w0.png` 可并存）。
- `theta_f2.py` 默认 **9 张**：`01_f2_baseline`、`02_f2_integrating_factor`、`03`–`08` 参数扫描、  
  `09_f2_invariant` + `params.json`。
- `10`–`18` 永久缺号（`f1` 取消）。

### 6.3 运行规则

| 规则       | 内容                                                                                                                                                          |
| -------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 输入过滤     | 显式输入（`given`，`omega2` 归入 `kR`）的参数不生成对应「随其值变化」图；复合图 05/06/07 只画未输入参数的子面板；基线类图始终生成                                                                            |
| $w_0$    | 未输入时生成 `09_w0.png` 与 `20_crossings_w0.png`；显式输入时两张一起跳过                                                                                                      |
| 智能 $w_0$ | 见第 3 节；`config` 默认值不算「输入」                                                                                                                                   |
| 视窗       | 默认 $[\theta_0,\pi/2]$；$\theta_0>\pi/2$ → $[\theta_0,\pi]$；`--at-pi2` → $\theta_0=\pi/2$、中心视窗 $[\pi/2-R,\pi/2+R]$，$R=\arctan(\mu_m)$                         |
| 目录命名     | `sweep_<key>_<val>_...`，固定顺序 `mu, muS, m, l, I, kR, omega2, F0, th0, v0, w0`，数值 `%.6g`；全默认 `sweep_default/`；`pi2`/`neg` 后缀；f2 前缀 `f2_`。目录在**脚本所在目录**，不是 cwd |
| 权威清单     | 以 `params.json` 的 `outputs` / `skipped_scan_figures` / `given_params` 为准                                                                                    |

CLI 示例：`python theta_sweep.py --mu 0.55 --omega2 6000`、`python theta_sweep.py 20`（只给 $w_0$）、  
`--v0 0.9`（触发智能 $w_0$）、`--th0 2.2`、`--at-pi2`、`--show-neg`、`-o mydir`。

---


## 7. 各程序的「写法与思路」（改动时的落点）

- **`theta_sweep.py`**：`P()` / `DEFAULTS` 提供默认参数；`main()` 用 `argparse` 收集覆盖值 →
  `given` → `P(**overrides)` → `outName()` → `solve_ivp` → 各 `figNN()` → `params.json` →
  `print("%d figures + params.json -> %s")`。`motionParts()` 缓存三条曲线与关键角；
  `_MCACHE` 保证每参数组合只积分一次。`savefig` 固定 `SAVE_DPI=165`。
- **`theta_f2.py`**：直接积分 $[q;g]$，与 $C,w_0,F_0,v_0$ 解耦；变体构造要**基于当前 `p` 复制后覆盖**
  （曾因 `P(**kw)` 丢 overrides 出错）。
- **`ts_gui_core.py`**：`_spec_raw()` 是绘图参数 ↔ GUI 控件的**唯一映射表**；
  `check_sync()` 比对 `SPEC` 与 `theta_sweep.INPUT_KEYS` / `theta_f2.INPUT_KEYS`、配置字段集合，
  返回 `ok/missing/extra`。启动台底部显示结果，不一致提示「【需同步】」但不阻断。
- **`ts_gui_backend.py`**：`_outdir_from(args)` 提前 `os.makedirs` 并打开 `run.log`；
  这一行为是判断 exe 是否跑到后端的关键判据（见第 10 节）。
- **`build_exe.py`**：`preflight()` 逐个 import 运行依赖并打印 `sys.executable`，缺包即中止；
  `--check` 只自检；默认 `--onefile --windowed`；参数含 `--collect-data matplotlib`、
  `--collect-all scipy`、`--hidden-import`（界面/绘图模块 + `scipy.integrate` 等）、
  `--add-data`（绝对源路径）。产物 `dist/`，中间产物 `_pyibuild/`。
- **三个 `.bat`**：一律 `where py` → `set PY=py`（无则 `python`），所有 pip 走 `%PY% -m pip`，
  脚本用 `%PY%` 调用，并打印解释器路径；`生成EXE.bat` 会先删 `dist`/`_pyibuild`。
  **这是修复 exe 缺 scipy 的关键，不要退回裸 `python` / `pip`。**
- **`theta_sweep.md` 7.1/7.2/7.3**：内嵌源码必须与源文件**逐字节一致**（改动源码要同步替换代码块）；
  7.4 明确说明界面/打包源码**不内嵌**，以交付包为准，避免文档失真。

---

## 8. 依赖、打包与 Windows 交付

| 包 | 约束 | 作用 | 备注 |
|---|---|---|---|
| Python 3.12 64 位 | ≥3.9，推荐 3.12 | 解释器，自带 tkinter | 勾选 Add Python to PATH + tcl/tk and IDLE |
| numpy / scipy / matplotlib / Pillow | 见 `requirements.txt` | 数值 / ODE / 绘图 / 预览图 | pip 自动选最高兼容版 |
| tkinter | 标准库 | 三窗口界面 | **不要 pip 装**；Linux 需 `python3-tk` |
| PyInstaller | 6.x | 生成 exe | 仅打包时需要 |

要点：

- **pip 装的包不写进 PATH**，落在 `site-packages`，靠 `sys.path` 找；持久有效，换目录/新开 cmd 都能用。
  `Scripts` 目录是否入 PATH 只影响能否直接敲 `pyinstaller`，本项目一律用 `py -m PyInstaller` / `py build_exe.py`，不依赖 PATH。
- **不需要管理员权限**；管理员 cmd 默认在 `C:\Windows\System32`，`-r requirements.txt` 与 `py build_exe.py` 会找不到文件。
  用普通 cmd，先 `cd /d "<解压目录>\theta_sweep_python"`；或双击 `安装依赖.bat`（内含 `cd /d "%~dp0"`）。
- **打包解释器必须与装依赖的解释器相同**。`py build_exe.py --check` 会打印路径并自检。
- `py -m pip download -d wheels --only-binary=:all: -r requirements.txt pyinstaller -i <镜像>` 可离线备包；
  离线安装 `py -m pip install --no-index --find-links=wheels -r requirements.txt pyinstaller`。
- 打包日志里 `Failed to collect submodules for 'scipy._lib.array_api_compat.dask.array' ... No module named 'dask'`
  是**无害警告**，可忽略。
- Linux 沙箱中 pyenv Python 无 `libpython.so`，PyInstaller 会报
  `Python was built without a shared library`；**用系统 Python 3.12**（带共享库）即可，与代码无关。

---

## 9. 硬性约定（改动时必须同步）

1. **绘图代码 ↔ 界面参数表**：改 `INPUT_KEYS` / 命令行开关 / 增删绘图目标 / 图集张数 →
   同步 `ts_gui_core._spec_raw()`、运行页 `TARGETS`、后端白名单、`build_args()` 命名分支、
   `GUI_使用文档.md` 参数表与输出清单，并跑 `python ts_gui_core.py check_sync`（须 `ok=True`）。
   仅改默认数值（如 `F00`/`V00`/`TH0_FRAC`）**无需改界面代码**（现场读 `DEFAULTS`），但要更新文档参数表。
2. **源码 ↔ 主文档内嵌代码**：改 `theta_sweep.py` / `theta_sweep.m` / `theta_f2.m` 后，
   同步替换 `theta_sweep.md` 7.1/7.2/7.3 代码块，并用第 11 节脚本确认逐字节一致。
3. **代码 ↔ 文档 ↔ zip**：任何改动后同步
   `theta_sweep.md` 对应章节、包内 `GUI_使用文档.md` / `GUI_调用流程.md` / `安装依赖与生成EXE.md`、
   顶层 `安装依赖与生成EXE.md` 主本，然后**重打 zip**（Python 包必重打；仅改主文档时 MATLAB 包也要替换其中那份 md）。
4. **向下兼容**：保持名称-值/CLI 入口、`config` 不计入 `given`、不传 config 时 stdout/图集/`params.json`
   与直接运行逐项一致。
5. **交付格式**：zip 顶层平铺（无多余嵌套）、中文文件名带 UTF-8 标志、`unzip -t` 通过；
   不把 `__pycache__`、`dist/`、`_pyibuild/`、`*.pyc`、`*.spec` 打进包。
6. **纯 Python 包不含 `.m` 文件**。
7. 完成后用 `present_files` 展示新产物，并在回复里给出结论 + 可复制的 cmd 命令。

---

## 10. 已知坑与排查速查（历史踩过的全部坑）

| 现象 | 原因 / 处理 |
|---|---|
| exe 弹 `No module named 'scipy'` / `Failed to execute script` | **exe 内部**缺依赖（traceback 有 `pyimod02_importers.py`）。旧 bat 混用 `python`/`pip` 与 `py` 导致打包解释器不一致；PyInstaller 只打 warning 不报错。修法：`py build_exe.py --check` → 统一用 `py` 装依赖 → `py build_exe.py` 重打；`--collect-all scipy` 已加 |
| 验证时 `dir` 显示「找不到文件」、列出的是父目录 | `--windowed` exe 在 cmd **立即返回**，后台还在跑；后端一进入就 `os.makedirs(outdir)` + 写 `run.log`，目录不存在说明没跑到后端或查得太早。用 `start /wait "" "dist\theta_sweep_gui.exe" --run-cli theta_sweep -o "%TEMP%\ts_smoke"`，再看目录与 `run.log` |
| 成功判据 | 11 张 PNG + `params.json` + `run.log`，`run.log` 末行 `11 figures + params.json -> ...`；或直接双击 exe 在 GUI 里跑通 |
| `Could not open requirements file` / `can't open file 'build_exe.py'` | cwd 不对（管理员 cmd 在 System32）；`cd /d` 到包目录，或用绝对路径 + 显式包名 |
| `py` 与 `python` 指向不同解释器 | 全部用 `py`；`py -c "import sys;print(sys.executable)"` 核对 |
| 管理员装包、普通身份 `No module named numpy` | 提升时换了账户，或用户级 site-packages 不共享；用同一身份、普通 cmd |
| `Python was built without a shared library` | 沙箱 pyenv Python 无共享库；换系统 Python 3.12 |
| `--add-data` 资源丢失 | 源路径必须绝对（spec 目录解析相对路径会错） |
| Tk `unknown color name "0.35"` | 用十六进制颜色，不用灰阶字符串 |
| `main thread is not in main loop` | 子线程不得直接 `after()` / 碰 Tk 控件，只写队列 |
| `columnconfigure(tuple(...))` 报错 | 逐列配置 |
| `theta_f2` 变体丢 overrides | 基于当前 `p` 复制后覆盖，不要 `P(**kw)` 重建 |
| `f1` / `10`–`18` 图消失 |  intentional（已取消），编号不重排 |
| MATLAB `pal` 语法 / gnuplot legend / `deval` | 历史修复，见主文档；Octave 需 shim，非主线 |

---

## 11. 验证清单（改动后必跑）

```bash
python -m py_compile *.py
python ts_gui_core.py check_sync                       # ok=True
python theta_sweep.py -o /tmp/a                       # 11 张
python theta_f2.py -o /tmp/b                          # 9 张
python theta_sweep_gui.py --run-cli theta_sweep -o /tmp/c   # 与直接运行一致
python theta_sweep_gui.py --run-cli theta_f2   -o /tmp/d
python build_exe.py --check                          # 依赖自检 OK + 打印解释器
```

打包（Windows 才有 `.exe`）：

```bat
py build_exe.py
start /wait "" "dist\theta_sweep_gui.exe" --run-cli theta_sweep -o "%TEMP%\ts_smoke"
dir "%TEMP%\ts_smoke"
type "%TEMP%\ts_smoke\run.log"
```

内嵌代码一致性校验（在 `/workspace` 下跑）：

```python
import pathlib
FENCE = "`" * 3
lines = pathlib.Path('theta_sweep.md').read_text(encoding='utf-8').splitlines(keepends=True)
f = [i for i, l in enumerate(lines) if l.startswith(FENCE)]
for marker, name in [('### 7.1', 'theta_sweep.py'), ('### 7.2', 'theta_sweep.m'),
                     ('### 7.3', 'theta_f2.m')]:
    h = next(i for i, l in enumerate(lines) if l.startswith(marker))
    a = next(i for i in f if i > h); b = next(i for i in f if i > a)
    assert ''.join(lines[a+1:b]) == pathlib.Path(name).read_text(encoding='utf-8'), marker
```

重打 Python zip 的写法（排除构建产物、保持 UTF-8 标志）：

```python
import os, zipfile, pathlib
root = pathlib.Path('/workspace'); pkg = root/'theta_sweep_python'
SKIP_DIR = {'__pycache__', 'dist', '_pyibuild', 'build'}
with zipfile.ZipFile(root/'theta_sweep_Python版交付包.zip', 'w',
                     zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    z.write(pkg, 'theta_sweep_python/')
    for dp, dns, fns in os.walk(pkg):
        dns[:] = sorted(d for d in dns if d not in SKIP_DIR)
        for fn in sorted(fns):
            if pathlib.Path(fn).suffix in {'.pyc', '.spec'} or fn.startswith('.'):
                continue
            f = pathlib.Path(dp)/fn
            z.write(f, 'theta_sweep_python/' + str(f.relative_to(pkg)).replace(os.sep, '/'))
```

MATLAB zip 里只需替换 `theta_sweep_gui/theta_sweep.md` 那一个条目（保留其余 ZipInfo 字段，
|  |  |
| --- | --- |
非 ASCII 文件名设 `flag_bits |= 0x800`），最后 `unzip -t` 两个包。

---

## 12. 用户偏好与回答风格

- **一律简体中文**，结论先行、直截了当；表格用于对比/清单，关键概念加粗。
- 命令一律给 **Windows cmd 语法**（`py -m pip ...`、`cd /d`、`.bat`），路径用反斜杠；
  用户是在 Windows 上操作，路径含中文，注意引号。
- 用户经常「直接复制命令就跑」，所以命令要**可直接粘贴**、不依赖 cwd 的假设要写清楚。
- 用户会问「这样可以吗」「这算成功还是失败」——要给出**明确判定 + 判据**，不要模棱两可。
- 交付物习惯：**zip 包**；每次改动后同步文档与 zip，并明确列出改了哪些文件。
- 用户曾明确说过「All tasks described below are already completed. DO NOT re-run」——
  看到类似摘要时只做上下文理解，不要重跑历史任务。
- 不要主动创建 README / 文档文件，除非用户要求（本文件是用户明确要求的）。
- 用户重视「以后还能直接用」「同步」「向下兼容」，回答要照顾长期可维护性。

---

## 13. 接手后的标准作业流程（SOP）

1. **读**：本文件 → `theta_sweep.md` 相关章节 → 要改的源码。确认用户的新需求到底是什么。
2. **判**：是否属于「已完成、勿重跑」；是否需要动物理模型/默认值（一般不要）。
3. **改**：最小改动；遵守第 9 节同步清单。
4. **验**：跑第 11 节清单；涉及 exe 时必须在 Windows 上验证（Linux 只能产 ELF）。
5. **打包**：重打 zip，`unzip -t`，确认条目数（Python 31、MATLAB 26）与内容一致。
6. **答**：中文、结论先行、给 cmd 命令、列出改动文件与验证结果；用 `present_files` 展示新产物。
7. **不要**：重跑历史任务、恢复 `f1`、改默认 2 交点、重排图号、把默认值塞进 `given`、
   在 bat 里退回裸 `python`/`pip`、把构建产物打进 zip、把 `.m` 放进 Python 包。

---

## 14. 可直接复制给接手 AI 的提示词

> 你是 `theta_sweep` 项目的接手者。用户会给你三份材料：`AI交接_上下文与提示词.md`（本文件，
> 最高优先级协作手册）、`theta_sweep.md`（数学与代码技术文档，含逐字节一致的源码快照）、
> `theta_sweep_python` 交付包（可运行的纯 Python 源码 + GUI + PyInstaller 打包脚本）。
> 项目主线（纯 Python 版）已完成，用户已确认生成的 exe 能打开且正常运行，**当前无未解决问题**。
>
> 请先完整阅读协作手册，再按用户的新需求做**最小改动**。必须遵守：
> ① 用简体中文回答，结论先行，命令用 Windows cmd 语法且可直接复制；
> ② 任何改动都要同步 `theta_sweep.md` 对应章节、包内 GUI 文档、安装文档，并重打交付 zip
> （`unzip -t` 通过、顶层平铺、不含构建产物、纯 Python 包不含 `.m`）；
> ③ 改绘图参数/开关/目标/图集后必须跑 `python ts_gui_core.py check_sync` 并得到 `ok=True`；
> ④ 改 `theta_sweep.py` / `theta_sweep.m` / `theta_f2.m` 后必须同步主文档 7.1/7.2/7.3 代码块并验证逐字节一致；
> ⑤ 保持向下兼容：配置默认值不计入 `given`、默认参数只有一份、唯一入口 `--run-cli` 双模式、
> 三个 bat 统一用 `%PY%` 调 pip、打包必带 `--collect-all scipy` 与 preflight；
> ⑥ 不要重跑历史任务、不要恢复 `f1`、不要改默认 2 交点、不要重排图号；
> ⑦ 涉及 exe 的验证必须在 Windows 上做，`--windowed` exe 要用 `start /wait` 等待，
> 成功判据是 11 张 PNG + `params.json` + `run.log`；
> ⑧ 完成后用 `present_files` 展示新产物，并列出改动文件与验证结果。
> 遇到 exe 缺 scipy 先 `py build_exe.py --check`；遇到「找不到文件」先判断是不是查得太早。
