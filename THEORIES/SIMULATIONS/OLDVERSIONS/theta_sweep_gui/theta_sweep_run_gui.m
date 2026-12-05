function theta_sweep_run_gui()
% THETA_SWEEP_RUN_GUI  参数输入与运行界面.
%
% 页面只标注变量名, 不放任何说明文字; 含义与当前默认值放在输入框的悬停提示里.
% 输入框留空 = 本次不输入该参数 (沿用「配置默认值」里的基准, 且不计入 given),
% 输出文件夹名留空 = 由绘图函数按输入参数自动命名.
%
% 本文件不实现任何绘图逻辑: 点「运行」时
%   ts_gui_core('build_args') -> feval('theta_sweep' 或 'theta_f2', args{:})
% 是唯一调用绘图函数的地方. 详见 GUI_调用流程.md.

% 动态 feval 不被 MATLAB Compiler 的静态依赖分析发现, 用 pragma 显式声明,
% 保证 make_gui_exe.m 打包成 .exe 时两个绘图函数会被一起编译进去.
%#function theta_sweep
%#function theta_f2

cfg = ts_gui_core('config_load');
sp  = ts_gui_core('spec');

f = ts_gui_ui('new_fig', 'ts_gui_run', 'theta_sweep · 参数输入与运行', 760, 520);
delete(get(f, 'Children'));

H = struct();
H.ctrl  = struct();   % 参数名 -> 输入控件句柄
H.lab   = struct();   % 参数名 -> 变量名标签句柄
H.status = [];
H.target = [];
H.outName = [];

uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
          'Position', [20, 484, 720, 26], 'FontSize', 12, 'FontWeight', 'bold', ...
          'HorizontalAlignment', 'left', 'String', '参数输入与运行');

% ---- 目标函数 / 输出文件夹特别命名 ----------------------------------
uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
          'Position', [20, 444, 82, 24], 'FontSize', 9, ...
          'HorizontalAlignment', 'left', 'String', '目标函数');
H.target = uicontrol('Parent', f, 'Style', 'popupmenu', 'Units', 'pixels', ...
          'Position', [100, 442, 180, 26], 'FontSize', 9, ...
          'String', {'theta_sweep', 'theta_f2'}, 'Value', 1);

uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
          'Position', [310, 444, 110, 24], 'FontSize', 9, ...
          'HorizontalAlignment', 'left', 'String', '输出文件夹名');
H.outName = uicontrol('Parent', f, 'Style', 'edit', 'Units', 'pixels', ...
          'Position', [420, 442, 320, 26], 'FontSize', 9, ...
          'String', cfg.outDirName);
try
    set(H.outName, 'TooltipString', ...
        '留空 = 由绘图函数按输入参数自动命名 (sweep_default / sweep_mu_0.55 / ...)');
catch
end

% ---- 参数网格: 只标注变量名 ----------------------------------------
colX = [20, 260, 500];
rowY = [390, 345, 300, 255];
numSp = sp(strcmp({sp.kind}, 'num'));
flagSp = sp(strcmp({sp.kind}, 'flag'));
for k = 1:numel(numSp)
    s = numSp(k);
    col = mod(k-1, 3) + 1;
    row = ceil(k/3);
    x = colX(col);  y = rowY(row);
    H.lab.(s.key) = uicontrol('Parent', f, 'Style', 'text', ...
        'Units', 'pixels', 'Position', [x, y, 62, 24], 'FontSize', 9, ...
        'HorizontalAlignment', 'left', 'String', s.label);
    H.ctrl.(s.key) = uicontrol('Parent', f, 'Style', 'edit', ...
        'Units', 'pixels', 'Position', [x+64, y, 150, 24], 'FontSize', 9, ...
        'String', '');
    try
        set(H.ctrl.(s.key), 'TooltipString', defaultTip(cfg, s));
    catch
    end
end
for k = 1:numel(flagSp)
    s = flagSp(k);
    x = 20 + (k-1)*240;  y = 215;
    H.lab.(s.key) = uicontrol('Parent', f, 'Style', 'checkbox', ...
        'Units', 'pixels', 'Position', [x, y, 220, 24], 'FontSize', 9, ...
        'String', s.label, 'Value', 0, 'Min', 0, 'Max', 1);
    H.ctrl.(s.key) = H.lab.(s.key);
    try
        set(H.ctrl.(s.key), 'TooltipString', s.tip);
    catch
    end
end

% ---- 状态栏 (初始即承载极简规则说明, 页面本身无说明文字) ------------
% 注意: 必须在按钮之前创建, 否则按钮回调按值捕获的 H.status 会是空句柄.
H.status = uicontrol('Parent', f, 'Style', 'text', 'Units', 'pixels', ...
          'Position', [20, 20, 720, 105], 'FontSize', 9, ...
          'HorizontalAlignment', 'left', 'BackgroundColor', [0.96 0.96 0.96], ...
          'String', {'就绪。留空 = 不输入该参数；输出文件夹名留空 = 按默认规则命名。', ...
                     '详细规则见「使用文档」。'}, 'UserData', '');

% ---- 按钮行 ---------------------------------------------------------
btnX = [20, 164, 308, 452, 596];
btnS = {'运行', '清空', '预览', '使用文档', '打开输出目录'};
for k = 1:numel(btnS)
    cb = @(~, ~) deal(0);
    switch k
        case 1, cb = @(~, ~) runCallback(H);
        case 2, cb = @(~, ~) clearCallback(H);
        case 3, cb = @(~, ~) ts_gui_ui('preview');
        case 4, cb = @(~, ~) ts_gui_ui('help');
        case 5, cb = @(~, ~) openOutDir(H);
    end
    uicontrol('Parent', f, 'Style', 'pushbutton', 'Units', 'pixels', ...
              'Position', [btnX(k), 140, 134, 32], 'FontSize', 9, ...
              'String', btnS{k}, 'Callback', cb);
end

set(H.target, 'Callback', @(~, ~) targetCallback(H));
targetCallback(H);
end

% ==================================================================== 提示
function t = defaultTip(cfg, s)
t = s.tip;
if isfield(cfg, s.key)
    v = cfg.(s.key);
    if isnumeric(v) && ~isempty(v) && isscalar(v)
        t = [t ' | 当前默认 ' sprintf('%.6g', v)];
    end
end
end

% ================================================================ 目标切换
function target = getTarget(H)
items = get(H.target, 'String');
v = get(H.target, 'Value');
if iscell(items)
    target = items{v};
else
    target = items;
end
end

function targetCallback(H)
target = getTarget(H);
sp = ts_gui_core('spec');
for k = 1:numel(sp)
    s = sp(k);
    if any(strcmp(s.targets, target)), vis = 'on'; else, vis = 'off'; end
    if isfield(H.ctrl, s.key)
        try
            set(H.ctrl.(s.key), 'Visible', vis);
            set(H.lab.(s.key),  'Visible', vis);
        catch
        end
    end
end
end

% ==================================================================== 清空
function clearCallback(H)
cfg = ts_gui_core('config_load');
sp = ts_gui_core('spec');
for k = 1:numel(sp)
    s = sp(k);
    if ~isfield(H.ctrl, s.key), continue; end
    if strcmp(s.kind, 'flag')
        v = 0;
        if isfield(cfg, s.key) && ~isempty(cfg.(s.key))
            if (islogical(cfg.(s.key)) && cfg.(s.key)) || ...
               (isnumeric(cfg.(s.key)) && cfg.(s.key) ~= 0)
                v = 1;
            end
        end
        try
            set(H.ctrl.(s.key), 'Value', v);
        catch
        end
    else
        try
            set(H.ctrl.(s.key), 'String', '');
        catch
        end
    end
end
try
    set(H.outName, 'String', cfg.outDirName);
catch
end
try
    set(H.status, 'String', ...
        {'已清空。留空 = 不输入该参数；输出文件夹名留空 = 按默认规则命名。', ...
         '详细规则见「使用文档」。'});
catch
end
end

% ==================================================== 收集输入并组装参数
function inp = collectInput(H, target)
sp = ts_gui_core('spec');
inp = struct();
for k = 1:numel(sp)
    s = sp(k);
    if ~any(strcmp(s.targets, target)), continue; end
    if ~isfield(H.ctrl, s.key), continue; end
    if strcmp(s.kind, 'flag')
        mx = 1;
        try
            mx = get(H.ctrl.(s.key), 'Max');
        catch
        end
        inp.(s.key) = (get(H.ctrl.(s.key), 'Value') == mx);
    else
        v = str2double(strtrim(get(H.ctrl.(s.key), 'String')));
        if isnan(v), v = []; end
        inp.(s.key) = v;
    end
end
try
    inp.outDirName = strtrim(get(H.outName, 'String'));
catch
    inp.outDirName = '';
end
end

% ==================================================================== 运行
function runCallback(H)
cfg = ts_gui_core('config_load');
target = getTarget(H);
inp = collectInput(H, target);
try
    r = ts_gui_core('build_args', cfg, inp, target);
    set(H.status, 'String', '正在生成图集…（详细输出见命令行窗口）');
    try
        drawnow;
    catch
    end
    figsBefore = findobj(0, 'Type', 'figure');
    txt = evalc('feval(target, r.args{:})');
    fprintf('%s', txt);                     % 回显到命令行, 便于查看完整结果
    od = parseOutDir(txt);
    closeNewFigs(figsBefore);
    n = 0;
    if ~isempty(od) && exist(od, 'dir') == 7
        n = numel(dir(fullfile(od, '*.png')));
    end
    if isempty(od), od = '(见命令行窗口最后一行)'; end
    set(H.status, 'UserData', od);
    set(H.status, 'String', ...
        {sprintf('完成：%d 张图 + params.json', n), ...
         ['输出：' od], ...
         r.summary});
catch e
    set(H.status, 'String', ...
        {'运行失败：' e.message, ...
         '可点「使用文档」查看参数与规则，或检查命令行窗口的错误输出。'});
end
end

function od = parseOutDir(txt)
od = '';
lns = regexp(txt, '\r?\n', 'split');
for k = numel(lns):-1:1
    if isempty(lns{k}), continue; end
    ix = strfind(lns{k}, '->');
    if ~isempty(ix) && ~isempty(strfind(lns{k}, 'figures'))
        od = strtrim(lns{k}(ix(end)+2:end));
        return;
    end
end
end

function closeNewFigs(before)
try
    after = findobj(0, 'Type', 'figure');
    for k = 1:numel(after)
        h = after(k);
        if ~any(h == before) && ishandle(h)
            close(h);
        end
    end
catch
end
end

% ============================================================ 打开输出目录
function openOutDir(H)
od = '';
try
    od = get(H.status, 'UserData');
catch
end
if isempty(od) || exist(od, 'dir') ~= 7
    try
        set(H.status, 'String', '请先点「运行」生成图集，再打开输出目录。');
    catch
    end
    return;
end
try
    if ispc
        winopen(od);
    else
        web(['file://' od], '-browser');
    end
catch
end
end
