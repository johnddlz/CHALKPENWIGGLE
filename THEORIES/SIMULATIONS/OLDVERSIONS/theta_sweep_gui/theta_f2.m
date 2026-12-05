function theta_f2(varargin)
% THETA_F2  绘制 f_2(theta) = 2*k_R/K(theta) 关于 theta 的变化曲线
%
% 用法 (全部为名称-值对, 任意顺序; 未给出的量用默认值):
%   theta_f2                                    % 全部默认 -> f2_default/
%   theta_f2('mu',0.55)                        % -> f2_mu_0.55/
%   theta_f2('mu',0.55,'I',1e-5,'omega2',5500) % -> f2_mu_0.55_I_1e-05_omega2_5500/
%   theta_f2('th0',1.40,'outdir','mydir')       % 显式指定输出目录 (优先)
%   theta_f2('th0',2.20)                       % th0>pi/2 -> 视窗 [theta0, pi]
%   theta_f2('atPi2',true)                     % theta0 精确 = pi/2 -> 中心视窗
%   theta_f2('atPi2',true,'mu',0.55)           % 半径随 mu_m 变 (R = arctan(mu_m))
%
% 兼容 theta_sweep.m 的全部参数名: mu, m, l, I, kR, omega2, F0, th0, v0, w0, showNeg
%   其中 F0, w0, v0 (以及 showNeg) 不进入 K, 因而不改变 f_2; 程序会打印提示,
%   并由 09_f2_invariant.png 单独验证这些曲线与基线完全重合.
%   omega2 = kR/I: 给出时令 kR = omega2*I (显式 kR 优先).
%
% 默认参数 (与 theta_sweep.m 完全同一组, 改 defaultParams 顶部即可):
%   m=0.01 kg, l=0.05 m, I=m*l^2/3=8.3333e-6 kg*m^2,
%   kR=5500*I=0.045833 N*m, F0=0.25 N, w0=20 rad/s, v0=0.95 m/s, mu_m=0.4
%
% 定义 (K 取积分因子, K(theta0)=1):
%   K(theta)   = exp( Int_{theta0}^{theta} 2*I2/I1 d gamma )
%   I1         = I - r_mu*m*l^2*cos(theta),  I2 = r_mu*m*l^2*sin(theta)
%   r_mu       = mu_m*sin(theta) - cos(theta)
%   theta_stop = pi/2 - atan(mu_m)                <- 自锁角
%   f_2(theta) = 2*k_R/K(theta)
%
% 实际求解的等价一阶 ODE (避免双重积分):
%   q' =  2*I2/I1,       q(theta0) = 0     -> K = exp(q)
%   g' = -(2*I2/I1)*g,   g(theta0) = 1     -> g = 1/K
%   f_2 = 2*k_R*g = 2*k_R*exp(-q)
%   于是 f_2(theta0) = 2*k_R (与其余参数无关),
%        d(ln f_2)/d(theta) = -2*I2/I1 < 0  (视窗内 I1>0, I2>0, 故 f_2 单调减)
%   k_R 只是整体乘数: f_2/(2*k_R) = 1/K 与 k_R 无关.
%
% 视窗 [theta0, pi/2] 左右各留 0.05 rad, 横纵轴都只按该段定标;
% 显式输入 th0 > pi/2 时自动切换为 [theta0, pi], 其余规则与默认值不变.
% 'atPi2',true 时 theta0 精确取 pi/2, 视窗改为以 pi/2 为中心、
% 半径 R = pi/2 - theta_stop 的 [theta_stop, pi - theta_stop]; 此时曲线
% 跨过 theta0 左右两侧都画 (不再只保留 theta >= theta0 的物理段).
% theta0 未给出时取 theta_stop + 0.15*(pi/2 - theta_stop) (与主脚本一致, 保证 2 交点).
% 参数扫描族围绕 "当前有效值" 生成, 与 theta_sweep.m 的 scanVals 完全一致.
% 扫描图规则: 显式输入的物理量不再生成 "随其值变化" 的多曲线图; 未输入的量
%   (w0, F0, v0 本就不进入 K, 但仍可影响目录命名) 一律照常出多曲线扫描图.
%   文件名固定编号, 跳过即缺号; 实际生成的文件以 params.json 的 outputs 为准.
%
% 输出: <outdir>/01_f2_baseline.png ... 09_f2_invariant.png (9 张) + params.json
%       目录按实际输入参数自动命名 f2_<key>_<val>_..., 全默认 f2_default/.
%   'config' (struct, 可选): 与 theta_sweep.m 相同的 GUI 默认基准配置, 覆盖
%   defaultParams 的基准值与默认输出根目录 (字段 outRoot); 不计入显式输入,
%   也不参与 outName 命名. 不传时行为与旧版一致.
% 要求: MATLAB R2016b+ (脚本内局部函数, inputParser 名称-值对).

ip = inputParser;
ip.CaseSensitive = false;
addParameter(ip, 'mu',      []);
addParameter(ip, 'm',       []);
addParameter(ip, 'l',       []);
addParameter(ip, 'I',       []);
addParameter(ip, 'kR',      []);
addParameter(ip, 'omega2',  []);   % 实测 kR/I (s^-2), 令 kR = omega2*I
addParameter(ip, 'F0',      []);
addParameter(ip, 'th0',     []);
addParameter(ip, 'v0',      []);
addParameter(ip, 'w0',      []);
addParameter(ip, 'atPi2',   []);   % true -> theta0 精确 pi/2 + 中心视窗
addParameter(ip, 'showNeg', []);
addParameter(ip, 'outdir',  '');
addParameter(ip, 'config',  []);   % GUI 默认基准 (struct); 不计入显式输入
parse(ip, varargin{:});
o = ip.Results;
if ~isempty(o.showNeg)
    fprintf('提示: showNeg 对 f_2 无意义 (无负支概念), 已忽略\n');
end
if ~isempty(o.F0) || ~isempty(o.w0) || ~isempty(o.v0)
    fprintf('提示: F0 / w0 / v0 不进入 K, 不会改变 f_2 (见 09_f2_invariant.png)\n');
end

p = defaultParams(o, o.config);
here = fileparts(mfilename('fullpath'));
if isempty(here), here = pwd; end
root = here;                       % 'config'.outRoot 可改默认输出根目录
if isstruct(o.config) && isfield(o.config,'outRoot') && ...
        ~isempty(o.config.outRoot)
    root = char(o.config.outRoot);
end
if isempty(o.outdir)
    outdir = fullfile(root, outName(o));
else
    outdir = o.outdir;
end
if ~exist(outdir, 'dir'), mkdir(outdir); end

xl = viewX(p);
[th,q,g,K,f2] = solveF2(p);
s = struct('th',th(:),'q',q(:),'g',g(:),'K',K(:),'f2',f2(:));

fv = clipF2(s.th,s.f2,xl,p.th0,p);
fv = fv(isfinite(fv));
f2lo = min(fv);  f2hi = max(fv);
f2th0 = interp1(s.th,s.f2,p.th0,'linear','extrap');
xe    = viewEnd(p);
f2e   = interp1(s.th,s.f2,xe,'linear','extrap');
Ke    = interp1(s.th,s.K, xe,'linear','extrap');
qe    = interp1(s.th,s.q, xe,'linear','extrap');
err   = max(abs(2*p.kR./s.K - s.f2));

fprintf('kR/I = %.1f s^-2 (kR = %.6g, I = %.6g) ; I/(m*l^2) = %.4f\n', ...
        p.kR/p.I, p.kR, p.I, p.I/(p.m*p.l^2));
fprintf('theta_stop = %.5f rad,  theta0 = %.5f rad,  view = [%.4f, %.4f]\n', ...
        thetaStop(p), p.th0, xl(1), xl(2));
if isCenterView(p)
    fprintf('提示: atPi2 -> theta0 = pi/2, 视窗 [pi/2-R, pi/2+R], R = %.6f rad\n', ...
            viewRadius(p));
end
if extendedView(p)
    fprintf('提示: theta0 > pi/2 -> 视窗切换为 [theta0, pi]\n');
end
if p.th0 >= pi
    fprintf('提示: theta0 >= pi, 区间 [theta0, pi] 已退化; 建议 pi/2 < theta0 < pi\n');
end
if isCenterView(p)
    vRule = 'atPi2 -> view [pi/2-R,pi/2+R], R=pi/2-theta_stop';
else
    vRule = ['theta0>pi/2 -> view [theta0,pi]; ' ...
             'otherwise [theta0,pi/2]'];
end
fprintf('f2(theta0) = 2*kR = %.6f ;  f2(%s) = %.6f ;  view range = [%.6f, %.6f]\n', ...
        2*p.kR, viewEndTxt(p), f2e, f2lo, f2hi);
fprintf('K(%s) = %.6f ,  q(%s) = %.6f ;  max|2kR/K - f2| = %.2e\n', ...
        viewEndTxt(p), Ke, viewEndTxt(p), qe, err);

head = ['$f_2(\theta)=\frac{2k_R}{K(\theta)},\quad ' ...
        'K(\theta)=\exp\left(\int_{\theta_0}^{\theta}' ...
        '\frac{2I_2}{I_1}\mathrm{d}\gamma\right)$' ...
        '   on ' viewLabel(p)];

% inputs = 全部显式输入项 (用于目录命名/记录); givenPhys = 其中的物理量
inputs = {};
order = {'mu','m','l','I','kR','omega2','F0','th0','v0','w0'};
for k = 1:numel(order)
    if isfield(o,order{k}) && ~isempty(o.(order{k}))
        inputs{end+1} = order{k};
    end
end
givenPhys = {};
pn = {'mu','m','l','I','kR','F0','th0','v0','w0'};
for k = 1:numel(pn)
    if isfield(o,pn{k}) && ~isempty(o.(pn{k}))
        givenPhys{end+1} = pn{k};
    end
end
if ~isempty(o.omega2) && ~any(strcmp(givenPhys,'kR'))
    givenPhys{end+1} = 'kR';
end

figBaseline(p, s, xl, head, outdir);
figIntegratingFactor(p, s, xl, head, outdir);

keys   = {'mu','m','l','I','kR','th0'};
symbs  = {'$\mu_m$','$m$','$l$','$I$','$k_R$','$\theta_0$'};
fnames = {'03_f2_mu.png','04_f2_m.png','05_f2_l.png', ...
          '06_f2_I.png','07_f2_kR.png','08_f2_theta0.png'};
allFnames = fnames;
keep = find(~ismember(keys, givenPhys));
keys = keys(keep);  symbs = symbs(keep);  fnames = fnames(keep);
scans  = struct();
for k = 1:numel(keys)
    vals = scanVals(keys{k},p);
    scans.(keys{k}) = vals;
    figScan(keys{k}, symbs{k}, vals, p, s, xl, head, ...
            fullfile(outdir,fnames{k}));
end
dev = figInvariant(p, s, xl, head, outdir);

outputs = [{'01_f2_baseline.png','02_f2_integrating_factor.png'} fnames ...
           {'09_f2_invariant.png'}];
skipped = {};
for k = 1:numel(allFnames)
    if ~any(strcmp(outputs, allFnames{k}))
        skipped{end+1} = allFnames{k};
    end
end

info = struct('inputs', {inputs}, ...
    'given_params', {givenPhys}, ...
    'scan_rule', ['given params -> no varying-value figure; ' ...
                  'all others get multi-curve scans'], ...
    'skipped_scan_figures', {skipped}, ...
    'effective_params', struct('mu',p.mu,'m',p.m,'l',p.l, ...
        'I',p.I,'kR',p.kR,'F0',p.F0,'th0',p.th0, ...
        'w0',p.w0,'v0',p.v0), ...
    'kR_over_I', p.kR/p.I, ...
    'omega2_default', 5500, ...
    'I_over_m_l2', p.I/(p.m*p.l^2), ...
    'theta0_default_rule','theta_stop + 0.15*(pi/2 - theta_stop)', ...
    'f2_definition','2*kR/K(theta), K=exp(int_{theta0}^{theta} 2*I2/I1)', ...
    'f2_ode','q''=2*I2/I1 (q(th0)=0); g''=-(2*I2/I1)*g (g(th0)=1); f2=2*kR*g', ...
    'f2_at_theta0', 2*p.kR, ...
    'f2_at_view_end', f2e, ...
    'f2_range_in_view', [f2lo f2hi], ...
    'K_at_view_end', Ke, ...
    'q_at_view_end', qe, ...
    'max_identity_error', err, ...
    'f2_independent_of', {{'F0','w0','v0'}}, ...
    'f2_max_deviation_invariant', dev, ...
    'theta_stop', thetaStop(p), 'theta0', p.th0, ...
    'at_pi2', logical(isCenterView(p)), ...
    'view_mode', viewModeTxt(p), ...
    'view_window', xl, ...
    'view_end', viewEnd(p), ...
    'view_end_label', viewEndTxt(p), ...
    'view_end_rule', vRule, ...
    'f2_scans', scans, ...
    'f2_figures', {outputs}, ...
    'outputs', {outputs});
fid = fopen(fullfile(outdir,'params.json'), 'w');
fprintf(fid, '%s', jsonencode(info));
fclose(fid);

fprintf('f2 independent of F0/w0/v0 : max deviation = %.2e\n', dev);
fprintf('given -> skipped varying-value figures: %s\n', strjoin(skipped, ', '));
fprintf('%d figures + params.json  ->  %s\n', numel(outputs), outdir);
end

% ============================================================== 目录命名
function nm = outName(o)
% 按实际输入的参数生成输出目录名; 未输入任何物理参数 -> f2_default
% 顺序固定 (与输入顺序无关), 数值用 %.6g. showNeg 不参与命名.
order = {'mu','m','l','I','kR','omega2','F0','th0','v0','w0'};
parts = {};
for k = 1:numel(order)
    key = order{k};
    if isfield(o,key) && ~isempty(o.(key))
        parts{end+1} = [key '_' fmtVal(o.(key))];
    end
end
if isfield(o,'atPi2') && ~isempty(o.atPi2) && o.atPi2
    parts{end+1} = 'pi2';
end
if isempty(parts)
    nm = 'f2_default';
else
    nm = 'f2_';
    for k = 1:numel(parts)
        if k > 1, nm = [nm '_']; end
        nm = [nm parts{k}];
    end
end
end

function s = fmtVal(v)
s = sprintf('%.6g', v);
end

% ================================================================ 参数
function p = defaultParams(o,cfg)
% 与 theta_sweep.m 完全同一组默认值 (想整体换初值只改下面这几行).
%   实测约束 kR/I = 5500 s^-2 ; I 默认取 m*l^2/3, 但仍是独立输入参数.
p.mu = 0.4;  p.m = 0.01;  p.l = 0.05;
p.I = p.m*p.l^2/3;                  % 8.3333e-06 kg*m^2
p.kR = 5500*p.I;                    % 0.0458333 N*m
p.F0 = 0.25;  p.w0 = 20.0;  p.v0 = 0.95;
p.th0 = [];  p.N = 4000;
p.centerView = ~isempty(o.atPi2) && o.atPi2;
% GUI 默认基准: 只改"基准默认值", 不碰显式输入 (用户本次输入仍在下面覆盖).
if isstruct(cfg) && ~isempty(cfg)
    cf = {'mu','m','l','I','kR','F0','v0','w0','th0'};
    for k = 1:numel(cf)
        if isfield(cfg,cf{k}) && ~isempty(cfg.(cf{k}))
            p.(cf{k}) = cfg.(cf{k});
        end
    end
end
f = {'mu','m','l','I','kR','F0','v0','w0','th0'};
for k = 1:numel(f)
    if isfield(o,f{k}) && ~isempty(o.(f{k}))
        p.(f{k}) = o.(f{k});
    end
end
% omega2 = kR/I 便利入口: 给出时令 kR = omega2*I (显式 kR 优先)
if isfield(o,'omega2') && ~isempty(o.omega2) && isempty(o.kR)
    p.kR = o.omega2 * p.I;
end
% 正数保护 (避免 I1 或分母退化)
posKeys = {'mu','m','l','I','kR'};
for k = 1:numel(posKeys)
    if p.(posKeys{k}) <= 0
        fprintf('提示: %s <= 0 已夹到 1e-3\n', posKeys{k});
        p.(posKeys{k}) = 1e-3;
    end
end
if p.centerView
    p.th0 = pi/2;              % 精确 pi/2, 覆盖任何显式输入的 th0
elseif isempty(p.th0)
    ts = thetaStop(p);
    p.th0 = ts + 0.15*(pi/2 - ts);
end
% theta0 必须落在可启动区间 (theta_stop, 视窗右端点).
% 右端点由 th0 自身决定: th0<=pi/2 -> pi/2 ; th0>pi/2 -> pi
% atPi2 时 th0 精确等于 pi/2, 不能夹逼 (否则会变成 pi/2-0.006).
if ~p.centerView
    ts = thetaStop(p);
    xe0 = viewEndOf(p.th0);
    if p.th0 <= ts || p.th0 >= xe0
        p.th0 = min(max(p.th0, ts + 0.012), xe0 - 0.006);
        fprintf('提示: theta0 已夹到 (theta_stop, %.4f): %.6f\n', xe0, p.th0);
    end
end
end

function v = scanVals(key,p)
% 围绕当前有效值的一族扫描值 (与 theta_sweep.m 完全一致)
b = p.(key);
switch key
    case 'mu',  v = b + [-0.12 -0.06 0 0.06 0.12];
    case 'F0',  v = b * [0.50 0.75 1.00 1.25 1.50];
    case 'th0', v = b + [-0.09 -0.045 0 0.045 0.09];
    case 'kR',  v = b * [0.70 0.85 1.00 1.20 1.50];
    case 'I',   v = b * [0.40 0.70 1.00 1.50 2.20];
    case 'v0',  v = b * [0.40 0.60 0.80 1.00 1.30];
    case 'w0',  v = max(b * [0.80 0.90 1.00 1.10 1.20], 0);
    case 'm',   v = b * [0.60 0.80 1.00 1.30 1.70];
    case 'l',   v = b * [0.80 0.90 1.00 1.15 1.30];
    otherwise,  v = b;
end
switch key
    % 下限用相对值: 新尺度下 I~1e-6, 绝对下限 1e-3 会把整族夹成同一个值
    case {'mu','m','l','I','kR','v0'}, v = max(v, max(1e-12, 1e-6*b));
    case 'F0', v = max(v, 0);
    case 'th0'
        ts = thetaStop(p);
        v = min(max(v, ts+0.012), viewEnd(p)-0.006);
end
end

function s = scanLabel(key,v)
switch key
    case 'mu',  s = sprintf('$\\mu_m=%.3f$',v);
    case 'm',   s = sprintf('$m=%.3f$',v);
    case 'l',   s = sprintf('$l=%.3f$',v);
    case 'I',   s = sprintf('$I=%.3f$',v);
    case 'kR',  s = sprintf('$k_R=%.3f$',v);
    otherwise,  s = sprintf('$\\theta_0=%.3f$',v);
end
end

% ======================================================== 方程 / 求解
function c = thetaStop(p)
c = pi/2 - atan(p.mu);
end

function r = rmu(t,p)
r = p.mu*sin(t) - cos(t);
end

function v = I1f(t,p)
v = p.I - rmu(t,p).*(p.m*p.l^2).*cos(t);
end

function v = I2f(t,p)
v = rmu(t,p).*(p.m*p.l^2).*sin(t);
end

function dy = rhsF2(t,y,p)
% y(1)=q=ln K, y(2)=g=1/K=f2/(2*kR); 两条分量互为倒数关系, 可互相校验
a = 2*I2f(t,p)./I1f(t,p);
dy = [ a; -a*y(2) ];
end

function [th,q,g,K,f2] = solveF2(p)
% 从 theta0 向左右各扫一次再拼接; 中心视窗左端是 theta_stop (< pi/2),
% 必须把积分下限放到视窗左端, 否则左侧半段无数据.
b = viewEnd(p) + 0.05;
if isCenterView(p)
    xv = viewX(p);
    a = xv(1) - 0.05;
else
    a = p.th0 - 0.05;
end
N = p.N;
tR = linspace(p.th0, b, N);
tL = linspace(p.th0, a, N);
opts = odeset('RelTol',1e-10,'AbsTol',1e-12);
[~,yR] = ode45(@(t,y) rhsF2(t,y,p), tR, [0;1], opts);
[~,yL] = ode45(@(t,y) rhsF2(t,y,p), tL, [0;1], opts);
th = [transpose(tL(end:-1:2)); tR(:)];
q  = [yL(end:-1:2,1); yR(:,1)];
g  = [yL(end:-1:2,2); yR(:,2)];
K  = exp(q);
f2 = 2*p.kR*g;
end

function tf = extendedView(p)
% 是否启用 [theta0, pi] 扩展视窗
tf = p.th0 > pi/2;
end

function tf = isCenterView(p)
% 是否启用以 pi/2 为中心的中心视窗 (atPi2=true)
tf = isfield(p,'centerView') && p.centerView;
end

function R = viewRadius(p)
% 中心视窗半径 R = pi/2 - theta_stop = arctan(mu_m)
R = pi/2 - thetaStop(p);
end

function xe = viewEndOf(th0)
% 由 th0 直接决定右端点 (供 defaultParams 在 p 尚未成形时调用)
if th0 > pi/2, xe = pi; else, xe = pi/2; end
end

function xe = viewEnd(p)
if isCenterView(p)
    xe = pi - thetaStop(p);
else
    xe = viewEndOf(p.th0);
end
end

function s = viewEndLbl(p)
% 右端点的 LaTeX 符号 (不含 $)
if isCenterView(p)
    s = '\pi-\theta_{\mathrm{stop}}';
elseif extendedView(p)
    s = '\pi';
else
    s = '\pi/2';
end
end

function s = viewEndTxt(p)
% 供 params.json / fprintf 使用的纯文本端点名
if isCenterView(p)
    s = 'pi-theta_stop';
elseif extendedView(p)
    s = 'pi';
else
    s = 'pi/2';
end
end

function s = viewModeTxt(p)
if isCenterView(p), s = 'center_pi2';
elseif extendedView(p), s = 'extended';
else, s = 'default'; end
end

function s = viewLabel(p)
% 视窗区间的 LaTeX 片段 (含 $), 供标题使用
if isCenterView(p)
    s = '$[\theta_{\mathrm{stop}},\,\pi-\theta_{\mathrm{stop}}]$';
else
    s = ['$[\theta_0,' viewEndLbl(p) ']$'];
end
end

function xl = viewX(p)
if isCenterView(p)
    c = pi/2;  R = viewRadius(p);
    xlo = c - R;  xhi = c + R;
    if xhi - xlo < 0.16
        d = (0.16 - (xhi - xlo))/2;
        xlo = xlo - d;  xhi = xhi + d;
    end
    xl = [xlo xhi];  return;
end
xhi = viewEnd(p) + 0.05;
xlo = p.th0 - 0.05;
if xhi - xlo < 0.16, xlo = xhi - 0.16; end
xl = [xlo xhi];
end

function out = clipView(th,arr,xl,pad)
if nargin < 4, pad = 0.02; end
m = (th >= xl(1)-pad) & (th <= xl(2)+pad);
out = arr;  out(~m) = NaN;
end

function out = clipF2(th,arr,xl,th0,p)
%CLIPF2  裁到视窗; 默认只保留 theta >= th0 的物理段 (曲线从初始角起画).
%   中心视窗 (atPi2) 下 theta0=pi/2 位于视窗正中, 左右两半都要画.
out = clipView(th,arr,xl,0);
if ~(nargin >= 5 && isCenterView(p))
    out(th < th0) = NaN;
end
end

% ================================================================ 绘图辅助
function c = palette()
c = [0.12 0.37 0.82; 0.84 0.33 0.10; 0.16 0.62 0.36; ...
     0.55 0.31 0.78; 0.76 0.18 0.18; 0.04 0.55 0.55];
end

function deco(ax,ylab)
set(ax,'Layer','top');
xlabel(ax,'$\theta$  (rad)','Interpreter','latex');
ylabel(ax,ylab,'Interpreter','latex');
set(ax,'FontSize',9);
end

function marks(ax,p)
% 只画落在视窗内的竖线; 标签水平、靠上, 避免压住曲线
yl = get(ax,'YLim');  xl = get(ax,'XLim');
ts = thetaStop(p);
dy = yl(2) - yl(1);
if ts >= xl(1) && ts <= xl(2)
    plotSafe(ax,[ts ts],yl,'--','Color',[.45 .45 .45], ...
             'HandleVisibility','off');
    text(ax,ts+0.006,yl(2)-0.20*dy,'$\theta_{\mathrm{stop}}$', ...
         'Interpreter','latex','FontSize',9,'HorizontalAlignment','left', ...
         'Color',[.35 .35 .35],'BackgroundColor','w');
end
plotSafe(ax,[p.th0 p.th0],yl,'k--','HandleVisibility','off');
text(ax,p.th0+0.006,yl(2)-0.07*dy,'$\theta_0$','Interpreter','latex', ...
     'FontSize',9,'HorizontalAlignment','left','BackgroundColor','w');
xe = viewEnd(p);
if xe >= xl(1) && xe <= xl(2)
    plotSafe(ax,[xe xe],yl,':','Color',[.45 .45 .45], ...
             'HandleVisibility','off');
    % 扩展视窗下 th0 与右端点较近, 标签下移避免与 theta_0 标签重叠
    if extendedView(p) || isCenterView(p), yf = 0.22; else, yf = 0.07; end
    text(ax,xe+0.006,yl(2)-yf*dy,['$' viewEndLbl(p) '$'], ...
         'Interpreter','latex', ...
         'FontSize',9,'HorizontalAlignment','left','Color',[.35 .35 .35], ...
         'BackgroundColor','w');
end
end

function yl = ylimF2(vals)
% 按一组曲线定纵轴 (紧凑定标, 上方多留空间给图例); 不强制从 0 起
v = [];
for k = 1:numel(vals)
    x = vals{k};  x = x(isfinite(x));  v = [v; x(:)];
end
if isempty(v), yl = [0 1]; return; end
lo = min(v);  hi = max(v);
if ~(hi > lo), hi = lo + 1; end
d = hi - lo;
yl = [lo - 0.10*d, hi + 0.20*d];
end

function ttl(str)
annotation('textbox',[0.010 0.936 0.980 0.058],'String',str, ...
           'EdgeColor','none','HorizontalAlignment','center', ...
           'VerticalAlignment','middle','Interpreter','latex','FontSize',11.5);
end

function lowerAxes(fig, topFrac)
%LOWERAXES  Push every axes' top edge below topFrac (avoid title overlap)
axs = findobj(fig,'Type','axes');
for k = 1:numel(axs)
    ax = axs(k);
    pos = get(ax,'Position');
    top = pos(2) + pos(4);
    if top > topFrac
        pos(4) = max(0.10, pos(4) - (top - topFrac));
        set(ax,'Position',pos);
    end
end
end

function plotSafe(ax,x,y,varargin)
%PLOTSAFE  Only create a line object when at least two finite vertices exist
x = x(:);  y = y(:);
if isempty(x) || isempty(y), return; end
if numel(x) == 1 && numel(y) == 1
    x = [x; x];  y = [y; y];
end
if numel(x) ~= numel(y), return; end
ok = isfinite(x) & isfinite(y);
if sum(ok) < 2, return; end
plot(ax,x,y,varargin{:});
end

function savepng(fig, filename)
try
    print(fig,'-dpng','-r150','-opengl',filename);
catch
    try
        print(fig,'-dpng','-r150','-painters',filename);
    catch ME
        warning('theta_f2:print','PNG export failed: %s', ME.message);
        rethrow(ME);
    end
end
end

% ======================================================= 图 1  基线
function figBaseline(p, s, xl, head, outdir)
C = palette();
f0 = clipF2(s.th,s.f2,xl,p.th0,p);
fig = figure('Color','w','Position',[80 40 900 620]);
a = axes('Parent',fig);  hold(a,'on');  grid(a,'on');
set(a,'XLim',xl,'YLim',ylimF2({f0}));
plotSafe(a,xl,[2*p.kR 2*p.kR],'k--','LineWidth',1.4, ...
     'DisplayName',sprintf('$f_2(\\theta_0)=2k_R=%.3f$',2*p.kR));
plotSafe(a,s.th,f0,'Color',C(1,:),'LineWidth',2.8, ...
     'DisplayName','$f_2(\theta)=2k_R/K(\theta)$');
xe = viewEnd(p);
fpi = interp1(s.th,s.f2,xe,'linear','extrap');
plotSafe(a,xe,fpi,'o','MarkerFaceColor','w','MarkerEdgeColor',C(2,:), ...
     'MarkerSize',8,'LineWidth',1.8,'HandleVisibility','off');
yl = get(a,'YLim');  dy = yl(2)-yl(1);
text(a,xe-0.008,yl(1)+0.06*dy, ...
     sprintf('$f_2(%s)=%.4f$',viewEndLbl(p),fpi), ...
     'Interpreter','latex','FontSize',9,'HorizontalAlignment','right', ...
     'VerticalAlignment','bottom','BackgroundColor','w');
marks(a,p);
deco(a,'$f_2(\theta)$');
if isCenterView(p)
    tbase = 'baseline: $f_2(\pi/2)=2k_R$, decreasing across the center';
else
    tbase = 'baseline: monotone decreasing from $2k_R$';
end
title(a,tbase,'Interpreter','latex');
h = legend(a,'Location','best','FontSize',9);
set(h,'Interpreter','latex');
lowerAxes(fig,0.845);
ttl([head '  |  baseline']);
savepng(fig, fullfile(outdir,'01_f2_baseline.png'));
close(fig);
end

% =========================================== 图 2  积分因子 K 与 ln K
function figIntegratingFactor(p, s, xl, head, outdir)
C = palette();
Kv = clipF2(s.th,s.K,xl,p.th0,p);
qv = clipF2(s.th,s.q,xl,p.th0,p);
rf = clipF2(s.th,2*p.kR./s.f2,xl,p.th0,p);
fig = figure('Color','w','Position',[80 40 900 680]);

a1 = axes('Parent',fig,'Position',[0.10 0.55 0.86 0.29]);
hold(a1,'on');  grid(a1,'on');
set(a1,'XLim',xl);
plotSafe(a1,s.th,Kv,'Color',C(1,:),'LineWidth',2.6, ...
     'DisplayName','$K(\theta)=e^{q(\theta)}$');
plotSafe(a1,s.th,rf,'--','Color',C(2,:),'LineWidth',2.0, ...
     'DisplayName','$2k_R/f_2(\theta)$ (identity check)');
marks(a1,p);
deco(a1,'$K(\theta)$');
title(a1,'integrating factor: $K(\theta_0)=1$, $f_2=2k_R/K$', ...
      'Interpreter','latex');
h1 = legend(a1,'Location','best','FontSize',8.8);
set(h1,'Interpreter','latex');

a2 = axes('Parent',fig,'Position',[0.10 0.11 0.86 0.29]);
hold(a2,'on');  grid(a2,'on');
set(a2,'XLim',xl);
plotSafe(a2,xl,[0 0],'k:','LineWidth',1.0,'HandleVisibility','off');
plotSafe(a2,s.th,qv,'Color',C(3,:),'LineWidth',2.6, ...
     'DisplayName','$q(\theta)=\ln K(\theta)$');
xe = viewEnd(p);
qpi = interp1(s.th,s.q,xe,'linear','extrap');
yl2 = get(a2,'YLim');  dy2 = yl2(2)-yl2(1);
text(a2,xe-0.008,qpi-0.10*dy2, ...
     sprintf('$q(%s)=%.4f$',viewEndLbl(p),qpi), ...
     'Interpreter','latex','FontSize',9,'HorizontalAlignment','right', ...
     'VerticalAlignment','top','BackgroundColor','w');
marks(a2,p);
deco(a2,'$q(\theta)=\ln K(\theta)$');
title(a2,'$q''=2I_2/I_1>0$ on view $\Rightarrow$ $f_2$ decreases', ...
      'Interpreter','latex');
h2 = legend(a2,'Location','best','FontSize',8.8);
set(h2,'Interpreter','latex');

lowerAxes(fig,0.845);
ttl([head '  |  integrating factor $K$ and $q=\ln K$']);
savepng(fig, fullfile(outdir,'02_f2_integrating_factor.png'));
close(fig);
end

% =========================================== 图 3-8  单参数扫描分图
function figScan(key, symb, vals, p, s, xl, head, filename)
C = palette();
f0 = clipF2(s.th,s.f2,xl,p.th0,p);
ct = cell(1,numel(vals));  cf = ct;
for j = 1:numel(vals)
    q = p;  q.(key) = vals(j);
    [t2,~,~,~,fj] = solveF2(q);
    ct{j} = t2(:);
    cf{j} = clipF2(t2(:),fj(:),xl,q.th0,q);
end
arrs = cell(1,numel(vals)+1);  arrs{1} = f0;
for j = 1:numel(vals), arrs{j+1} = cf{j}; end

fig = figure('Color','w','Position',[80 40 900 620]);
b = axes('Parent',fig);  hold(b,'on');  grid(b,'on');
set(b,'XLim',xl,'YLim',ylimF2(arrs));
plotSafe(b,s.th,f0,'Color',[.68 .68 .68],'LineWidth',1.5, ...
     'DisplayName','baseline (current params)');
for j = 1:numel(vals)
    cj = C(mod(j-1,size(C,1))+1,:);
    plotSafe(b,ct{j},cf{j},'Color',cj,'LineWidth',2.1, ...
         'DisplayName',scanLabel(key,vals(j)));
end
marks(b,p);
deco(b,'$f_2(\theta)$');
title(b,['$f_2(\theta)$ for five values of ' symb ...
         '  (thin grey = baseline)'],'Interpreter','latex');
h = legend(b,'Location','best','FontSize',8.8);
set(h,'Interpreter','latex');
lowerAxes(fig,0.845);
ttl([head '  |  varying ' symb]);
savepng(fig, filename);
close(fig);
end

% =================================== 图 9  与 F0 / w0 / v0 无关的验证
function dev = figInvariant(p, s, xl, head, outdir)
C = palette();
f0 = clipF2(s.th,s.f2,xl,p.th0,p);
cases = {'F0', p.F0 * 3.0; 'w0', p.w0 * 1.5; 'v0', p.v0 * 3.0};
dev = 0;
fig = figure('Color','w','Position',[80 40 900 620]);
b = axes('Parent',fig);  hold(b,'on');  grid(b,'on');
set(b,'XLim',xl,'YLim',ylimF2({f0}));
plotSafe(b,s.th,f0,'Color',[.68 .68 .68],'LineWidth',2.0, ...
     'DisplayName','baseline (current params)');
for j = 1:size(cases,1)
    key = cases{j,1};  val = cases{j,2};
    q = p;  q.(key) = val;
    [t2,~,~,~,fj] = solveF2(q);
    fj = fj(:);
    dev = max(dev, max(abs(fj - s.f2)));
    switch key
        case 'F0', lab = sprintf('$F_0=%.2f$',val);
        case 'w0', lab = sprintf('$w_0=%.2f$',val);
        otherwise, lab = sprintf('$v_0=%.2f$',val);
    end
    plotSafe(b,t2,clipF2(t2,fj,xl,q.th0,q),'--','Color',C(j+1,:), ...
         'LineWidth',2.2,'DisplayName',[lab ' (coincident)']);
end
yl = get(b,'YLim');  dy = yl(2)-yl(1);
text(b,xl(1)+0.012,yl(1)+0.83*dy, ...
     sprintf('$\\max|\\Delta f_2|=%.2e$',dev), ...
     'Interpreter','latex','FontSize',9.5,'HorizontalAlignment','left', ...
     'BackgroundColor','w');
marks(b,p);
deco(b,'$f_2(\theta)$');
title(b,'$f_2$ is independent of $F_0$, $w_0$, $v_0$ (all curves coincide)', ...
      'Interpreter','latex');
h = legend(b,'Location','best','FontSize',8.8);
set(h,'Interpreter','latex');
lowerAxes(fig,0.845);
ttl([head '  |  invariance check: $F_0,w_0,v_0$']);
savepng(fig, fullfile(outdir,'09_f2_invariant.png'));
close(fig);
end
