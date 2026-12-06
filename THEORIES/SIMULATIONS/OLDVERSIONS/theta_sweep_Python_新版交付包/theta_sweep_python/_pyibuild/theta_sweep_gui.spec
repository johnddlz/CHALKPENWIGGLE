# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files
from PyInstaller.utils.hooks import collect_all

datas = [('E:/大学文件/竞赛/IYPTTOCUPTTOGPT/CHALKPENWIGGLE/THEORIES/SIMULATIONS/theta_sweep_Python_新版交付包/theta_sweep_python/GUI_使用文档.md', '.'), ('E:/大学文件/竞赛/IYPTTOCUPTTOGPT/CHALKPENWIGGLE/THEORIES/SIMULATIONS/theta_sweep_Python_新版交付包/theta_sweep_python/GUI_调用流程.md', '.'), ('E:/大学文件/竞赛/IYPTTOCUPTTOGPT/CHALKPENWIGGLE/THEORIES/SIMULATIONS/theta_sweep_Python_新版交付包/theta_sweep_python/sweep_default/01_baseline_energy.png', 'sweep_default')]
binaries = []
hiddenimports = ['ts_gui_core', 'ts_gui_backend', 'ts_gui_ui', 'theta_sweep_run_gui', 'theta_sweep_config_gui', 'theta_sweep', 'theta_f2', 'slope_field', 'motion_plot', 'scipy.integrate', 'scipy._lib', 'numpy', 'PIL.ImageTk', 'matplotlib.backends.backend_agg', 'matplotlib.backends.backend_tkagg']
datas += collect_data_files('matplotlib')
tmp_ret = collect_all('scipy')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['../theta_sweep_gui.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='theta_sweep_gui',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
