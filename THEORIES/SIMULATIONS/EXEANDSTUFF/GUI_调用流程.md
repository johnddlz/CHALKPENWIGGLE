# theta_sweep Python 界面与绘图调用

`theta_sweep_gui.py` 是启动台、绘图子进程和交互查看器的共同入口。运行页通过 `ts_gui_core.build_args()` 组装本次输入。绘图进程走 `--run-cli`，由 `ts_gui_backend.py` 注入配置默认值、捕获日志，再调用绘图入口。运行页通过队列在 Tk 主线程接收结果。草图预览调用同一入口的 `--preview`，使用临时目录，以免改动正式图集。

`theta_sweep.py` 解 ODE、选起步段、处理各参数扫描。`motion_plot.py` 实现基准图、放大图和交互窗口并调用 `slope_field.py`。两种坐标下斜率场分别使用方向 `(1, du/dtheta)` 和 `(2*w, du/dtheta)`。配置键 colorPrime 兼容旧版，运行页结合 colorFamily 转成 --color-curves 或 --color-pressure，传给绘图后端。未来的运动曲线可将实线的 Line2D 传给 motion_plot.color_motion；可指定解析斜率或其他方程的相切参数函数。交互窗用两个背景开关分别控制摩擦场和接触场。非模态面板另外提供 muS、muM 和 forceZero 开关，独立传给 render_fields 的 features 参数。曲上扇形和曲线可单独切换，每个阶段还可分别设置实线颜色和扇形使用的场。窗口载入 params.json 后求解一次，两个坐标视图共享接触事件和压力尺度。斜率场密度滑块传入 slope_field.render_fields。

`ts_gui_core._spec_raw()` 保存参数、GUI 类型和目标的映射。`python ts_gui_core.py check_sync` 核对数值参数和配置字段。修改参数入口时也应检查 `build_args()`、运行页控件，以及 `theta_sweep.md` 的操作示例。PyInstaller 的模块与资源清单在 `build_exe.py`。

`theta_sweep.scanVals` 根据显式输入决定局部扫描范围，`scan_case` 每次只变更一个参数。`export_summaries` 调用同一运动求解器，读取各特征角。`motion_plot.export_diagnostics` 遍历 `field_styles` 注册的场，并按各自的方向、颜色刻度及转换点元数据出图。
