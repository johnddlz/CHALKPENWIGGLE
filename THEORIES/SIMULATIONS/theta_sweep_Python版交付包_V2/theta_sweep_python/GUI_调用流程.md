# theta_sweep 图形界面 · 调用流程与同步规则（Python 版）

本文解释「界面怎么调到绘图代码」，以及**改动绘图代码后必须同步改哪些文件**。
面向维护者；普通使用者看 `GUI_使用文档.md` 即可。

---

## 1. 调用链（唯一入口，单向依赖）

```
用户双击 exe / 双击 启动GUI.bat / python theta_sweep_gui.py
        │
        ▼
theta_sweep_gui.py  ── 唯一入口 ─────────────────────────────┐
   ├─ 无参数        -> launch() 打开启动台 (tkinter)          │
   │    ├─ 输入参数并运行 -> theta_sweep_run_gui.open_window() │
   │    ├─ 配置默认值     -> theta_sweep_config_gui.open_window()
   │    ├─ 使用文档       -> ts_gui_ui.help_window()           │
   │    └─ baseline 预览  -> ts_gui_ui.preview_window()        │
   │                                                          │
   └─ --run-cli <target> <绘图参数> -> ts_gui_backend.run() ◄──┘
                                        │
                                        ├─ config_load() + apply_config()
                                        │    (patch theta_sweep.DEFAULTS)
                                        ├─ sys.argv = [target+'.py'] + args
                                        └─ theta_sweep.main() 或 theta_f2.main()
                                                     │
                                                     ▼
                                          11 张图 / 9 张图 + params.json + run.log

三个界面 ──► ts_gui_core.py (纯逻辑: 参数表/配置/组装/自检)
         └─► ts_gui_ui.py  (窗口辅助: 居中/tooltip/帮助/预览/浏览)
```

**界面层不含任何绘图逻辑**，`theta_sweep.py` / `theta_f2.py` 也不知道界面的存在。
两层之间只通过「命令行参数」通信，所以界面改动不会污染绘图程序。

---

## 2. 各文件职责

| 文件 | 职责 | 是否含绘图 |
|---|---|---|
| `theta_sweep.py` | 主图集（11 张），命令行入口 `main()`，**本包内零改动** | 是 |
| `theta_f2.py` | f2 图集（9 张），复用 `theta_sweep` 的数学函数与默认基准 | 是 |
| `theta_sweep_gui.py` | 唯一入口：启动台 + `--run-cli` 后端分支 | 否 |
| `theta_sweep_run_gui.py` | 参数输入与运行界面 | 否 |
| `theta_sweep_config_gui.py` | 默认值配置界面 | 否 |
| `ts_gui_core.py` | 参数表 SPEC、配置读写、参数组装、命名、自检、路径 | 否 |
| `ts_gui_ui.py` | 窗口辅助（居中、tooltip、帮助、预览、浏览） | 否 |
| `ts_gui_backend.py` | CLI 后端：注入配置 + 调用绘图 `main()` | 否 |
| `build_exe.py` | PyInstaller 一键打包 | 否 |

---

## 3. 为什么 GUI 与后端共用同一个入口文件

GUI 点「运行」时启动一个子进程：

```
源码模式 : python theta_sweep_gui.py --run-cli theta_sweep --mu 0.55 -o OUT
exe 模式 : theta_sweep_gui.exe      --run-cli theta_sweep --mu 0.55 -o OUT
```

命令由 `ts_gui_core.backend_command()` 生成，自动判断 `sys.frozen`。

这样设计的原因：**PyInstaller 打包出来的 exe 只能有一个入口**。如果绘图程序是另一个独立的 exe，就得打两个包、还要处理进程间路径。让同一个 exe 带 `--run-cli` 时变成「无窗口的绘图后端」，一个包就够了。

额外好处：
- 每次运行都是干净进程，不残留 matplotlib 状态与图窗；
- GUI 主线程不阻塞（用后台线程 + `queue.Queue` + 主线程 `after` 轮询，子线程绝不碰 Tk 控件）；
- 配置默认值可以在子进程里注入，完全不进入命令行。

### 无控制台 exe 的输出处理

`--windowed` 打包下 `sys.stdout` 可能为 `None`。三层兜底：

1. `theta_sweep_gui.main()` 把空的 stdout/stderr 指向 `os.devnull`；
2. `ts_gui_backend.run()` 用 `_Tee` 把输出同时写到 `<outdir>/run.log`；
3. 运行页若从管道拿不到任何输出，结束后自动读 `run.log` 回显；结果行「完成: N 张图」始终显示。

---

## 4. config 默认基准为什么不会破坏规则

`theta_sweep.py` 的 `main()` 里：

```python
overrides = {...}                      # 来自命令行
given = {k for k in INPUT_KEYS if k in overrides}
p = P(**overrides)                     # P 以模块级 DEFAULTS 为基准
outdir = args.outdir or dirname(__file__)/outName(overrides)
```

`given` 决定跳过哪些扫描图、是否触发智能 w0；`outName(overrides)` 决定默认目录名。
如果把配置默认值当普通参数传进去，`given` 会被填满，三件事全坏。

所以：

| 通道 | 内容 | 是否计入 `given` |
|---|---|---|
| `ts_gui_backend.apply_config(cfg)` | 配置页默认值（patch `ts.DEFAULTS`）、输出根目录 | **否** |
| 命令行参数 | 运行页真正填的值、输出文件夹特别命名 | 是 |

`theta_f2.py` 的 `P()` 直接复用 `ts.DEFAULTS`，所以 patch 一处，两个绘图程序同时生效——这也是「默认参数只有一份」的保证。

**向下兼容**：不传 config（即配置全为出厂默认）时，CLI 后端与直接运行 `python theta_sweep.py` 的 stdout、图集、`params.json` 逐项一致（已做回归测试）。

---

## 5. 硬性同步规则（改绘图代码必须遵守）

`ts_gui_core.py` 的 `_spec_raw()` 是**绘图函数参数 ↔ GUI 控件的唯一映射表**。
改了绘图代码，按下面清单同步：

| 绘图代码改动 | 必须同步的文件 |
|---|---|
| `theta_sweep.py` 的 `INPUT_KEYS` / 命令行 `add_argument` 增删改名 | `ts_gui_core.py` 的 `_spec_raw()`；若该参数需要默认值，确认它在 `config=True` 且 `config_num_keys()` 能取到；`GUI_使用文档.md` 参数表 |
| 新增 / 删除绘图程序（第三个目标） | `theta_sweep_run_gui.py` 的 `TARGETS`；`ts_gui_backend.run()` 的目标白名单；`ts_gui_core.build_args()` 的命名分支；`check_sync()` 的比对集合；两份文档 |
| 默认参数值调整（`F00` / `V00` / `TH0_FRAC` 等） | **无需改界面**：配置默认值从 `ts.DEFAULTS` 现场读取；只需更新 `GUI_使用文档.md` 参数表 |
| 输出目录命名规则 `outName()` 改动 | **无需改界面**：`build_args()` 直接调用 `ts.outName` / `f2.outName` |
| 新增输出图 / 改图集张数 | `GUI_使用文档.md` 第 6 节输出清单；运行页无需改（结果按实际目录扫描 PNG 数显示） |
| 新增命令行开关 | `_spec_raw()` 加 `kind="bool"` 项，`build_args()` 的 `--at-pi2` / `--show-neg` 映射处补分支 |

### 自检

启动台底部显示 `check_sync()` 结果，不一致时提示「【需同步】」但不阻断使用。
也可命令行运行：

```bash
python ts_gui_core.py check_sync
```

它比对：
- SPEC 中 `theta_sweep` 的数值参数集合 ↔ `theta_sweep.INPUT_KEYS`；
- SPEC 中 `theta_f2` 的数值参数集合 ↔ `theta_f2.INPUT_KEYS`；
- 配置字段集合 ↔ `config_num_keys() + config_bool_keys() + CONFIG_PATH_KEYS`。

返回 `missing`（绘图函数新增了参数但参数表没收录）与 `extra`（参数表里有但绘图函数已删除）。

### 新增一个数值参数的完整步骤

1. `theta_sweep.py` 的 `INPUT_KEYS` 与 `DEFAULTS` 加键、`main()` 加 `add_argument`；
2. `ts_gui_core.py` `_spec_raw()` 加一行（含 `hint`、`targets`、`config=True`）；
3. 若 `theta_f2.py` 也接受它，同步其 `INPUT_KEYS`；否则 `targets` 只写 `theta_sweep`；
4. `GUI_使用文档.md` 参数表补一行；
5. 跑 `python ts_gui_core.py check_sync`，应返回 `ok=True`。

---

## 6. 验证清单（改动后建议全跑一遍）

```bash
python -m py_compile *.py
python ts_gui_core.py check_sync
python build_exe.py --check        # 打包前依赖自检（含所用解释器路径）

# 向下兼容: 后端结果 == 直接运行
python theta_sweep.py -o /tmp/a
python theta_sweep_gui.py --run-cli theta_sweep -o /tmp/b

# 两个绘图程序
python theta_f2.py -o /tmp/c
python theta_sweep_gui.py --run-cli theta_f2 -o /tmp/d

# 界面 (Linux 无显示环境时用 xvfb-run -a)
python theta_sweep_gui.py

# 打包
python build_exe.py
```

界面端到端：点「运行」应生成 11 张图（切到 f2 则 9 张），状态栏显示
「完成: N 张图 + params.json -> 目录」，且 `params.json` 里配置默认值已生效、
`w0_selection.mode` 仍为 `default`（证明未污染 given）。
