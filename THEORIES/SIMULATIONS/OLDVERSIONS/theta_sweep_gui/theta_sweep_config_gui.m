function theta_sweep_config_gui()
% THETA_SWEEP_CONFIG_GUI  默认值配置界面.
%
% 这里配置的是「默认基准」: 各物理量默认值、运行开关的初始勾选状态、
% 默认输出根目录、默认输出文件夹名、预览图路径. 保存后写入纯文本配置文件
%   ts_gui_core('config_path')  ->  theta_sweep_gui_config.txt
%
% 配置值通过 theta_sweep(..., 'config', cfgStruct) 注入默认基准, 不计入 given,
% 因此不会破坏扫描图过滤、智能 w0 与输出目录默认命名规则. 详见 GUI_调用流程.md.
%
% 本界面不调用任何绘图函数.

cfg = ts_gui_core('config_load');

f = ts_gui_ui('new_fig', 'ts_gui_config', 'theta_sweep · 默认值配置', 780, 620);
delete(get(f, 'Children'));

H = struct();
H.edits  = struct();
H.flags  = struct();
H.status = [];

uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
          'Position', [20, 582, 740, 26], 'FontSize', 12, 'FontWeight', 'bold', ...
          'HorizontalAlignment', 'left', 'String', '默认值配置');

% ---- 数值默认值网格 (字段清单来自核心层, 保证是唯一同步点) ---------
H.numKeys = ts_gui_core('config_num_keys');
numKeys = H.numKeys;
colX = [20, 260, 500];
rowY = [530, 485, 440, 395];
for k = 1:numel(numKeys)
    key = numKeys{k};
    col = mod(k-1, 3) + 1;
    row = ceil(k/3);
    x = colX(col);  y = rowY(row);
    uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
              'Position', [x, y, 62, 24], 'FontSize', 9, ...
              'HorizontalAlignment', 'left', 'String', key);
    H.edits.(key) = uicontrol('Parent', f, 'Style', 'edit', 'Units', 'pixels', ...
              'Position', [x+64, y, 150, 24], 'FontSize', 9, 'String', '');
end

% ---- 运行开关的初始状态 ---------------------------------------------
uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
          'Position', [20, 350, 100, 24], 'FontSize', 9, ...
          'HorizontalAlignment', 'left', 'String', '默认勾选');
H.flags.atPi2 = uicontrol('Parent', f, 'Style', 'checkbox', ...
          'Units', 'pixels', 'Position', [120, 350, 160, 24], 'FontSize', 9, ...
          'String', 'atPi2', 'Min', 0, 'Max', 1, 'Value', 0);
H.flags.showNeg = uicontrol('Parent', f, 'Style', 'checkbox', ...
          'Units', 'pixels', 'Position', [290, 350, 160, 24], 'FontSize', 9, ...
          'String', 'showNeg', 'Min', 0, 'Max', 1, 'Value', 0);

% ---- 输出与预览设置 -------------------------------------------------
uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
          'Position', [20, 305, 90, 24], 'FontSize', 9, ...
          'HorizontalAlignment', 'left', 'String', 'outRoot');
H.edits.outRoot = uicontrol('Parent', f, 'Style', 'edit', 'Units', 'pixels', ...
          'Position', [110, 305, 530, 26], 'FontSize', 9, 'String', '');
uicontrol('Parent', f, 'Style', 'pushbutton', 'Units', 'pixels', ...
          'Position', [650, 305, 110, 26], 'FontSize', 9, 'String', '浏览…', ...
          'Callback', @(~, ~) browseDirCallback(H));

uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
          'Position', [20, 265, 100, 24], 'FontSize', 9, ...
          'HorizontalAlignment', 'left', 'String', 'outDirName');
H.edits.outDirName = uicontrol('Parent', f, 'Style', 'edit', 'Units', 'pixels', ...
          'Position', [120, 265, 640, 26], 'FontSize', 9, 'String', '');

uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
          'Position', [20, 225, 100, 24], 'FontSize', 9, ...
          'HorizontalAlignment', 'left', 'String', 'previewImage');
H.edits.previewImage = uicontrol('Parent', f, 'Style', 'edit', 'Units', 'pixels', ...
          'Position', [120, 225, 520, 26], 'FontSize', 9, 'String', '');
uicontrol('Parent', f, 'Style', 'pushbutton', 'Units', 'pixels', ...
          'Position', [650, 225, 110, 26], 'FontSize', 9, 'String', '浏览…', ...
          'Callback', @(~, ~) browseFileCallback(H));

uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
          'Position', [20, 180, 740, 38], 'FontSize', 8, ...
          'HorizontalAlignment', 'left', ...
          'String', {'数值留空 = 沿用绘图函数自带默认；outRoot 留空 = GUI 文件所在目录；', ...
                     'outDirName 留空 = 由绘图函数按输入参数自动命名（sweep_default 等）。'});

% ---- 状态栏 (须在按钮之前创建, 使按钮回调捕获到有效句柄) ------------
H.status = uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
          'Position', [20, 20, 740, 100], 'FontSize', 9, ...
          'HorizontalAlignment', 'left', 'BackgroundColor', [0.96 0.96 0.96], ...
          'String', {['配置文件：' ts_gui_core('config_path')], ...
                     '保存后，运行界面会以这些值作为默认基准。'});

% ---- 按钮行 ---------------------------------------------------------
btnX = [20, 205, 390, 575];
btnS = {'保存', '恢复出厂', '重算 I / kR', '使用文档'};
for k = 1:numel(btnS)
    switch k
        case 1, cb = @(~, ~) saveCallback(H);
        case 2, cb = @(~, ~) resetCallback(H);
        case 3, cb = @(~, ~) recalcCallback(H);
        case 4, cb = @(~, ~) ts_gui_ui('help');
    end
    uicontrol('Parent', f, 'Style', 'pushbutton', 'Units', 'pixels', ...
              'Position', [btnX(k), 138, 170, 32], 'FontSize', 9, ...
              'String', btnS{k}, 'Callback', cb);
end

fillControls(H, cfg);
end

% ============================================================== 填充控件
function fillControls(H, cfg)
numKeys = H.numKeys;
for k = 1:numel(numKeys)
    key = numKeys{k};
    v = cfg.(key);
    if isempty(v), s = ''; else, s = sprintf('%.12g', v); end
    set(H.edits.(key), 'String', s);
end
flagKeys = {'atPi2','showNeg'};
for k = 1:numel(flagKeys)
    key = flagKeys{k};
    v = cfg.(key);
    on = 0;
    if ~isempty(v)
        if (islogical(v) && v) || (isnumeric(v) && v ~= 0), on = 1; end
    end
    set(H.flags.(key), 'Value', on);
end
set(H.edits.outRoot,      'String', cfg.outRoot);
set(H.edits.outDirName,   'String', cfg.outDirName);
set(H.edits.previewImage, 'String', cfg.previewImage);
end

% ============================================================== 收集配置
function cfg = collectCfg(H)
cfg = ts_gui_core('config_default');
numKeys = H.numKeys;
for k = 1:numel(numKeys)
    key = numKeys{k};
    v = str2double(strtrim(get(H.edits.(key), 'String')));
    if isnan(v), v = []; end
    cfg.(key) = v;
end
cfg.atPi2   = (get(H.flags.atPi2,   'Value') == 1);
cfg.showNeg = (get(H.flags.showNeg, 'Value') == 1);
cfg.outRoot      = strtrim(get(H.edits.outRoot,      'String'));
cfg.outDirName   = strtrim(get(H.edits.outDirName,   'String'));
cfg.previewImage = strtrim(get(H.edits.previewImage, 'String'));
end

% ================================================================ 回调
function saveCallback(H)
try
    cfg = collectCfg(H);
    p = ts_gui_core('config_save', cfg);
    set(H.status, 'String', ...
        {'已保存。', ['配置文件：' p], ...
         '运行界面将以这些值作为默认基准；已打开的运行界面会在下次「运行」时读取。'});
catch e
    set(H.status, 'String', {'保存失败：' e.message, ...
                             '若目录只读，请设置环境变量 THETA_SWEEP_GUI_CONFIG 指向可写路径。'});
end
end

function resetCallback(H)
cfg = ts_gui_core('config_default');
fillControls(H, cfg);
try
    p = ts_gui_core('config_save', cfg);
    set(H.status, 'String', {'已恢复出厂默认值并保存。', ['配置文件：' p]});
catch e
    set(H.status, 'String', {'已恢复界面显示，但保存失败：' e.message});
end
end

function recalcCallback(H)
m = str2double(strtrim(get(H.edits.m, 'String')));
l = str2double(strtrim(get(H.edits.l, 'String')));
if isnan(m) || isnan(l) || m <= 0 || l <= 0
    set(H.status, 'String', 'm / l 需为正数才能重算 I 与 kR。');
    return;
end
Iv = m*l^2/3;
kRv = 5500*Iv;
set(H.edits.I,  'String', sprintf('%.12g', Iv));
set(H.edits.kR, 'String', sprintf('%.12g', kRv));
set(H.status, 'String', ...
    {sprintf('已重算 I=%.6g, kR=%.6g（记得点「保存」）', Iv, kRv), ...
     '公式：I = m*l^2/3，kR = 5500*I，与绘图函数的默认派生方式一致。'});
end

function browseDirCallback(H)
p = ts_gui_ui('browse_dir', strtrim(get(H.edits.outRoot, 'String')));
if isempty(p)
    set(H.status, 'String', ...
        '当前环境不支持目录选择，请直接在 outRoot 输入框填写绝对路径。');
else
    set(H.edits.outRoot, 'String', p);
    set(H.status, 'String', ['已选择：' p '（记得点「保存」）']);
end
end

function browseFileCallback(H)
p = ts_gui_ui('browse_file', ts_gui_core('root'));
if isempty(p)
    set(H.status, 'String', ...
        '当前环境不支持文件选择，请直接在 previewImage 输入框填写路径。');
else
    set(H.edits.previewImage, 'String', p);
    set(H.status, 'String', ['已选择：' p '（记得点「保存」）']);
end
end
