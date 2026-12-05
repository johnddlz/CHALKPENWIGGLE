function varargout = ts_gui_core(op, varargin)
% TS_GUI_CORE  theta_sweep 图形界面的共享核心 (纯逻辑, 无 UI 控件, 可独立测试).
%
% 这是三个界面文件与绘图函数之间唯一的逻辑层, 调用链:
%   theta_sweep_gui / theta_sweep_run_gui / theta_sweep_config_gui
%        ->  ts_gui_core(...)  ->  theta_sweep(...) / theta_f2(...)
% 界面只负责摆放控件与收集输入, 不含任何绘图或数值计算.
%
% 操作码 (第一个参数 op):
%   'root'            本 GUI 文件所在目录
%   'spec'            参数表 struct 数组; GUI 控件与绘图函数参数的唯一映射
%   'config_num_keys' 配置页可编辑的数值默认值字段 (顺序即控件顺序)
%   'config_path'     配置文件完整路径
%   'config_default'  出厂默认配置 struct
%   'config_load'     读取配置; 文件不存在时用出厂默认创建
%   'config_save'     保存配置:   ts_gui_core('config_save', cfg)
%   'build_args'      组装名称-值对: ts_gui_core('build_args', cfg, inp, target)
%                     返回 struct: .args (cell), .summary (char), .outdir (char)
%   'check_sync'      比对 spec 与 theta_sweep.m 的 addParameter 列表
%   'doc_file'        GUI_使用文档.md 完整路径
%   'preview_file'    预览图路径: ts_gui_core('preview_file', cfg)
%   'help_text'       帮助窗口显示的文本 (读取 GUI_使用文档.md)
%
% 兼容性: MATLAB R2014b+ / Octave. 不用 classdef / uifigure / jsondecode / string,
% 因此老版本 MATLAB 也能运行, 且便于用 Octave 对全部操作码做单元测试.
%
% ---------------------------------------------------------------------------
% 【同步规则】绘图函数 theta_sweep.m / theta_f2.m 增删参数或改名时, 必须:
%   1. 更新本文件的 specAll() 参数表 (新增/修改/删除对应行与 targets);
%   2. 运行 ts_gui_core('check_sync') 确认 .ok == true;
%   3. 同步更新 GUI_使用文档.md 的参数表与 GUI_调用流程.md 的同步清单.
% 运行界面与配置界面都从 specAll() 自动生成控件, 通常无需改动.
% ---------------------------------------------------------------------------

if nargin < 1
    error('ts_gui_core:NoOp', '需要操作码, 例如 ts_gui_core(''spec'')');
end

switch lower(op)
    case 'root',            out = guiRoot();
    case 'spec',            out = specAll();
    case 'config_num_keys', out = cfgNumKeys();
    case 'config_path',     out = cfgPath();
    case 'config_default',  out = cfgDefault();
    case 'config_load',     out = cfgLoad();
    case 'config_save',     out = cfgSaveChecked(varargin{:});
    case 'build_args',      out = buildArgsChecked(varargin{:});
    case 'check_sync',      out = checkSync();
    case 'doc_file',        out = docFile();
    case 'preview_file',    out = previewFileChecked(varargin{:});
    case 'help_text',       out = helpText();
    otherwise
        error('ts_gui_core:BadOp', '未知操作码: %s', op);
end
varargout{1} = out;
end

% ===================================================================== 分派包装
function out = cfgSaveChecked(cfg) %#ok<DEFNU>
if nargin < 1, error('ts_gui_core:Args', 'config_save 需要 cfg'); end
cfgSave(cfg);
out = cfgPath();
end

function out = buildArgsChecked(cfg, inp, target) %#ok<DEFNU>
if nargin < 3, target = 'theta_sweep'; end
if nargin < 2, inp = struct(); end
if nargin < 1, cfg = cfgLoad(); end
out = buildArgs(cfg, inp, target);
end

function out = previewFileChecked(cfg) %#ok<DEFNU>
if nargin < 1, cfg = cfgLoad(); end
out = previewFile(cfg);
end

% ======================================================================== 路径
function d = guiRoot()
p = mfilename('fullpath');
d = fileparts(p);
if isempty(d), d = pwd; end
end

function f = cfgPath()
% 配置文件放在用户配置目录 (MATLAB: prefdir; Octave/无 prefdir: HOME),
% 这样打包成 .exe 后仍可写. 可用环境变量 THETA_SWEEP_GUI_CONFIG 覆盖.
f = getenv('THETA_SWEEP_GUI_CONFIG');
if ~isempty(f), return; end
d = '';
try
    d = prefdir();
catch
    d = '';
end
if isempty(d)
    d = getenv('HOME');
end
if isempty(d), d = pwd; end
f = fullfile(d, 'theta_sweep_gui_config.txt');
end

function f = docFile()
f = fullfile(guiRoot(), 'GUI_使用文档.md');
end

function f = previewFile(cfg)
p = '';
if isstruct(cfg) && isfield(cfg,'previewImage'), p = cfg.previewImage; end
if isempty(p), p = 'sweep_default/01_baseline.png'; end
if ~ischar(p), p = ''; end
if isempty(p)
    f = fullfile(guiRoot(), 'sweep_default', '01_baseline.png');
elseif isAbsPath(p)
    f = p;
else
    f = fullfile(guiRoot(), p);
end
end

function tf = isAbsPath(p)
tf = false;
if isempty(p), return; end
if p(1) == '/' || p(1) == '\', tf = true; return; end
if numel(p) >= 2 && p(2) == ':', tf = true; return; end
if numel(p) >= 2 && (p(1) == '\' || p(1) == '/'), tf = true; end
end

function s = helpText()
f = docFile();
if exist(f, 'file') == 2
    s = fileread(f);
else
    s = ['未找到使用文档: ' f char(10) ...
         '请确认 GUI_使用文档.md 与 GUI 文件位于同一目录.'];
end
end

% ==================================================================== 参数表
function sp = specAll()
% 唯一同步点: 绘图函数参数 <-> GUI 控件.
%   key      传给绘图函数的名称-值对名
%   label    界面上显示的变量名 (保持简短, 不写解释)
%   kind     'num' 数值输入框 | 'flag' 复选框
%   tip      鼠标悬停提示 (不占页面)
%   targets  该参数对哪些绘图函数有效
sp = struct('key',{}, 'label',{}, 'kind',{}, 'tip',{}, 'targets',{});
both = {'theta_sweep','theta_f2'};
one  = {'theta_sweep'};

sp(end+1) = mkSpec('mu',     'mu',     'num',  '动摩擦系数 mu_m (默认 0.4)',            both);
sp(end+1) = mkSpec('muS',    'muS',    'num',  '静摩擦系数 mu_s (默认 0.6)',            one);
sp(end+1) = mkSpec('m',      'm',      'num',  '质量 kg (默认 0.01)',                   both);
sp(end+1) = mkSpec('l',      'l',      'num',  '半长 m (默认 0.05)',                    both);
sp(end+1) = mkSpec('I',      'I',      'num',  '转动惯量 kg*m^2 (默认 m*l^2/3)',        both);
sp(end+1) = mkSpec('kR',     'kR',     'num',  '刚度 N*m (默认 5500*I)',                both);
sp(end+1) = mkSpec('omega2', 'omega2', 'num',  '实测刚度比 kR/I (s^-2); 给出时 kR=omega2*I', both);
sp(end+1) = mkSpec('F0',     'F0',     'num',  '初始力 N (默认 0.25)',                  both);
sp(end+1) = mkSpec('th0',    'th0',    'num',  '初始角 rad (留空由 mu 派生)',            both);
sp(end+1) = mkSpec('v0',     'v0',     'num',  '粉笔相对速度 m/s (默认 0.95)',           both);
sp(end+1) = mkSpec('w0',     'w0',     'num',  '初始角速度 rad/s (默认 20)',             both);
sp(end+1) = mkSpec('atPi2',  'atPi2',  'flag', 'theta0 精确取 pi/2 + 中心视窗',          both);
sp(end+1) = mkSpec('showNeg','showNeg','flag', '额外输出负支专用图 09_negative.png',     both);
end

function s = mkSpec(key, label, kind, tip, targets)
s = struct('key',key, 'label',label, 'kind',kind, 'tip',tip, ...
           'targets',{targets});
end

% ================================================================ 配置读写
function cfg = cfgDefault()
cfg = struct();
cfg.mu     = 0.4;
cfg.muS    = 0.6;
cfg.m      = 0.01;
cfg.l      = 0.05;
cfg.I      = cfg.m*cfg.l^2/3;      % 8.33333e-06
cfg.kR     = 5500*cfg.I;           % 0.0458333
cfg.F0     = 0.25;
cfg.th0    = [];                   % 留空 -> 由 mu 派生
cfg.v0     = 0.95;
cfg.w0     = 20;
cfg.atPi2  = false;                % 运行界面复选框的初始状态
cfg.showNeg= false;
cfg.outRoot     = '';              % 留空 -> 绘图函数所在目录
cfg.outDirName  = '';              % 留空 -> 由绘图函数按默认规则命名
cfg.previewImage= 'sweep_default/01_baseline.png';
end

function keys = cfgKeyList()
keys = {'mu','muS','m','l','I','kR','F0','th0','v0','w0', ...
        'atPi2','showNeg','outRoot','outDirName','previewImage'};
end

function keys = cfgNumKeys()
% 配置页显示并可编辑的数值默认值; 顺序即控件排布顺序.
% 与 specAll() 的 num 项保持一致 (omega2 是便利入口, 没有默认值, 故不在此列).
keys = {'mu','muS','m','l','I','kR','F0','th0','v0','w0'};
end

function cfg = cfgLoad()
cfg = cfgDefault();
f = cfgPath();
if exist(f, 'file') ~= 2
    % 首次运行自动创建; 目录只读时仅使用内存中的出厂默认值
    try
        cfgSave(cfg);
    catch
    end
    return;
end
fid = fopen(f, 'r');
if fid < 0, return; end
while true
    ln = fgetl(fid);
    if ~ischar(ln), break; end
    ln = strtrim(ln);
    if isempty(ln) || ln(1) == '#', continue; end
    ix = find(ln == '=', 1);
    if isempty(ix), continue; end
    key = strtrim(ln(1:ix-1));
    val = strtrim(ln(ix+1:end));
    if isempty(key) || ~isfield(cfg, key), continue; end
    if isempty(val)
        cfg.(key) = '';
    elseif any(strcmp(key, {'outRoot','outDirName','previewImage'}))
        cfg.(key) = val;
    else
        n = str2double(val);
        if ~isnan(n), cfg.(key) = n; end
    end
end
fclose(fid);
end

function cfgSave(cfg)
f = cfgPath();
fid = fopen(f, 'w');
if fid < 0
    error('ts_gui_core:WriteFail', '无法写入配置文件: %s', f);
end
fprintf(fid, '# theta_sweep GUI 默认配置 (由「配置默认值」界面生成, 也可手工编辑)\n');
fprintf(fid, '# 数值留空 = 沿用绘图函数自带默认; outRoot 留空 = GUI 文件所在目录\n');
fprintf(fid, '# outDirName 留空 = 由绘图函数按输入参数自动命名 (sweep_default 等)\n');
keys = cfgKeyList();
for k = 1:numel(keys)
    key = keys{k};
    if ~isfield(cfg, key), v = ''; else, v = cfg.(key); end
    fprintf(fid, '%s=%s\n', key, valToText(v));
end
fclose(fid);
end

function s = valToText(v)
if isempty(v)
    s = '';
elseif ischar(v)
    s = v;
elseif islogical(v)
    s = sprintf('%d', double(v));
elseif isnumeric(v) && isscalar(v)
    s = sprintf('%.12g', v);
else
    s = '';
end
end

% ============================================================ 组装调用参数
function r = buildArgs(cfg, inp, target)
% 核心: 把「配置默认基准」与「用户本次显式输入」分开.
%   - 默认基准通过 'config' 传入, 它不进入 given, 因此扫描图过滤、
%     智能 w0、输出目录默认命名规则全部保持绘图函数原有行为.
%   - 用户真正填写的字段才作为普通名称-值对传入, 正确计入 given.
if ~isstruct(cfg), cfg = cfgDefault(); end
if ~isstruct(inp), inp = struct(); end
if ~ischar(target), target = 'theta_sweep'; end

args = {};

% (1) 默认基准 struct: 只放 defaultParams 认识的字段 + outRoot
cb = struct();
baseKeys = {'mu','muS','m','l','I','kR','F0','th0','v0','w0'};
for k = 1:numel(baseKeys)
    key = baseKeys{k};
    if isfield(cfg, key) && ~isempty(cfg.(key)) && isnumeric(cfg.(key))
        cb.(key) = cfg.(key);
    end
end
if strcmp(target, 'theta_f2') && isfield(cb, 'muS')
    cb = rmfield(cb, 'muS');       % theta_f2.m 不接受 muS
end
if isfield(cfg,'outRoot') && ~isempty(cfg.outRoot)
    cb.outRoot = cfg.outRoot;
end
args = [args, {'config', cb}];

% (2) 用户本次显式输入 (只有非空的才算输入)
sp = specAll();
for k = 1:numel(sp)
    s = sp(k);
    if ~any(strcmp(s.targets, target)), continue; end
    if ~isfield(inp, s.key), continue; end
    v = inp.(s.key);
    if strcmp(s.kind, 'flag')
        on = ~isempty(v) && ((islogical(v) && v) || (isnumeric(v) && v ~= 0));
        if on, args = [args, {s.key, true}]; end %#ok<AGROW>
    else
        if isnumeric(v) && ~isempty(v) && isscalar(v) && isfinite(v)
            args = [args, {s.key, double(v)}]; %#ok<AGROW>
        end
    end
end

% (3) 输出文件夹特别命名: 填了才传 'outdir'; 留空则完全交给默认命名规则
od = '';
if isfield(inp, 'outDirName') && ischar(inp.outDirName)
    nm = strtrim(inp.outDirName);
    if ~isempty(nm)
        root = '';
        if isfield(cfg,'outRoot'), root = cfg.outRoot; end
        if isempty(root), root = guiRoot(); end
        od = fullfile(root, nm);
        args = [args, {'outdir', od}];
    end
end

% (4) 状态栏摘要
ex = {};
for k = 2:2:numel(args)
    key = args{k-1}; val = args{k};
    if strcmp(key, 'config'), continue; end
    if islogical(val), vs = 'true';
    elseif ischar(val),  vs = val;
    else,                vs = sprintf('%.6g', val); end
    ex{end+1} = [key '=' vs]; %#ok<AGROW>
end
if isempty(ex), desc = '(无显式输入)'; else, desc = strjoin(ex, ', '); end
if isempty(od), odTxt = '按默认规则命名'; else, odTxt = od; end
r = struct('args', {args}, ...
           'summary', sprintf('目标=%s | 显式输入: %s | 输出: %s', target, desc, odTxt), ...
           'outdir', od);
end

% ============================================================ 一致性自检
function r = checkSync()
f = fullfile(guiRoot(), 'theta_sweep.m');
r = struct('ok',false, 'missing',{{}}, 'extra',{{}}, ...
           'numkeys_missing',{{}}, 'message','');
if exist(f, 'file') ~= 2
    r.message = ['未找到 ' f];
    return;
end
txt = fileread(f);
tok = regexp(txt, 'addParameter\s*\(\s*ip\s*,\s*''([A-Za-z][A-Za-z0-9_]*)''', 'tokens');
mn = {};
for k = 1:numel(tok), mn{end+1} = tok{k}{1}; end %#ok<AGROW>
mn = setdiff(mn, {'config','outdir'});   % GUI 专用通道, 不是普通输入项
sp = specAll();
gn = {};
for k = 1:numel(sp), gn{end+1} = sp(k).key; end %#ok<AGROW>
r.missing = setdiff(mn, gn);   % 绘图函数新增了参数, 但参数表未收录
r.extra   = setdiff(gn, mn);   % 参数表里有, 但绘图函数已移除
% 配置页可编辑的数值字段也要与参数表同步 (omega2 是便利入口, 无默认值)
nk = cfgNumKeys();
gnum = {};
for k = 1:numel(sp)
    if strcmp(sp(k).kind, 'num')
        gnum{end+1} = sp(k).key; %#ok<AGROW>
    end
end
gnum = setdiff(gnum, {'omega2'});
r.numkeys_missing = [setdiff(nk, gnum), setdiff(gnum, nk)];
r.ok = isempty(r.missing) && isempty(r.extra) && isempty(r.numkeys_missing);
if r.ok
    r.message = sprintf('参数表与 theta_sweep.m 一致 (%d 项), 配置字段一致', numel(mn));
else
    r.message = ['参数表需同步: 绘图函数新增={' strjoin(r.missing,',') ...
                 '} ; 参数表多余={' strjoin(r.extra,',') ...
                 '} ; 配置字段={' strjoin(r.numkeys_missing,',') '}'];
end
end
