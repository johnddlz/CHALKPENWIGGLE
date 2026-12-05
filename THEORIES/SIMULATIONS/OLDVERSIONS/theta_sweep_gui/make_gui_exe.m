function make_gui_exe()
% MAKE_GUI_EXE  把图形界面启动台打包成独立可执行程序 (可选).
%
%   >> make_gui_exe
%
% 需要安装 MATLAB Compiler (提供 mcc). 产物在 gui_dist/ :
%   Windows : theta_sweep_gui.exe
%   Linux/Mac: theta_sweep_gui (需 MATLAB Runtime)
%
% 打包后双击即可打开启动台, 不需要在命令行输代码.
% 打包脚本会自动把两份文档和 baseline 预览图附加进去.
%
% 没有 MATLAB Compiler 也能用: 直接在 MATLAB 命令行运行 >> theta_sweep_gui,
% 或建一个快捷方式指向 matlab -r "theta_sweep_gui", 功能完全相同.
%
% 注意: 运行界面用 feval('theta_sweep', ...) 动态调用绘图函数, 静态依赖
% 分析看不到, 因此 theta_sweep_run_gui.m 里写了 %#function 提示打包器包含它们.

here = fileparts(mfilename('fullpath'));
if isempty(here)
    here = pwd;
end

if ~(exist('mcc', 'file') == 2 || exist('mcc', 'builtin') == 5)
    error('make_gui_exe:NoCompiler', ...
          ['未检测到 MATLAB Compiler (mcc)。\n' ...
           '可直接在 MATLAB 命令行运行 >> theta_sweep_gui，功能完全相同。']);
end

outdir = fullfile(here, 'gui_dist');
if ~exist(outdir, 'dir')
    mkdir(outdir);
end

args = {'-m', fullfile(here, 'theta_sweep_gui.m'), '-d', outdir, '-v'};
extra = {fullfile(here, 'GUI_使用文档.md'), ...
         fullfile(here, 'GUI_调用流程.md'), ...
         fullfile(here, 'sweep_default', '01_baseline.png')};
for k = 1:numel(extra)
    if exist(extra{k}, 'file') == 2
        args = [args, {'-a', extra{k}}]; %#ok<AGROW>
    else
        fprintf('提示: 附加文件不存在, 已跳过 %s\n', extra{k});
    end
end

try
    mcc(args{:});
catch e
    error('make_gui_exe:MccFailed', 'mcc 打包失败: %s', e.message);
end

fprintf('\n打包完成 -> %s\n', outdir);
fprintf('双击 theta_sweep_gui 即可打开启动台。\n');
fprintf('配置文件默认写在用户配置目录; 需要固定位置请设置环境变量 THETA_SWEEP_GUI_CONFIG。\n');
fprintf('若打包后「使用文档」或「预览」找不到文件, 把两份 .md 与 baseline PNG 复制到 .exe 同目录即可。\n');
end
