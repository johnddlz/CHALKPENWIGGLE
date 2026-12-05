# theta_sweep 图形界面 · 调用流程与同步规则

这份文件解释「界面到底是怎么调用绘图函数的」，以及以后改绘图代码时  
**必须**同步改哪些界面文件。建议每次动绘图函数前先扫一遍第 5 节。

---

## 1. 一句话说明

界面不画图。它只做三件事：

```
收集你在输入框里填的值
   -> 拼成一组「名称-值对」
   -> 调用一次 theta_sweep(...) 或 theta_f2(...)
```

等价于你以前在命令行手敲的那一行命令。全部物理计算、积分、出图都在  
`theta_sweep.m` / `theta_f2.m` 里，界面一行绘图代码都没有。

---

## 2. 分层与调用链

```
第 0 层   用户：双击 .exe，或在 MATLAB 命令行输入 >> theta_sweep_gui
              │
第 1 层   theta_sweep_gui.m            主启动台（选择进入哪个子界面）
              │  ├─ ts_gui_core('config_load')   确保默认配置文件存在
              │  └─ ts_gui_core('check_sync')    参数表与绘图函数是否一致
              │
              ├─[配置默认值]─► theta_sweep_config_gui.m
              │                  └─ ts_gui_core('config_save', cfg)
              │                       └─► theta_sweep_gui_config.txt (纯文本)
              │
              ├─[输入参数并运行]─► theta_sweep_run_gui.m
              │                  ├─ ts_gui_core('spec')        生成输入框
              │                  ├─ ts_gui_core('config_load') 读默认基准
              │                  ├─[使用文档]─► ts_gui_ui('help')   读 .md
              │                  ├─[预览]────► ts_gui_ui('preview')读 baseline PNG
              │                  └─[运行]
              │                       ├─ collectInput(H)        收集界面输入
              │                       ├─ ts_gui_core('build_args', cfg, inp, target)
              │                       │     └─► {'config',cfgStruct,'mu',0.55,'outdir',...}
              │                       └─ feval('theta_sweep', args{:})   ★ 唯一调用点
              │                           或 feval('theta_f2', args{:})
              │
第 2 层   ts_gui_core.m   纯逻辑：参数表 / 配置读写 / 组装参数 / 一致性自检
          ts_gui_ui.m     窗口辅助：新建窗口 / 帮助 / 预览 / 路径选择
              │
第 3 层   theta_sweep.m / theta_f2.m   ★ 真正绘图，含全部物理计算
```

第 1 层只依赖第 2 层；第 2 层只依赖第 3 层的**公开名称-值对接口**；  
第 3 层完全不知道 GUI 的存在。这是整个设计保持简单的原因。

---

## 3. 关键设计：为什么有两条参数通道

如果界面把「配置默认值」当成普通参数传给绘图函数，绘图函数会误以为  
用户显式输入了所有参数，于是：

- 所有「随某参数变化」的扫描图都会被跳过；
- 显式给了 w0，智能 w0 不触发，`20_crossings_w0.png` 不生成；
- 输出目录名会变成 `sweep_mu_0.4_m_0.01_...`，而不是 `sweep_default`。

这三条都是本项目的重要规则，不能被 GUI 破坏。所以拆成两条通道：

| 通道   | 内容                    | 传给绘图函数的方式             | 是否计入 given |
| ---- | --------------------- | --------------------- | ---------- |
| 默认基准 | 配置页设定的各参数默认值、outRoot  | `'config', cfgStruct` | **否**      |
| 本次输入 | 运行页里你真正填了的值、输出文件夹特别命名 | 普通名称-值对，如 `'mu',0.55` | **是**      |

为此在 `theta_sweep.m` / `theta_f2.m` 的 `inputParser` 里各增加了一个  
**可选**参数 `'config'`（struct）：

- 它覆盖 `defaultParams()` 的基准值、默认 w0、以及默认输出根目录 `outRoot`；
- 它不出现在 `given` / `numGiven` / `outName` 的任何列表里；
- **不传 `'config'` 时，函数行为与增加它之前完全一致**（已用命令行与  
  Octave 回归验证：theta_c、theta_f、theta\_+'、11 张图、stdout 全部不变）。

这就是「向下兼容」的具体含义：老脚本照旧能跑，GUI 只是多了一个可选入口。

几个具体例子：

| 操作                    | 实际调用                                     | 结果                                                   |
| --------------------- | ---------------------------------------- | ---------------------------------------------------- |
| 全默认直接运行               | `theta_sweep('config', cfg)`             | 11 张图，`sweep_default/`，不触发智能 w0                      |
| 配置里把 mu 改成 0.55，运行页不填 | `theta_sweep('config', cfg)`             | 按 mu=0.55 出图，仍生成 `02_mu_m.png`，目录仍是 `sweep_default/` |
| 运行页填 mu=0.55          | `theta_sweep('config', cfg, 'mu', 0.55)` | 跳过 `02_mu_m.png`，触发智能 w0，目录 `sweep_mu_0.55/`         |
| 运行页填输出文件夹名 `my_run`   | 额外追加 `'outdir', <outRoot>/my_run`        | 输出到该目录                                               |

---

## 4. 参数表驱动与自检

`ts_gui_core.m` 里的 `specAll()` 是**唯一的参数映射表**，每行描述：

```
key      传给绘图函数的参数名
label    界面上显示的变量名（就是 key，保持简洁）
kind     num=输入框 / flag=复选框
tip      鼠标悬停提示（含义 + 当前默认值，不占页面）
targets  该参数对哪些绘图函数有效（theta_sweep / theta_f2）
```

运行页直接从这张表生成控件；配置页可编辑的数值字段由同一个文件里的  
`cfgNumKeys()` 给出（界面通过 `ts_gui_core('config_num_keys')` 取得）。  
两者都集中在 `ts_gui_core.m`，所以大部分改动只需改这一处，界面文件本身  
通常不用动。`check_sync` 会同时比对参数表与配置字段。  
`theta_f2.m` 不接受 `muS`，在 `targets` 里标成只对 `theta_sweep` 有效，  
切换目标时该输入框自动隐藏。

`ts_gui_core('check_sync')` 会读取 `theta_sweep.m` 里所有  
`addParameter(ip, 'name', ...)`，与参数表比对，返回：

```
.missing          绘图函数新增了参数，但参数表没收录
.extra            参数表里有，但绘图函数已删除
.numkeys_missing  参数表与配置页可编辑字段不一致
.ok               以上三项是否全部一致
```

启动台每次打开都会自动跑一次；不一致时在状态栏显示「需同步」提示，  
但**不阻断运行**，避免临时改动就完全用不了。

---

## 5. 硬规则：改绘图代码时必须同步改 GUI

以后对 `theta_sweep.m` / `theta_f2.m` 及其功能的任何调整，都要按下表同步。  
「最好向下兼容」—— 能保持名称-值对入口就保持；确实必须改运行方式时允许打破，  
但要在本节末尾的版本记录里写明，并同步改 `build_args`。

| 绘图代码改了什么                   | 必须同步改的 GUI 文件 / 位置                                                                                                |
| -------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| inputParser 新增 / 删除 / 改名参数 | `ts_gui_core.m` 的 `specAll()` 表；若该参数需要默认值，还要加进 `cfgNumKeys()` / `cfgDefault()` / `cfgKeyList()`；`GUI_使用文档.md` 参数表 |
| 调整默认参数值                    | `ts_gui_core.m` 的 `cfgDefault()`；`GUI_使用文档.md` 的默认值列                                                              |
| 新增 / 取消输出图、改图编号            | `GUI_使用文档.md` 的输出清单；`theta_sweep.md`（主文档）。`build_args` 不解析文件名，通常不用改                                               |
| 改输出目录命名规则                  | `GUI_使用文档.md` 第 5 节；确认 `build_args` 里「留空不传 outdir」的逻辑仍成立                                                          |
| 改 stdout 最后一行格式            | `theta_sweep_run_gui.m` 的 `parseOutDir()`（界面靠它拿输出目录显示在状态栏）                                                        |
| 改调用入口（函数名、必需参数、参数顺序）       | `ts_gui_core.m` 的 `buildArgs()`；运行页目标下拉；`checkSync()` 的正则与忽略列表；本文档第 2、3 节                                         |
| 新增第三个绘图函数                  | `specAll()` 的 `targets`；运行页目标下拉；`buildArgs()` 的 target 分支；两个文档                                                    |
| 改 `'config'` 结构（增删字段）      | `cfgDefault()` / `cfgSave()` / `buildArgs()`，以及两个绘图函数的 `defaultParams()` 里读取 config 的字段列表                         |

**每次改完必须执行的最小验证**：

```
>> ts_gui_core('check_sync')     % .ok 必须为 true
>> theta_sweep_gui               % 启动台状态栏不应出现「需同步」
>> theta_sweep                   % 不传 config 的命令行回归，输出应与改动前一致
```

再加上项目原有的静态检查（`check_m.py` 对所有 .m 文件）、  
`py_compile`（Python 版）以及 `theta_sweep.md` 里 7.2/7.3 内嵌代码的逐字节同步。

**版本记录（运行方式发生变化时填写）**

| 版本 | 变化                                      | 对 GUI 的影响                |
| -- | --------------------------------------- | ------------------------ |
| 本版 | 两个绘图函数新增可选 `'config'` / `outRoot`；不改旧入口 | 新增 GUI；不传 config 时完全向下兼容 |

---

## 6. 配置文件格式

纯文本 `theta_sweep_gui_config.txt`，`键=值`，`#` 开头为注释，可直接手工编辑：

```
mu=0.4
muS=0.6
m=0.01
l=0.05
I=8.33333333333e-06
kR=0.0458333333333
F0=0.25
th0=              # 留空 = 由 mu 派生
v0=0.95
w0=20
atPi2=0
showNeg=0
outRoot=          # 留空 = GUI 文件所在目录
outDirName=       # 留空 = 按绘图函数默认规则命名
previewImage=sweep_default/01_baseline.png
```

默认位置为 MATLAB 的 `prefdir()`（用户配置目录，打包成 .exe 后仍可写）。  
用环境变量 `THETA_SWEEP_GUI_CONFIG` 可指定其它路径。

`ts_gui_core('config_load')` 在文件不存在时会自动写入出厂默认值；  
`ts_gui_core('config_save', cfg)` 由配置页的「保存」按钮调用。

---

## 7. 如何新增一个绘图函数（示例步骤）

1. 新函数 `theta_f3.m` 采用同样的 `inputParser` 名称-值对，并支持可选 `'config'`。
2. 在 `specAll()` 里给每个参数的 `targets` 加上 `'theta_f3'`。
3. 在 `theta_sweep_run_gui.m` 的目标下拉 `String` 里加一项 `'theta_f3'`。
4. 在 `buildArgs()` 里处理该目标特有的差异（比如哪些参数不接受）。
5. 在 `GUI_使用文档.md` 补一段说明，`GUI_调用流程.md` 第 2 节补一条分支。
6. 跑 `ts_gui_core('check_sync')` 与一次实跑。

界面文件本身通常不需要改动布局——控件是参数表自动生成的。

---

## 8. 兼容性说明

- 绘图函数：新增的 `'config'` 为可选参数，不传时行为完全不变；老脚本、老调用方式照旧可用。
- 界面：使用传统 `figure` + `uicontrol`，不依赖 App Designer、`uifigure`、  
  `classdef`、`jsondecode` 或 `string`，兼容较老版本 MATLAB。
- 纯逻辑层（`ts_gui_core.m`）不触碰任何控件，可在 Octave 里单元测试；  
  Octave 的 gnuplot 后端不能绘制 uicontrol，窗口会自动保持隐藏。
- `.exe` 只是把同一个启动台用 `mcc` 打包，调用链完全相同。
