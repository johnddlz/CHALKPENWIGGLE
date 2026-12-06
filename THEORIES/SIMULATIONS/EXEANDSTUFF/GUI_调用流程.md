# theta_sweep Python 界面与绘图调用

`theta_sweep_gui.py` 是启动台、绘图子进程和交互查看器的共同入口。运行页通过 `ts_gui_core.build_args()` 组装本次输入。绘图进程走 `--run-cli`，由 `ts_gui_backend.py` 注入配置默认值、捕获日志，再调用绘图入口。运行页通过队列在 Tk 主线程接收结果。草图预览调用同一入口的 `--preview`，使用临时目录，以免改动正式图集。

`theta_sweep.py` 解 ODE、选起步段、处理各参数扫描。`motion_plot.py` 实现基准图、放大图和交互窗口并调用 `slope_field.py`。两种坐标下斜率场分别使用方向 `(1, du/dtheta)` 和 `(2*w, du/dtheta)`。配置键 colorPrime 兼容旧版，运行页现将其转为 --color-curves，控制两个绘图目标的实线着色。未来的运动曲线可将实线的 Line2D 传给 motion_plot.color_motion；可指定解析斜率或其他方程的相切参数函数。交互窗的「显示斜率场」控制两个标签页的扇形和方向短线，隐藏时继续绘制曲线色带。交互窗载入输出目录的 `params.json` 后求解一次，拖动和缩放后调整角度标记并重建斜率场图层。两个密度滑块将倍数传给 slope_field.draw_fans 的 background_density 和 curve_density。

`ts_gui_core._spec_raw()` 保存参数、GUI 类型和目标的映射。`python ts_gui_core.py check_sync` 核对数值参数和配置字段。修改参数入口时也应检查 `build_args()`、运行页控件，以及 `theta_sweep.md` 的操作示例。PyInstaller 的模块与资源清单在 `build_exe.py`。
