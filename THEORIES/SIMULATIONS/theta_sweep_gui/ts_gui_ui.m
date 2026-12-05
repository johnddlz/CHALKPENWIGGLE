function varargout = ts_gui_ui(op, varargin)
% TS_GUI_UI  三个界面共用的窗口/控件辅助 (传统 figure + uicontrol).
%
% 用传统控件而非 uifigure/App Designer, 是为了兼容老版本 MATLAB 与 Octave,
% 也让界面完全由纯文本 .m 文件描述, 便于随绘图代码一起版本管理与同步.
%
% 操作码:
%   'new_fig'   (tag, name, w, h) -> figure 句柄 (同 tag 已存在则复用并置前)
%   'help'      ()                -> 打开只读的「使用文档」窗口
%   'preview'   (cfg)             -> 打开 baseline 预览窗口
%   'browse_dir'(start)           -> 目录选择 (不支持时返回 '')
%   'browse_file'(start, filter)  -> 文件选择 (不支持时返回 '')

if nargin < 1
    error('ts_gui_ui:NoOp', '需要操作码');
end
switch lower(op)
    case 'new_fig',     out = newFig(varargin{:});
    case 'help',        out = helpWindow();
    case 'preview',     out = previewWindow(varargin{:});
    case 'browse_dir',  out = browseDir(varargin{:});
    case 'browse_file', out = browseFile(varargin{:});
    otherwise
        error('ts_gui_ui:BadOp', '未知操作码: %s', op);
end
varargout{1} = out;
end

% ==================================================================== 窗口
function f = newFig(tag, name, w, h) %#ok<DEFNU>
if nargin < 4, h = 400; end
if nargin < 3, w = 640; end
if nargin < 2, name = tag; end
old = [];
try
    old = findobj(0, 'Tag', tag);
catch
    old = [];
end
if ~isempty(old)
    f = old(1);
    try
        figure(f);
    catch
    end
    return;
end
f = figure('Tag', tag, 'Name', name, 'NumberTitle', 'off', ...
           'MenuBar', 'none', 'ToolBar', 'none', 'Resize', 'off', ...
           'Units', 'pixels', 'Position', [100, 100, w, h], ...
           'Visible', 'off');
centerFig(f, w, h);
% MATLAB 正常显示. Octave 的 gnuplot 后端无法绘制 uicontrol, 保持窗口隐藏,
% 这样在无显示环境 / 自动化里仍能构建控件与执行回调而不报错.
if ~wantHeadless()
    try
        set(f, 'Visible', 'on');
    catch
    end
end
end

function tf = wantHeadless()
tf = ~isempty(getenv('TS_GUI_HEADLESS'));
if tf
    return;
end
try
    if exist('OCTAVE_VERSION', 'builtin') == 5
        tk = graphics_toolkit();
        tf = strcmpi(tk, 'gnuplot');
    end
catch
    tf = false;
end
end

function centerFig(f, w, h)
try
    sz = get(0, 'ScreenSize');
catch
    sz = [1, 1, 1280, 800];
end
if numel(sz) < 4 || sz(3) < w || sz(4) < h
    sz = [1, 1, max(1280,w+40), max(800,h+40)];
end
x = max(1, round((sz(3) - w)/2));
y = max(1, round((sz(4) - h)/2));
try
    set(f, 'Units', 'pixels', 'Position', [x, y, w, h]);
catch
end
end

% ================================================================ 使用文档窗口
function f = helpWindow()
f = ts_gui_ui('new_fig', 'ts_gui_help', '使用文档', 780, 600);
delete(get(f, 'Children'));        % 复用旧窗口时先清空
uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
          'Position', [16, 562, 748, 24], 'String', 'theta_sweep GUI 使用文档', ...
          'FontSize', 11, 'FontWeight', 'bold', 'HorizontalAlignment', 'left');
txt = ts_gui_core('help_text');
he = uicontrol('Parent', f, 'Style', 'edit', 'Units', 'pixels', ...
               'Position', [16, 62, 748, 490], 'Max', 2, 'Min', 0, ...
               'HorizontalAlignment', 'left', 'FontSize', 9, 'String', txt);
try
    set(he, 'Enable', 'inactive');   % 只读 (部分 Octave 版本不支持, 忽略)
catch
end
uicontrol('Parent', f, 'Style', 'pushbutton', 'Units', 'pixels', ...
          'Position', [16, 16, 220, 32], 'String', '用系统程序打开 .md', ...
          'Callback', @(~, ~) openDoc());
uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
          'Position', [250, 16, 514, 32], 'HorizontalAlignment', 'left', ...
          'FontSize', 8, 'String', ['文件: ' ts_gui_core('doc_file')]);
end

function openDoc()
f = ts_gui_core('doc_file');
if exist(f, 'file') ~= 2, return; end
try
    if ispc
        winopen(f);
    else
        web(['file://' f], '-browser');
    end
catch
end
end

% ================================================================== 预览窗口
function f = previewWindow(cfg) %#ok<DEFNU>
if nargin < 1, cfg = ts_gui_core('config_load'); end
pf = ts_gui_core('preview_file', cfg);
f = ts_gui_ui('new_fig', 'ts_gui_preview', 'baseline 预览', 1020, 480);
delete(get(f, 'Children'));
if exist(pf, 'file') ~= 2
    uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
              'Position', [20, 210, 980, 60], 'FontSize', 11, ...
              'String', ['未找到预览图:' char(10) pf char(10) ...
                         '可在「配置默认值」里修改 previewImage 路径.']);
    return;
end
try
    img = imread(pf);
    ax = axes('Parent', f, 'Units', 'pixels', 'Position', [20, 50, 980, 400]);
    image('CData', img, 'Parent', ax);
    axis(ax, 'image');
    axis(ax, 'off');
    uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
              'Position', [20, 16, 980, 26], 'FontSize', 8, ...
              'HorizontalAlignment', 'left', 'String', pf);
catch e
    uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
              'Position', [20, 210, 980, 60], 'FontSize', 10, ...
              'String', ['预览图读取失败: ' e.message]);
end
end

% ================================================================ 路径选择
function p = browseDir(startPath) %#ok<DEFNU>
if nargin < 1 || isempty(startPath), startPath = ts_gui_core('root'); end
p = '';
if ~(exist('uigetdir', 'file') == 2 || exist('uigetdir', 'builtin') == 5)
    return;
end
try
    d = uigetdir(startPath, '选择默认输出根目录');
    if ischar(d), p = d; end
catch
    p = '';
end
end

function p = browseFile(startPath, filterSpec) %#ok<DEFNU>
if nargin < 1 || isempty(startPath), startPath = ts_gui_core('root'); end
if nargin < 2, filterSpec = {'*.png;*.jpg;*.jpeg', '图片文件'}; end
p = '';
if ~(exist('uigetfile', 'file') == 2 || exist('uigetfile', 'builtin') == 5)
    return;
end
try
    [nm, dr] = uigetfile(filterSpec, '选择预览图', startPath);
    if ischar(nm), p = fullfile(dr, nm); end
catch
    p = '';
end
end
