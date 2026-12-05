function theta_sweep(w0, varargin)
% THETA_SWEEP  运行时输入任意参数, 生成聚焦 [theta0, pi/2] 的扫描图集
%   显式输入 th0 > pi/2 时, 自动改为聚焦 [theta0, pi] (其余规则与默认值不变)
%   'atPi2',true 时 theta0 精确取 pi/2, 视窗改为以 pi/2 为中心、
%   半径 R = pi/2 - theta_stop 的 [theta_stop, pi - theta_stop]
%
% 运动曲线与斜率场 (baseline 与 scan 图统一采用):
%   Phi1    : 以 mu_m (动摩擦 = 输入 mu) 直接解出的 u=dot(theta)^2(theta)
%   Phi2    : u_ref = (v0/l)^2*csc(theta)^2
%   theta_c : Phi1 与 Phi2 在 theta0 右侧的第一个交点
%   斜率场  : du/dtheta = -(2*I2/I1*u + 2*kR*(theta-theta_alpha)/I1),
%            绘制时 mu 取 [-mu_s,mu_s] (以 0 为中心对称); mu_s 静摩擦系数
%            (默认 0.6, 可 'muS' 输入); theta_f 仍由 mu=+mu_s 支相切条件定义
%   theta_f : mu_s 支斜率场与 Phi2 相切处 (F=Phi2'), 在 theta_c 右侧第一个根;
%            dot(theta)|_{t_f} = sqrt(Phi2(theta_f))
%   Phi1'   : 以 (theta_f, Phi2(theta_f)) 为初值、仍用 mu_m 积分同一 ODE
%   theta_+': Phi1' 在 theta_f 右侧第一个零点
%   实线/虚线: Phi1 在 [theta0,theta_c] 实线, Phi2 在 [theta_c,theta_f] 实线,
%             Phi1' 在 [theta_f,theta_+'] 实线, 其余部分一律虚线.
%   baseline 图叠加斜率场: theta0 右侧整个 (theta,u) 平面按等距网格铺满
%   "对称双圆扇形"(蝴蝶结): 以该点为圆心、固定半径, mu in [-mu_s,mu_s] 连续
%   扫出的方向角区间构成两个对顶圆扇形瓣, 沿角度按 mu (斜率) 连续渐变着色.
%   只有 Phi2 实线段 [theta_c,theta_f] 彩色 (全程饱和 蓝->紫->红, 中段在白底
%   上仍清晰), 其余灰色明度渐变; 高亮段扇形的直径/间距按该段屏幕像素长度
%   自适应, 相邻恰好可分辨、互不重叠; 每点铺深色整体扇形填住细分楔形间的
%   缝, 各扇形下垫一小段白底并在扇形间保留 Phi2 品红实线作分隔; 仅在
%   theta_f 画一条相切短线 (加粗 + 白描边 + 最上层, 长度为扇形半径的一半).
%   另出 19_slope_field.png 专门说明; scan 各参数变化图不画斜率场.
%   右边界 = max(viewEnd, theta_+') + 余量, 不刚好截断, 纵轴不因 csc^2 放缩.
%
% 用法 (首参数是 w0; 若首参数直接就是参数名, 则 w0 取默认值, 可整个省略):
%   theta_sweep                              % 全部用默认值 -> sweep_default/
%   theta_sweep(20)                          % 只给 w0 -> sweep_w0_20/
%   theta_sweep('th0',1.4757)               % 省略 w0, 直接从名称-值对开始
%   theta_sweep('mu',0.55,'v0',0.9)         % 省略 w0, 多个名称-值对
%   theta_sweep('w0',15,'th0',1.40)         % w0 也可用名称-值对给出
%   theta_sweep('atPi2',true)               % theta0 精确 = pi/2 -> 中心视窗
%   theta_sweep('atPi2',true,'mu',0.55)     % 半径随 mu_m 变 (R = arctan(mu_m))
%   theta_sweep(20, 1.2)                    % 第二个位置数值 = v0 (兼容旧接口)
%   theta_sweep(20, 'mu',0.5,'omega2',6000) % 名称-值对覆盖任意参数
%   theta_sweep(20, 'th0',1.40, 'v0',0.9)
%   theta_sweep(20, 'I',1e-5,'omega2',5500) % 改 I 但保持实测刚度比
%   theta_sweep(20, 'showNeg',true)         % 额外出 09_negative.png
%   theta_sweep(20, 'th0',2.2)              % th0>pi/2 -> 视窗 [theta0, pi]
%   theta_sweep(20, 'muS',0.75)             % 静摩擦系数 (影响斜率场/theta_f)
%   theta_sweep(20, 'outdir','mydir')       % 显式指定输出目录
%
% 输出目录: 按实际输入的参数自动命名 sweep_<key>_<val>_..., 无输入为 sweep_default/;
%   'outdir' 显式指定时优先. 目录位于脚本所在目录.
%
% 默认参数 (一组自洽的粉笔尺度; 想整体换初值只改 defaultParams 顶部那几行):
%   m=0.01 kg, l=0.05 m, I=m*l^2/3=8.3333e-6 kg*m^2,
%   kR=5500*I=0.045833 N*m, F0=0.25 N, w0=20 rad/s, v0=0.95 m/s,
%   mu_m=0.4 (动摩擦), mu_s=0.6 (静摩擦)
%   th0 = theta_stop + 0.15*(pi/2-theta_stop): 与 F0/v0 配套, 使默认下
%   Phi1 与 Phi2 在视窗内有 2 个交点 (theta_c > theta0).
%
% 可输入参数: w0, mu, muS, m, l, I, kR, omega2, F0, th0, v0, atPi2, showNeg, outdir, config
%   'config' (struct, 可选): 图形界面传入的默认基准配置. 它覆盖 defaultParams 的
%   基准值、默认 w0 与默认输出根目录 (字段 outRoot), 但**不计入 given/numGiven**,
%   也不参与 outName 命名, 所以扫描图过滤与 w0 智能选择规则完全不变.
%   命令行不传 'config' 时, 本函数行为与旧版一致 (向下兼容).
%   atPi2=true: theta0 精确取 pi/2 (十进制无法精确输入), 视窗以 pi/2 为中心、
%   半径 pi/2-theta_stop; 该初始角算作 "显式输入", 不出 theta0 变化图.
%   未给出的量用默认值. w0 既可作首个位置参数, 也可用 'w0' 名称-值对给出;
%   首参数若为参数名 (char/string), 则 w0 取默认值且不算 "显式输入"
%   (于是仍会照常生成 09_w0.png 与 20_crossings_w0.png).
% 扫描图规则: 本次显式输入的物理量不再生成 "随其值变化" 的多曲线图;
%   所有未输入的量 (包括 w0) 一律照常出多曲线扫描图 (横轴仍为 theta, 不是参数值).
%   未输入 w0 -> 出 09_w0.png 与 20_crossings_w0.png; 输入 w0 -> 两张都跳过.
%   默认 w0 智能选择: 显式输入 w0 用输入值; 全默认 (或只给开关) 用 20;
%   输入其它数值参数却未输入 w0 时, 先按当前 v0/l 扫描使 Phi1 与 Phi2
%   有 2 个交点的 w0 区间 (无则取 1 交点区间, 连 1 交点都没有才回退 20),
%   取该区间中点作为有效 w0 带入 baseline 及后续全部图像的计算与绘制.
%   复合图 (05/06/07) 只保留未输入参数对应的子面板; 文件名固定编号, 跳过即缺号.
%   omega2 = kR/I (实测约 5500 s^-2): 给出时令 kR = omega2*I, 显式 kR 优先.
%   th0 未给出时取 theta_stop + 0.15*(pi/2 - theta_stop) (保证默认 2 交点).
%
% 方程 (K 取积分因子, C 由 w0 决定):
%   dot(theta)^2 = 2*kR/K * ( C - Int_{theta0}^{theta} K/I1 (beta-theta_alpha) d beta )
%   K(theta)     = exp( Int_{theta0}^{theta} 2 I2/I1 d gamma )
%   I1 = I - r_mu*m*l^2*cos(theta),  I2 = r_mu*m*l^2*sin(theta)
%   theta_alpha  = r_mu*F0*l/kR + theta0,  r_mu = mu*sin(theta) - cos(theta)
%   theta_stop   = pi/2 - atan(mu)      <- 自锁角 (r_mu(theta_stop)=0)
%   C            = w0^2/(2*kR)          <- 保证 dot(theta)^2(theta0) = w0^2
%
% 参考解: dot(theta)^2_ref = (v0/l)^2*csc(theta)^2   (v0: 粉笔/黑板相对速度 m/s)
%   叠加时保持原图横纵轴上下限不变, 只画落在框内的那段; 整条在框外时图例标 ↑
%
% 主要展示区间: [theta0, pi/2] 左右各留 0.05 rad; 显式输入 th0 > pi/2 时
%   自动切换为 [theta0, pi], 其余规则与全部默认值不变. 默认段内 csc^2 无极点;
%   扩展段内 csc^2 在 theta=pi 发散, 参考曲线与差值曲线都按"不拉伸坐标轴"
%   原则只画落在框内的段. 横纵轴都只按这一段定标. dot(theta) 只画正支;
%   showNeg=true 时另出专用图.
%
% 本版取消 f1 诊断图: 原 10_f1_baseline.png 与 11..18 共 9 张 f1 分图不再
% 生成, 也不再输出任何 f1 元数据. (独立脚本 theta_f2.m 画 f2=2kR/K, 无关.)
%
% 输出: <outdir>/01_baseline.png ... 08_v0.png, 09_w0.png,
%       19_slope_field.png, 20_crossings_w0.png (+ 09_negative.png), params.json;
%       实际生成的文件以 params.json 的 outputs 为准.
%   19_slope_field.png 是斜率场专用说明图 (扇形 + 相切条件诊断), 不属于 scan 图.
%   20_crossings_w0.png 为交点 theta_x 随 w0 变化的轨迹图, 只在未输入 w0 时生成.
%   09_w0.png 为 dot(theta)^2 / dot(theta) 随 w0 变化的 5 条曲线图, 只在未输入 w0 时生成;
%   09_negative.png 是 showNeg=true 时的可选负支专用图 (两者可并存).
%   f1 的 10..18 号图已取消, 编号缺号不重排.
% 要求: MATLAB R2016b+ (脚本内局部函数, inputParser 名称-值对).

% 允许省略 w0, 直接从名称-值对开始 (例如 theta_sweep('th0',1.4757)).
% 若第一个位置参数是参数名 (char/string), 把它并回 varargin, w0 取默认值.
% 否则 MATLAB 会把 'th0' 当成 w0: double('th0') 变成 1x3 向量, 随后的
% p.w0^2 就会报 "用于对矩阵求幂的维度不正确", 且该参数名本身也不生效.
if nargin >= 1 && ~isempty(w0) && (ischar(w0) || isa(w0,'string'))
    varargin = [{char(w0)}, varargin];
    w0 = [];
end

w0Given = (nargin >= 1) && ~isempty(w0);
if nargin < 1 || isempty(w0), w0 = 20.0; end
w0 = double(w0);

% 兼容旧接口 theta_sweep(w0, v0): 第二个位置参数为数值时视作 v0
v0pos = [];
if ~isempty(varargin) && isnumeric(varargin{1}) && isscalar(varargin{1})
    v0pos = double(varargin{1});
    varargin(1) = [];
end

ip = inputParser;
ip.CaseSensitive = false;
addParameter(ip, 'mu',      []);
addParameter(ip, 'muS',     []);   % 静摩擦系数 mu_s (默认 0.6)
addParameter(ip, 'm',       []);
addParameter(ip, 'l',       []);
addParameter(ip, 'I',       []);
addParameter(ip, 'kR',      []);
addParameter(ip, 'omega2',  []);   % 实测 kR/I (s^-2), 令 kR = omega2*I
addParameter(ip, 'F0',      []);
addParameter(ip, 'th0',     []);
addParameter(ip, 'v0',      []);
addParameter(ip, 'w0',      []);   % w0 也可用名称-值对给出 (优先于位置参数)
addParameter(ip, 'atPi2',   []);   % true -> theta0 精确 pi/2 + 中心视窗
addParameter(ip, 'showNeg', []);
addParameter(ip, 'outdir',  '');
addParameter(ip, 'config',  []);   % GUI 默认基准 (struct); 不计入 given
parse(ip, varargin{:});
o = ip.Results;
% 'config' 可覆盖默认 w0 (仅在本次未显式给出 w0 时); 不改变 w0Given.
if ~w0Given && isempty(o.w0) && isstruct(o.config) && ...
        isfield(o.config,'w0') && ~isempty(o.config.w0)
    w0 = double(o.config.w0);
end
if ~isempty(v0pos), o.v0 = v0pos; end
if ~isempty(o.w0)
    w0 = double(o.w0);
    w0Given = true;
end
if ~isnumeric(w0) || ~isscalar(w0)
    error('theta_sweep:BadW0', ['w0 必须是标量数值(rad/s); 只覆盖其他参数时可省略 w0, ' ...
          '直接写名称-值对, 例如 theta_sweep(''th0'',1.4757)']);
end

p = defaultParams(w0, o, o.config);

% given = 本次显式输入的物理量. 有输入值的量不再画 "随其值变化" 的图;
% 未输入的量 (含 w0) 一律照常出多曲线扫描图. omega2 等价于给定 kR.
given = {};
if w0Given, given{end+1} = 'w0'; end
fn = {'mu','muS','m','l','I','kR','F0','th0','v0'};
for k = 1:numel(fn)
    if isfield(o,fn{k}) && ~isempty(o.(fn{k}))
        given{end+1} = fn{k};
    end
end
if ~isempty(o.omega2) && ~any(strcmp(given,'kR'))
    given{end+1} = 'kR';
end
if ~isempty(o.atPi2) && o.atPi2
    given{end+1} = 'th0';       % 初始角被专门指定, 不再画 theta0 变化图
end
if ~isempty(given), given = unique(given); end

% --- 默认 w0 的智能选择 (与 Python 版一致) ---
% 原始数值输入 (不含开关 atPi2/showNeg, 不含 w0) 决定是否智能选择;
% 只给开关 (atPi2/showNeg) 仍是"全默认", 用原始默认值 20.
numGiven = {};
fnNum = {'mu','muS','m','l','I','kR','F0','th0','v0'};
for k = 1:numel(fnNum)
    if isfield(o,fnNum{k}) && ~isempty(o.(fnNum{k}))
        numGiven{end+1} = fnNum{k};
    end
end
if ~isempty(o.omega2) && ~any(strcmp(numGiven,'kR'))
    numGiven{end+1} = 'kR';
end
if ~isempty(v0pos) && ~any(strcmp(numGiven,'v0'))
    numGiven{end+1} = 'v0';
end
autoTrigger = ~w0Given && isempty(o.w0) && ~isempty(numGiven);
w0Meta = [];
if ~w0Given && isempty(o.w0)
    [w0u, w0Meta] = autoW0M(p);
    if autoTrigger
        if strcmp(w0Meta.mode,'auto'), applied = w0u;
        else, applied = 20.0; end
        p.w0 = applied;                 % 只改有效值; w0 变量仍用于输出目录命名
        w0Meta.chosen = applied;
        w0Meta.applied = true;
        fprintf('w0 auto-select: mode=%s -> w0=%.5f\n', w0Meta.mode, applied);
    else
        w0Meta.mode = 'default';
        w0Meta.chosen = p.w0;
        w0Meta.applied = false;
    end
end

if p.v0 <= 0
    fprintf('提示: v0 <= 0, 参考解退化为零线; 建议给定正的粉笔速度 (m/s)\n');
end

here = fileparts(mfilename('fullpath'));
if isempty(here), here = pwd; end
root = here;                       % 'config'.outRoot 可改默认输出根目录
if isstruct(o.config) && isfield(o.config,'outRoot') && ...
        ~isempty(o.config.outRoot)
    root = char(o.config.outRoot);
end
if isempty(o.outdir)
    outdir = fullfile(root, outName(o, w0, w0Given));
else
    outdir = o.outdir;
end
if ~exist(outdir, 'dir'), mkdir(outdir); end

xl = viewX(p);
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
fprintf('dot(theta)_{t=0} = %.4f  ->  C = %.6f\n', p.w0, Cof(p));

[th,u,w] = solveTheta(p);
[lo,hi] = mainWindow(th,u,p.th0);
[gmin,vstar,tstar] = gRange(th,u,p,xl);
cr0 = crossPoints(th,u,p,xl(1),xl(2));
fprintf('physical window = [%.4f, %.4f]\n', lo, hi);
fprintf('v0 = %.4f m/s ; view-limited v0* = %.5f m/s, g_min = %.5f m/s\n', ...
        p.v0, vstar, gmin);
fprintf('intersections in view = %d\n', size(cr0,1));

figBaseline(p, th, u, w, outdir);
if ~any(strcmp(given,'mu'))
    figScan('mu',  scanVals('mu',p),  p, outdir, '02_mu_m.png', ...
            ['Varying friction $\mu_m$ (view ' viewLabel(p) ')']);
end
if ~any(strcmp(given,'F0'))
    figScan('F0',  scanVals('F0',p),  p, outdir, '03_F0.png', ...
            ['Varying drive $F_0$ (view ' viewLabel(p) ')']);
end
if ~any(strcmp(given,'th0'))
    figScan('th0', scanVals('th0',p), p, outdir, '04_theta0.png', ...
            ['Varying $\theta_0\in(\theta_{\mathrm{stop}},' viewEndLbl(p) ')$']);
end
if ~any(strcmp(given,'w0'))
    % dot(theta)^2 / dot(theta) 随初始角速度 w0 变化的 5 条曲线;
    % 未输入 w0 时必须生成, 输入 w0 时整张跳过 (与 20_crossings_w0.png 同规则).
    figScan('w0', scanVals('w0',p), p, outdir, '09_w0.png', ...
            ['Varying initial angular velocity $w_0=\dot\theta_{t=0}$ (view ' ...
             viewLabel(p) ')']);
end
figKRI(p, outdir, given);
figSummary(p, outdir, given);
figDiff(p, outdir, given);
if ~any(strcmp(given,'v0'))
    figV0(p, th, u, outdir);
end
figSlopeField(p, outdir);
if ~any(strcmp(given,'w0'))
    figCrossW0(p, outdir, w0Meta);
end

outputs = {'01_baseline.png'};
if ~any(strcmp(given,'mu')),  outputs{end+1} = '02_mu_m.png';  end
if ~any(strcmp(given,'F0')),  outputs{end+1} = '03_F0.png';    end
if ~any(strcmp(given,'th0')), outputs{end+1} = '04_theta0.png'; end
if ~any(strcmp(given,'kR')) || ~any(strcmp(given,'I'))
    outputs{end+1} = '05_kR_I.png';
end
if ~any(strcmp(given,'mu')) || ~any(strcmp(given,'F0')) || ...
   ~any(strcmp(given,'th0')) || ~any(strcmp(given,'w0'))
    outputs{end+1} = '06_summary.png';
end
outputs{end+1} = '07_difference.png';
if ~any(strcmp(given,'v0')), outputs{end+1} = '08_v0.png'; end
if ~any(strcmp(given,'w0')), outputs{end+1} = '09_w0.png'; end
outputs{end+1} = '19_slope_field.png';
if ~any(strcmp(given,'w0')), outputs{end+1} = '20_crossings_w0.png'; end
if p.showNeg
    figNegative(p, th, u, w, outdir);
    outputs{end+1} = '09_negative.png';
end

allScan = {'02_mu_m.png','03_F0.png','04_theta0.png','05_kR_I.png', ...
           '06_summary.png','07_difference.png','08_v0.png','09_w0.png', ...
           '20_crossings_w0.png'};
skipped = {};
for k = 1:numel(allScan)
    if ~any(strcmp(outputs, allScan{k}))
        skipped{end+1} = allScan{k};
    end
end

if ~any(strcmp(given,'v0')), vscanJSON = scanVals('v0',p);
else, vscanJSON = []; end
if ~any(strcmp(given,'w0')), wscanJSON = scanVals('w0',p);
else, wscanJSON = []; end
if ~any(strcmp(given,'w0')), w0FigName = '20_crossings_w0.png';
else, w0FigName = []; end
mp0 = motionParts(p);
tcJ = jsonOrEmpty(mp0.theta_c);
tfJ = jsonOrEmpty(mp0.theta_f);
tppJ = jsonOrEmpty(mp0.theta_plus_prime);
wfJ = jsonOrEmpty(mp0.w_f);
xbase = baseViewX(p);
vExt = xl(2) > xbase(2) + 1e-9;
if isCenterView(p)
    vcen = pi/2;  vrad = viewRadius(p);
    vrule = 'atPi2 -> view [pi/2-R,pi/2+R], R=pi/2-theta_stop';
else
    vcen = [];  vrad = [];
    vrule = ['theta0>pi/2 -> view [theta0,pi]; ' ...
             'otherwise [theta0,pi/2]'];
end

info = struct('given_inputs', {given}, ...
              'scan_rule', ['given params -> no varying-value figure; ' ...
                 'all others (including w0) get multi-curve scans'], ...
              'skipped_scan_figures', {skipped}, ...
              'effective_params', struct('mu',p.mu,'muS',p.muS, ...
                 'm',p.m,'l',p.l,'I',p.I,'kR',p.kR,'F0',p.F0, ...
                 'th0',p.th0,'w0',p.w0,'v0',p.v0), ...
              'mu_m', p.mu, 'mu_s', p.muS, ...
              'phi1', 'u(theta) solved from (theta0,w0) with mu_m', ...
              'phi2', '(v0/l)^2*csc(theta)^2', ...
              'phi1_prime', 'same ODE with mu_m from (theta_f,Phi2(theta_f))', ...
              'theta_c', tcJ, 'theta_f', tfJ, ...
              'theta_f_found', logical(mp0.theta_f_found), ...
              'theta_c_found', logical(mp0.theta_c_found), ...
              'theta_plus_prime', tppJ, 'dot_theta_at_tf', wfJ, ...
              'slope_field_equation', ['du/dtheta = -(2*I2/I1*u' ...
                 ' + 2*kR*(theta-theta_alpha)/I1)'], ...
              'slope_field_mu_range', [-p.muS p.muS], ...
              'slope_field_shape', ['two opposite circular sectors (bowtie) ' ...
                 'per point, equal radius, angle swept continuously by ' ...
                 'mu in [-mu_s,mu_s]'], ...
              'slope_field_region', ['whole theta>theta0 plane of the ' ...
                 'baseline (a) panel'], ...
              'slope_field_colour_key', ['mu position in [-mu_s,mu_s]: ' ...
                 'saturated blue->purple->red when coloured (no near-white ' ...
                 'midpoint), grey dark->light elsewhere'], ...
              'slope_field_tangent_tick', ['only at theta_f: tangency ' ...
                 'direction, thicker + white halo + topmost zorder; no ' ...
                 'per-point ticks elsewhere'], ...
              'slope_field_nmu', 32, ...
              'slope_field_cmap', 'fieldMu (saturated blue->purple->red)', ...
              'slope_field_hl_nmu', 6, ...
              'slope_field_hl_base', '#452050', ...
              'slope_field_hl_fan_px_max', 34.0, ...
              'slope_field_hl_fan_px_min', 10.0, ...
              'slope_field_hl_fan_px_frac', 0.47, ...
              'slope_field_hl_gap', 1.20, ...
              'slope_field_hl_note', ['highlight fans are pixel-sized to be ' ...
                 'just resolvable and non-overlapping; a dark whole-sector ' ...
                 'underlay fills sub-pixel wedge gaps'], ...
              'slope_field_highlight', [tcJ tfJ], ...
              'solid_segments', struct('phi1','[theta0,theta_c]', ...
                 'phi2','[theta_c,theta_f]', ...
                 'phi1_prime','[theta_f,theta_plus_prime]'), ...
              'slope_field_figures', {{'01_baseline.png','19_slope_field.png'}}, ...
              'scan_figures_have_slope_field', false, ...
              'view_right_rule', ['max(viewEnd, theta_plus_prime) + pad; ' ...
                 'no truncation at the zero, y-axis never rescaled'], ...
              'view_right_extended', logical(vExt), ...
              'kR_over_I', p.kR/p.I, ...
              'omega2_default', 5500, ...
              'I_over_m_l2', p.I/(p.m*p.l^2), ...
              'theta0_default_rule','theta_stop + 0.15*(pi/2 - theta_stop)', ...
              'show_negative_branch', logical(p.showNeg), ...
              'at_pi2', logical(isCenterView(p)), ...
              'C', Cof(p), 'theta_stop', thetaStop(p), 'theta0', p.th0, ...
              'view_mode', viewModeTxt(p), ...
              'view_center', vcen, ...
              'view_radius', vrad, ...
              'view_window', xl, ...
              'view_end', viewEnd(p), ...
              'view_end_label', viewEndTxt(p), ...
              'view_end_rule', vrule, ...
              'v0_m_per_s', p.v0, ...
              'v0_scan_m_per_s', vscanJSON, ...
              'w0_scan_rad_per_s', wscanJSON, ...
              'v0_critical_m_per_s', vstar, ...
              'v0_min_in_view_m_per_s', gmin, ...
              'theta_at_critical', tstar, ...
              'crossings_baseline', cr0, ...
              'ref_u', '(v0/l)^2*csc(theta)^2', ...
              'w0_rule', ['explicit w0 -> given; all defaults -> 20; ' ...
                 'other numeric inputs without w0 -> midpoint of the ' ...
                 '2-intersection (else 1-intersection) w0 interval'], ...
              'w0_selection', w0Meta, ...
              'w0_crossings_figure', w0FigName, ...
              'w0_scan_n', 801, ...
              'physical_window', [lo hi], ...
              'outputs', {outputs});
fid = fopen(fullfile(outdir,'params.json'), 'w');
fprintf(fid, '%s', jsonencode(info));
fclose(fid);
% f1 诊断图已取消, 不再输出 f1 区间.
if isempty(tcJ), tcP = 'n/a'; else, tcP = sprintf('%.5f',tcJ); end
if isempty(tfJ), tfP = 'n/a'; else, tfP = sprintf('%.5f',tfJ); end
if isempty(tppJ), tppP = 'n/a'; else, tppP = sprintf('%.5f',tppJ); end
if isempty(wfJ), wfP = 'n/a'; else, wfP = sprintf('%.4f',wfJ); end
fprintf(['mu_m=%.2f, mu_s=%.2f (slope-field mu in [-mu_s,mu_s]) ; ' ...
         'theta_c=%s, theta_f=%s ' ...
         '(tangency=%d), theta_+''=%s, dot(theta)|_tf=%s\n'], ...
        p.mu, p.muS, tcP, tfP, mp0.theta_f_found, tppP, wfP);
fprintf('given -> skipped varying-value figures: %s\n', strjoin(skipped, ', '));
fprintf('%d figures + params.json  ->  %s\n', numel(outputs), outdir);
end

% ===================================================================== 参数
function nm = outName(o, w0, w0Given)
% 按实际输入的参数生成输出目录名; 未输入任何参数 -> sweep_default
% 顺序固定, 数值用 %.6g; showNeg=true 追加 'neg'; 'outdir' 显式指定时不调用.
order = {'mu','muS','m','l','I','kR','omega2','F0','th0','v0','w0'};
parts = {};
for k = 1:numel(order)
    key = order{k};
    if strcmp(key,'w0')
        if w0Given
            parts{end+1} = ['w0_' fmtVal(w0)];
        end
    elseif isfield(o,key) && ~isempty(o.(key))
        parts{end+1} = [key '_' fmtVal(o.(key))];
    end
end
if isfield(o,'atPi2') && ~isempty(o.atPi2) && o.atPi2
    parts{end+1} = 'pi2';
end
if isfield(o,'showNeg') && ~isempty(o.showNeg) && o.showNeg
    parts{end+1} = 'neg';
end
if isempty(parts)
    nm = 'sweep_default';
else
    nm = 'sweep_';
    for k = 1:numel(parts)
        if k > 1, nm = [nm '_']; end
        nm = [nm parts{k}];
    end
end
end

function s = fmtVal(v)
s = sprintf('%.6g', v);
end

function v = jsonOrEmpty(v)
% NaN / 空值转成 [] 再交给 jsonencode (避免 NaN 无法编码)
if isempty(v) || ~isfinite(v), v = []; end
end

function p = defaultParams(w0,o,cfg)
% 默认参数: 一组自洽的粉笔尺度 (想整体换初值只改下面这几行).
%   实测约束 kR/I = 5500 s^-2 ; I 默认取 m*l^2/3, 但仍是独立输入参数.
p.mu = 0.4;  p.muS = 0.6;  p.m = 0.01;  p.l = 0.05;
p.I = p.m*p.l^2/3;                  % 8.3333e-06 kg*m^2
p.kR = 5500*p.I;                    % 0.0458333 N*m
p.F0 = 0.25;  p.w0 = w0;  p.v0 = 0.95;
p.th0 = [];  p.showNeg = false;
p.centerView = ~isempty(o.atPi2) && o.atPi2;
p.thStart = -1.6;  p.thEnd = 5.0;  p.N = 14000;
% GUI 默认基准: 只改"基准默认值", 不碰 given (用户本次输入仍在下面覆盖).
% w0 已在主流程由 config 覆盖, 故此处不再重复.
if isstruct(cfg) && ~isempty(cfg)
    cf = {'mu','muS','m','l','I','kR','F0','v0','th0','showNeg'};
    for k = 1:numel(cf)
        if isfield(cfg,cf{k}) && ~isempty(cfg.(cf{k}))
            p.(cf{k}) = cfg.(cf{k});
        end
    end
end
f = {'mu','muS','m','l','I','kR','F0','v0','th0','showNeg'};
for k = 1:numel(f)
    if isfield(o,f{k}) && ~isempty(o.(f{k}))
        p.(f{k}) = o.(f{k});
    end
end
% omega2 = kR/I 便利入口: 给出时令 kR = omega2*I (显式 kR 优先)
if isfield(o,'omega2') && ~isempty(o.omega2) && isempty(o.kR)
    p.kR = o.omega2 * p.I;
end
if p.centerView
    p.th0 = pi/2;              % 精确 pi/2, 覆盖任何显式输入的 th0
elseif isempty(p.th0)
    ts = pi/2 - atan(p.mu);
    p.th0 = ts + 0.15*(pi/2 - ts);
end
end

function v = scanVals(key,p)
% 围绕当前有效值的一族扫描值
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

function vals = summaryRange(key,p,n)
if nargin < 3, n = 24; end
b = p.(key);
switch key
    case 'mu'
        vals = linspace(max(0.02,b-0.28), b+0.28, n);
        vals = min(max(vals,0.02),0.95);
    case 'F0',  vals = linspace(0.2*b, 1.8*b, n);
    case 'th0', vals = linspace(thetaStop(p)+0.012, viewEnd(p)-0.006, n);
    case 'w0',  vals = linspace(0, 1.5*b, n);
    otherwise,  vals = linspace(b, b, n);
end
end

% ======================================================= 视窗与参考解工具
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

function xe = viewEnd(p)
% 主视窗右端点: center -> pi-theta_stop; extended -> pi; 否则 pi/2
if isCenterView(p)
    xe = pi - thetaStop(p);
elseif extendedView(p)
    xe = pi;
else
    xe = pi/2;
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

function s = viewLabel(p)
% 视窗区间的 LaTeX 片段 (含 $), 供标题使用
if isCenterView(p)
    s = '$[\theta_{\mathrm{stop}},\,\pi-\theta_{\mathrm{stop}}]$';
else
    s = ['$[\theta_0,' viewEndLbl(p) ']$'];
end
end

function s = viewEndTxt(p)
% 供 params.json 记录的纯文本端点名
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

% ------------------------------------------------------- 运动曲线 / 斜率场计算层
function F = slopeFieldF(t,u,mu,p)
% 斜率场 F(theta,u;mu)=du/dtheta, 只把 I1/I2/theta_alpha
% 中的摩擦系数换成 mu (绘制时用于 mu in [-mu_s,mu_s] 的一族方向).
q = p;  q.mu = mu;
F = -(2*I2f(t,q)./I1f(t,q).*u + 2*p.kR.*(t - thaF(t,q))./I1f(t,q));
end

function r = dRefUF(t,p)
% d Phi2/dtheta = -2*(v0/l)^2*cos(theta)/sin(theta)^3
s = sin(t);  c = cos(t);
r = -2*(p.v0/p.l)^2 .* c ./ (s.^3);
r(~isfinite(r)) = NaN;
end

function r = tangencyResidualF(t,p)
% theta_f 相切条件残差: F(t,Phi2(t);mu_s) - Phi2'(t)
q = p;  q.mu = p.muS;
u = refU(t,p);
F = -(2*I2f(t,q)/I1f(t,q)*u + 2*p.kR*(t-thaF(t,q))/I1f(t,q));
r = F - dRefUF(t,p);
if ~isfinite(r), r = NaN; end
end

function tf = findThetaF(p,tc)
% theta_c 右侧第一个相切点; 找不到返回 []
grid = linspace(tc+1e-4, pi-0.02, 2400);
v = arrayfun(@(t) tangencyResidualF(t,p), grid);
ok = isfinite(v(1:end-1)) & isfinite(v(2:end)) & (v(1:end-1).*v(2:end) < 0);
i = find(ok, 1, 'first');
if isempty(i), tf = []; return; end
tf = fzero(@(t) tangencyResidualF(t,p), [grid(i) grid(i+1)]);
end

function dy = rhsUF(t,y,p)
% Phi1' 的一阶 ODE (mu_m), 与 solveTheta 的积分因子形式数学等价
dy = -(2*I2f(t,p)*y(1) + 2*p.kR*(t-thaF(t,p)))/I1f(t,p);
end

function out = integrateFrom(p,t0,u0,th)
% 以 (t0,u0) 为初值用 mu_m 双向积分, 在 th 网格上给出 Phi1'.
% 积分上限截到 pi-0.02, 避开 csc^2 在 pi 的极点.
out = nan(size(th));
a = max(th(1), 0.05);
b = min(th(end), pi-0.02);
if ~(b > t0 && a < t0), return; end
opts = odeset('RelTol',1e-9,'AbsTol',1e-8);
solR = ode45(@(t,y) rhsUF(t,y,p), [t0 b], u0, opts);
solL = ode45(@(t,y) rhsUF(t,y,p), [t0 a], u0, opts);
mR = (th >= t0) & (th <= b);
mL = (th <= t0) & (th >= a);
if any(mR)
    v = deval(solR, th(mR));  out(mR) = v(:);
end
if any(mL)
    v = deval(solL, th(mL));  out(mL) = v(:);
end
out(~isfinite(out)) = NaN;
end

function z = firstZeroRightF(th,u,t0)
% Phi1' 在 t0 右侧第一个由正到负的过零点; 无则 []
m = th > t0;
t = th(m);  v = u(m);
ok = isfinite(v);
g = ok(1:end-1) & ok(2:end) & (v(1:end-1) > 0) & (v(2:end) <= 0);
i = find(g, 1, 'first');
if isempty(i), z = []; return; end
z = t(i) - v(i)*(t(i+1)-t(i))/(v(i+1)-v(i));
end

function xl = baseViewX(p)
% 不含 theta_+' 扩展的原始视窗 (供 motionParts 求 theta_c, 避免循环依赖)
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

function mp = motionParts(p)
% 一次算出 Phi1/Phi2/Phi1' 与 theta_c/theta_f/theta_+' 并缓存 (persistent Map).
% viewX 与所有绘图函数共用; 每个参数组合只积分一次.
% 找不到 theta_c 或 theta_f 时明确降级 (theta_f = theta_c, 或全 None).
persistent CACHE
if isempty(CACHE), CACHE = containers.Map(); end
key = sprintf('%.10g|', p.mu,p.muS,p.m,p.l,p.I,p.kR,p.F0,p.th0, ...
              p.w0,p.v0,double(isCenterView(p)));
if isKey(CACHE, key), mp = CACHE(key); return; end

[th,u,w,q,K] = solveTheta(p);
xl0 = baseViewX(p);
cr = crossPoints(th,u,p,xl0(1),xl0(2));
if isempty(cr), tc = [];  uc = [];
else, tc = cr(1,1);  uc = cr(1,2);  end
tf = [];  uf = [];  wf = [];  tfFound = false;  tpp = [];
u1p = nan(size(th));  w1p = nan(size(th));
if ~isempty(tc)
    tf = findThetaF(p,tc);
    tfFound = ~isempty(tf);
    if isempty(tf), tInit = tc; else, tInit = tf; end
    uf = refU(tInit,p);
    wf = sqrt(max(uf,0));
    u1p = integrateFrom(p,tInit,uf,th);
    tpp = firstZeroRightF(th,u1p,tInit);
    tf = tInit;                 % 降级时 theta_f = theta_c
end
okp = isfinite(u1p) & (u1p >= 0);
w1p(okp) = sqrt(u1p(okp));
mp = struct('th',th,'u',u,'w',w,'q',q,'K',K, ...
            'crossings',cr,'theta_c',tc,'u_c',uc, ...
            'theta_f',tf,'u_f',uf,'w_f',wf,'theta_f_found',tfFound, ...
            'theta_c_found',~isempty(tc), ...
            'u1p',u1p,'w1p',w1p,'theta_plus_prime',tpp, ...
            'base_view',xl0);
CACHE(key) = mp;
end

function xl = viewX(p)
% 右端 = max(原视窗右端, theta_+') + 余量 (不在零点处刚好截断);
% 左端与纵轴定标保持不变 (尽量不放缩).
xl = baseViewX(p);
mp = motionParts(p);
tpp = mp.theta_plus_prime;
if ~isempty(tpp) && isfinite(tpp)
    xl(2) = max(xl(2), tpp + 0.06 + 0.05);
end
end

function out = clipView(th,arr,xl,pad)
if nargin < 4, pad = 0.02; end
m = (th >= xl(1)-pad) & (th <= xl(2)+pad);
out = arr;  out(~m) = NaN;
end

function r = refU(t,p)
s = sin(t);
r = (p.v0/p.l)^2 ./ (s.^2);
r(~isfinite(r)) = NaN;
end

function r = refW(t,p)
r = abs((p.v0/p.l) ./ sin(t));
r(~isfinite(r)) = NaN;
end

function drawRefU(ax,p,xl,ytop,col,lab,lw)
if nargin < 5 || isempty(col), col = [0.56 0.11 0.42]; end
if nargin < 6 || isempty(lab), lab = 'ref. $(v_0/l)^2\csc^2\theta$'; end
if nargin < 7 || isempty(lw),  lw  = 1.9; end
t = linspace(xl(1), xl(2), 3000);
r = refU(t,p);
r(~isfinite(r) | abs(sin(t)) < 1e-3 | r > 1.02*ytop) = NaN;
if (abs(p.v0/p.l))^2 > ytop
    lab = [lab ' $\uparrow$'];
end
plotSafe(ax,t,r,'-.','Color',col,'LineWidth',lw,'DisplayName',lab);
end

function drawRefW(ax,p,xl,ytop,col,lab,lw)
% 只画正支参考解 (负支不再显示)
if nargin < 5 || isempty(col), col = [0.56 0.11 0.42]; end
if nargin < 6 || isempty(lab), lab = 'ref. $(v_0/l)|\csc\theta|$'; end
if nargin < 7 || isempty(lw),  lw  = 1.9; end
t = linspace(xl(1), xl(2), 3000);
r = refW(t,p);
r(~isfinite(r) | abs(sin(t)) < 1e-3 | r > 1.02*ytop) = NaN;
if abs(p.v0/p.l) > ytop
    lab = [lab ' $\uparrow$'];
end
plotSafe(ax,t,r,'-.','Color',col,'LineWidth',lw,'DisplayName',lab);
end

function cr = crossPoints(th,u,p,xlo,xhi)
% 视窗内 u(theta)=u_ref(theta) 的交点
r = refU(th,p);
d = u - r;
ok = isfinite(u) & isfinite(r) & (u >= 0) & (th >= xlo-1e-9) & (th <= xhi+1e-9);
d(~ok) = NaN;
d1 = d(1:end-1);  d2 = d(2:end);
g  = isfinite(d1) & isfinite(d2) & (d1.*d2 < 0);
idx = find(g);
cr = zeros(0,2);
if isempty(idx), return; end
f  = -d1(idx)./(d2(idx)-d1(idx));
tc = th(idx) + f.*(th(idx+1)-th(idx));
uc = u(idx)  + f.*(u(idx+1) -u(idx));
cr = [tc(:), uc(:)];
end

function g = gCurve(th,u,p)
g = p.l*sqrt(max(u,0)).*abs(sin(th));
end

function [gmin,gmax,tstar] = gRange(th,u,p,xl)
% 视窗内 g=l*sqrt(u)|sin(theta)| 的值域; 交点存在 <=> v0 落在其中
m = isfinite(u) & (u >= 0) & (th >= xl(1)) & (th <= xl(2));
gv = gCurve(th,u,p);  gv = gv(m);  tv = th(m);
if isempty(gv)
    gmin = 0;  gmax = 1;  tstar = xl(2);  return;
end
[gmax,i] = max(gv);
gmin = min(gv);
tstar = tv(i);
end

function markCross(ax,cr,withText,ms,color)
if nargin < 3 || isempty(withText), withText = false; end
if nargin < 4 || isempty(ms),       ms = 8; end
if nargin < 5 || isempty(color),    color = [0.05 0.48 0.29]; end
if isempty(cr), return; end
plotSafe(ax, cr(:,1), cr(:,2), 'o', 'MarkerFaceColor','w', ...
     'MarkerEdgeColor',color,'MarkerSize',ms,'LineWidth',1.8, ...
     'HandleVisibility','off');
if withText
    for k = 1:size(cr,1)
        text(ax, cr(k,1), cr(k,2), ...
             sprintf('$\\theta_\\times=%.3f$', cr(k,1)), ...
             'Interpreter','latex','FontSize',8.2,'Color',color, ...
             'BackgroundColor','w','HorizontalAlignment','center', ...
             'VerticalAlignment','bottom');
    end
end
end

function d = diffCurve(t,u,p,ytop)
% 两函数差值; 扩展视窗 [theta0,pi] 下 csc^2 在 pi 发散,
% 传入 ytop 时屏蔽参考解超出 (a) 面板纵轴的段, 避免差值纵轴被拉爆.
% 默认视窗不传 ytop, 行为不变.
r = refU(t,p);
if nargin >= 4 && ~isempty(ytop)
    r(~(isfinite(r) & r <= 1.02*ytop)) = NaN;
end
d = u - r;
ok = isfinite(d) & isfinite(u) & (u >= 0) & isfinite(r);
d(~ok) = NaN;
end

function c = thetaStop(p)
c = pi/2 - atan(p.mu);
end

function c = Cof(p)
c = p.w0^2 / (2*p.kR);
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

function v = thaF(t,p)
v = rmu(t,p).*(p.F0*p.l/p.kR) + p.th0;
end

function dy = rhsF(t,y,p)
K = exp(y(1));
dy = [ 2*I2f(t,p)./I1f(t,p);  K.*(t - thaF(t,p))./I1f(t,p) ];
end

% ===================================================================== 求解
function [th,u,w,q,K] = solveTheta(p,thStart,thEnd,N)
if nargin < 2 || isempty(thStart), thStart = p.thStart; end
if nargin < 3 || isempty(thEnd),   thEnd   = p.thEnd;   end
if nargin < 4 || isempty(N),       N       = p.N;       end
tR = linspace(p.th0, thEnd,   N);
tL = linspace(p.th0, thStart, N);
opts = odeset('RelTol',1e-10,'AbsTol',1e-12);
[~,yR] = ode45(@(t,y) rhsF(t,y,p), tR, [0;0], opts);
[~,yL] = ode45(@(t,y) rhsF(t,y,p), tL, [0;0], opts);

th = [transpose(tL(end:-1:2)); tR(:)];
q  = [yL(end:-1:2,1);  yR(:,1)];
yy = [yL(end:-1:2,2);  yR(:,2)];
K = exp(q);
u = 2*p.kR*(Cof(p) - yy)./K;
u(~isfinite(u)) = NaN;
w = nan(size(u));
ok = isfinite(u) & (u >= 0);
w(ok) = sqrt(u(ok));
end

function [lo,hi] = mainWindow(th,u,th0)
% 包含 theta0 的那个 u>=0 连通段 (完整物理窗口)
ok = (u >= 0);
x  = [false; ok(:); false];
d  = diff(x);
s  = find(d == 1);
e  = find(d == -1) - 1;
lo = NaN;  hi = NaN;
if isempty(s), return; end
for k = 1:numel(s)
    if th(s(k)) - 1e-9 <= th0 && th0 <= th(e(k)) + 1e-9
        lo = th(s(k));  hi = th(e(k));  return
    end
end
lo = th(s(1));  hi = th(e(1));
end

function out = clipArr(th,arr,lo,hi,pad)
if nargin < 5, pad = 0.32; end
m = (th >= lo - pad) & (th <= hi + pad);
out = arr;  out(~m) = NaN;
end

% ===================================================================== 绘图辅助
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
% 只画落在当前视窗内的竖线; 标签水平、靠上, 避免压住曲线
yl = get(ax,'YLim');  xl = get(ax,'XLim');
ts = thetaStop(p);
dy = yl(2) - yl(1);
if ts >= xl(1) && ts <= xl(2)
    plotSafe(ax,[ts ts],yl,'--','Color',[.45 .45 .45],'HandleVisibility','off');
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

function shadeNeg(ax)
yl = get(ax,'YLim');  xl = get(ax,'XLim');
if ~all(isfinite(yl)) || ~all(isfinite(xl)), return; end
if ~(yl(2) > yl(1)) || ~(xl(2) > xl(1)), return; end
patch(ax,[xl(1) xl(2) xl(2) xl(1)],[yl(1) yl(1) 0 0],[1 0.93 0.91], ...
      'EdgeColor','none','HandleVisibility','off');
end

function yl = ylimU(us)
mx = 0;
for k = 1:numel(us)
    v = us{k};  v = v(isfinite(v));
    if ~isempty(v), mx = max(mx, max(v)); end
end
if ~(mx > 0) || ~isfinite(mx), mx = 1; end
yl = [-0.16*mx, 1.16*mx];
end

function yl = ylimW(ws)
% 只画正支: y 轴自 0 起
mx = 0;
for k = 1:numel(ws)
    v = ws{k};  v = v(isfinite(v));
    if ~isempty(v), mx = max(mx, max(v)); end
end
if ~(mx > 0) || ~isfinite(mx), mx = 1; end
yl = [0, 1.18*mx];
end

% ================================================= 运动曲线 / 斜率场绘图辅助
function v = flattenCell(a)
% 把数组或 cell of arrays 展平成列向量
if iscell(a)
    v = [];
    for k = 1:numel(a)
        x = a{k};  v = [v; x(:)];
    end
else
    v = a(:);
end
end

function yl = ylimMotion(a1,a1p,kind)
% 纵轴只按 Phi1 定标; Phi1' 只允许在 2 倍 Phi1 峰值内参与,
% csc^2 的发散段与 Phi1' 的数学延拓都不拉伸坐标轴 (尽量不放缩).
v1 = flattenCell(a1);  v1 = v1(isfinite(v1));
v2 = flattenCell(a1p); v2 = v2(isfinite(v2) & v2 >= 0);
mx = 0;
if ~isempty(v1), mx = max(v1); end
if ~isempty(v2)
    v2 = v2(v2 <= 2*mx);
    if ~isempty(v2), mx = max(mx, max(v2)); end
end
if ~(mx > 0) || ~isfinite(mx), mx = 1; end
if nargin < 3, kind = 'u'; end
if strcmp(kind,'u'), yl = [-0.16*mx, 1.16*mx];
else,               yl = [0, 1.18*mx];  end
end

function piecewise(ax,th,y,lo,hi,col,lw,lab,dashAlpha)
% [lo,hi] 实线, 其余虚线; lo/hi 为 NaN 或 hi<lo 时整条退化为虚线.
% 实线与虚线共享边界样本, 分段处不断开.
if nargin < 9, dashAlpha = 0.34; end
th = th(:);  y = y(:);
ok = isfinite(y);
if ~any(ok), return; end
if isempty(lo) || isempty(hi) || ~isfinite(lo) || ~isfinite(hi) || hi < lo
    lo = th(1) - 1;  hi = th(1) - 1;
end
i0 = find(th >= lo, 1, 'first');  if isempty(i0), i0 = numel(th); end
i1 = find(th <= hi, 1, 'last');   if isempty(i1), i1 = 1; end
if i1 < i0, tmp = i0;  i0 = i1;  i1 = tmp; end
yd = y;  yd(~ok) = NaN;
cd = dashAlpha*col + (1-dashAlpha)*[1 1 1];
plotSafe(ax,th(1:i0),yd(1:i0),'--','Color',cd,'LineWidth',0.85*lw, ...
         'HandleVisibility','off');
plotSafe(ax,th(i1:end),yd(i1:end),'--','Color',cd,'LineWidth',0.85*lw, ...
         'HandleVisibility','off');
if isempty(lab)
    plotSafe(ax,th(i0:i1),yd(i0:i1),'Color',col,'LineWidth',lw, ...
             'HandleVisibility','off');
else
    plotSafe(ax,th(i0:i1),yd(i0:i1),'Color',col,'LineWidth',lw, ...
             'DisplayName',lab);
end
end

function [c1,c2,c1p] = tripletCurves(p,mp,th,kind)
% 返回 (Phi1, Phi2, Phi1') 在给定 theta 网格上的三条曲线
if nargin < 4, kind = 'u'; end
th = th(:);
if strcmp(kind,'u')
    c1 = mp.u(:);  c2 = refU(th,p);  c1p = mp.u1p(:);
else
    c1 = mp.w(:);  c2 = refW(th,p);  c1p = mp.w1p(:);
end
c2(~isfinite(c2) | abs(sin(th)) < 1e-3) = NaN;
end

function segs = tripletSegs(p,mp)
% 三条曲线各自的实线区间: [theta0,theta_c], [theta_c,theta_f],
% [theta_f,theta_+']  (找不到交点/相切点时相应端点为 NaN -> 全虚线)
tc = mp.theta_c;  tf = mp.theta_f;  tpp = mp.theta_plus_prime;
if isempty(tc),  tc = NaN;  end
if isempty(tf),  tf = NaN;  end
if isempty(tpp), tpp = NaN; end
segs = {[p.th0 tc], [tc tf], [tf tpp]};
end

function drawTriplet(ax,th,curves,segs,cols,labs,lw)
% 按实虚线规则一次画 Phi1/Phi2/Phi1'; curves{k} 为 [] 时跳过该条
for k = 1:3
    if isempty(curves{k}), continue; end
    piecewise(ax,th,curves{k},segs{k}(1),segs{k}(2), ...
              cols(k,:),lw,labs{k});
end
end

function fieldMarks(ax,p,mp)
% theta_c / theta_f / theta_+' 竖线 + 水平标签 (与 marks 的标签错开高度)
xl = get(ax,'XLim');  yl = get(ax,'YLim');  dy = yl(2)-yl(1);
items = {mp.theta_c,          '$\theta_c$',   [0.05 0.48 0.29], 0.36; ...
         mp.theta_f,          '$\theta_f$',   [0.56 0.11 0.42], 0.51; ...
         mp.theta_plus_prime, '$\theta_{+}''$', [0.84 0.33 0.10], 0.66};
for k = 1:3
    v = items{k,1};
    if isempty(v) || ~isfinite(v) || v < xl(1) || v > xl(2), continue; end
    plotSafe(ax,[v v],yl,':','Color',items{k,3},'LineWidth',1.3, ...
             'HandleVisibility','off');
    text(ax,v+0.005,yl(2)-items{k,4}*dy,items{k,2}, ...
         'Interpreter','latex','FontSize',9.2, ...
         'HorizontalAlignment','left','Color',items{k,3}, ...
         'BackgroundColor','w');
end
end

function [lo,hi] = slopeBounds(p,mp,xl,yl)
% 诊断/色标用的斜率范围: 覆盖整个显示平面与 mu in [-mu_s,mu_s].
% (扇形颜色本身按 mu 的归一化位置着色, 见 fanColorZ; 这里只给量级参考.)
if nargin < 4, yl = [-100 600]; end
mus = linspace(-p.muS,p.muS,11);
xs = linspace(max(xl(1),0.05), min(xl(2),pi-0.02), 16);
us = linspace(yl(1),yl(2),9);
vals = [];
for x = xs
    if abs(sin(x)) < 0.06, continue; end
    for u = us
        for j = 1:numel(mus)
            v = slopeFieldF(x,u,mus(j),p);
            if isfinite(v), vals(end+1) = v; end
        end
    end
end
if isempty(vals), lo = -1;  hi = 1;  return; end
lo = min(vals);  hi = max(vals);
d = hi - lo;  if ~(d > 0), d = 1; end
lo = lo - 0.04*d;  hi = hi + 0.04*d;
end

function c = fieldMuZ(z)
% z in [0,1] -> 全程高饱和 蓝 -> 紫 -> 红 (中点不再接近白色).
% coolwarm 的中点是白色, 在本就很窄的 mu 扇形上会被白底吞掉, 割裂成断续
% 细针, 使"哪个扇形对应什么颜色"无法分辨; 故改用全程饱和的三段渐变.
blue = [0.13 0.36 0.88];  pur = [0.60 0.22 0.72];  red = [0.90 0.17 0.14];
z = min(max(z,0),1);
if z < 0.5
    c = blue + (pur-blue)*(z/0.5);
else
    c = pur + (red-pur)*((z-0.5)/0.5);
end
end

function c = fanColorZ(z,gray)
% mu 在 [-mu_s,mu_s] 内的归一化位置 -> 颜色/明度.
% F(theta,u;mu) 对 mu 单调, 故等价于"在 mu 族内按斜率渐变着色": 扇形内
% 每个角度方向 (一个 mu) 颜色/明度各不同且沿角度连续; 两瓣同一 z.
z = min(max(z,0),1);
if gray
    g = 0.24 + 0.62*z;
    c = [g g g];
else
    c = fieldMuZ(z);
end
end

function cfg = fieldCfg()
% 斜率场绘制参数 (与 Python 的 FIELD_* 常量一一对应)
cfg.nmu     = 32;       % 全平面灰色扇形: mu 连续细分段数
cfg.hlNmu   = 6;        % 高亮段彩色扇形楔形数 (少: 每段弧宽 >1px)
cfg.K       = 8;        % 每个楔形圆弧上的采样点 (真圆扇形)
cfg.R       = 20;       % 全平面圆扇形半径 (显示像素) = FIELD_LEN_PX/2
cfg.gridPx  = 92;       % 全平面网格像素间距
cfg.hlMaxPx = 34.0;     % 高亮段彩色扇形直径上限 (显示像素)
cfg.hlMinPx = 10.0;     % 下限
cfg.hlFrac  = 0.47;     % 直径 <= 高亮段屏幕像素长度 * 该系数
cfg.hlGap   = 1.20;     % 相邻彩色扇形中心距 / 直径 (恰好可分辨)
cfg.hlBase  = [0.271 0.125 0.314];   % #452050 深色整体底衬扇形
end

function [lo,hi] = drawSlopeField(ax,p,mp)
% theta0 右侧整个平面上的"对称双圆扇形"斜率场.
% 每个采样点以自身为圆心、固定半径 R, mu in [-mu_s,mu_s] 连续扫出的屏幕
% 方向角区间细分成 nmu 个首尾相接的楔形, 沿角度按 mu 连续着色, 再画一个
% 旋转 180 度的对顶瓣 -> 关于圆心中心对称的蝴蝶结 (画出来是两个扇形).
% (1) 全平面灰色网格扇形;
% (2) Phi2 实线段 [theta_c,theta_f] 彩色扇形: 直径/间距按该段屏幕像素长度
%     自适应, 相邻恰好可分辨、互不重叠; 每点先铺深色整体扇形填住细分
%     楔形间的亚像素缝, 再铺彩色楔形; 各扇形正下方各垫一小段白底,
%     扇形之间保留 Phi2 品红实线作分隔, 实线分段本身也仍可见.
% 相切短线由 drawTangentTicks 单独画 (只在 theta_f, 置于最上层).
xl = get(ax,'XLim');  yl = get(ax,'YLim');
pos = get(ax,'Position');  fp = get(get(ax,'Parent'),'Position');
Wpx = pos(3)*fp(3);  Hpx = pos(4)*fp(4);
[lo,hi] = slopeBounds(p,mp,xl,yl);
if ~(Wpx > 0 && Hpx > 0), return; end
dthPx = (xl(2)-xl(1))/Wpx;   duPx = (yl(2)-yl(1))/Hpx;
% 屏幕倾角 tan = du/dtheta * (px/u)/(px/rad) = dthPx/duPx (与 Python 一致).
ratio = dthPx/duPx;
cfg = fieldCfg();
mus  = linspace(-p.muS,p.muS,cfg.nmu+1);
musH = linspace(-p.muS,p.muS,cfg.hlNmu+1);
if p.muS > 0
    zmu  = (mus +p.muS)/(2*p.muS);
    zmuH = (musH+p.muS)/(2*p.muS);
else
    zmu  = linspace(0,1,cfg.nmu+1);
    zmuH = linspace(0,1,cfg.hlNmu+1);
end
tc = mp.theta_c;  tf = mp.theta_f;

% --- (1) 全平面灰色网格 ---
[Vg,Fg,Cg] = deal(zeros(0,2),zeros(0,cfg.K+2),zeros(0,3));
dx = cfg.gridPx*dthPx;  dy = cfg.gridPx*duPx;
gx = (max(xl(1),p.th0)+0.45*dx) : dx : xl(2);
gy = (yl(1)+0.55*dy) : dy : yl(2);
for x = gx
    for u = gy
        [Vg,Fg,Cg] = addBowtie(Vg,Fg,Cg,x,u,mus,zmu,p,cfg, ...
                               ratio,dthPx,duPx,true,cfg.R,false,[]);
    end
end
if ~isempty(Fg)
    patch('Parent',ax,'Faces',Fg,'Vertices',Vg,'FaceVertexCData',Cg, ...
          'FaceColor','flat','EdgeColor','none','FaceAlpha',0.82, ...
          'HandleVisibility','off');
end

% --- (2) Phi2 实线段彩色 ---
if ~isempty(tc) && ~isempty(tf) && tf > tc
    segPx = (tf-tc)/dthPx;                       % 该段屏幕长度 (显示像素)
    Lhl  = min(cfg.hlMaxPx, max(cfg.hlMinPx, cfg.hlFrac*segPx));
    Rhl  = 0.5*Lhl;
    step = cfg.hlGap*Lhl*dthPx;
    xs = (tc+0.5*step) : step : tf;
    if isempty(xs), xs = 0.5*(tc+tf); end
    % 每个扇形正下方各垫一小段白底 (长度略小于扇形直径): 扇形之间保留
    % Phi2 品红实线作为分隔, 既让颜色纯净、彼此恰好可分辨, 实线也可见.
    hp = 0.42*Lhl*dthPx;
    for x = xs
        u = refU(x,p);
        if ~isfinite(u) || u < yl(1) || u > yl(2), continue; end
        xx = linspace(x-hp,x+hp,12);
        plotSafe(ax,xx,refU(xx,p),'Color','w','LineWidth',2.8, ...
                 'HandleVisibility','off');
    end
    % 深色整体底衬扇形: 覆盖整个 mu 方向角区间, 填住亚像素楔形间的缝.
    [Vb,Fb,Cb] = deal(zeros(0,2),zeros(0,cfg.K+2),zeros(0,3));
    for x = xs
        u = refU(x,p);
        if ~isfinite(u), continue; end
        [Vb,Fb,Cb] = addBowtie(Vb,Fb,Cb,x,u,musH,zmuH,p,cfg, ...
                               ratio,dthPx,duPx,false,Rhl,true,cfg.hlBase);
    end
    if ~isempty(Fb)
        patch('Parent',ax,'Faces',Fb,'Vertices',Vb,'FaceVertexCData',Cb, ...
              'FaceColor','flat','EdgeColor','none','FaceAlpha',0.92, ...
              'HandleVisibility','off');
    end
    % 彩色楔形扇形 (画在曲线 / 白底 / 底衬之上)
    [Vc,Fc,Cc] = deal(zeros(0,2),zeros(0,cfg.K+2),zeros(0,3));
    for x = xs
        u = refU(x,p);
        if ~isfinite(u) || u < yl(1) || u > yl(2), continue; end
        [Vc,Fc,Cc] = addBowtie(Vc,Fc,Cc,x,u,musH,zmuH,p,cfg, ...
                               ratio,dthPx,duPx,false,Rhl,false,[]);
    end
    if ~isempty(Fc)
        patch('Parent',ax,'Faces',Fc,'Vertices',Vc,'FaceVertexCData',Cc, ...
              'FaceColor','flat','EdgeColor','none','FaceAlpha',1.0, ...
              'HandleVisibility','off');
    end
end
end

function [V,F,C] = addBowtie(V,F,C,x,u,mus,zmu,p,cfg,ratio,dthPx,duPx, ...
                             gray,R,whole,wholeColor)
% 在 (x,u) 处向 V/F/C 追加一个对称双圆扇形 (两个对顶瓣).
% whole=true 时只画一个覆盖整个 mu 方向角区间的底衬扇形 (填缝用).
if abs(sin(x)) < 0.02, return; end
n = numel(mus);
sl = zeros(1,n);
for j = 1:n
    sl(j) = slopeFieldF(x,u,mus(j),p);
end
ph = atan(sl*ratio);
if whole
    a = min(ph);  b = max(ph);
    if b - a < 1e-4, return; end
    for off = [0 pi]
        ang = linspace(a+off,b+off,cfg.K);
        vx = [x, x + R*cos(ang)*dthPx, x];
        vy = [u, u + R*sin(ang)*duPx, u];
        n0 = size(V,1);
        V = [V; vx(:) vy(:)];
        F = [F; n0+(1:cfg.K+2)];
        C = [C; wholeColor];
    end
    return;
end
for j = 1:n-1
    a = ph(j);  b = ph(j+1);
    if b < a, t = a;  a = b;  b = t;  end
    if b - a < 1e-4, continue; end
    col = fanColorZ(0.5*(zmu(j)+zmu(j+1)),gray);
    for off = [0 pi]
        ang = linspace(a+off,b+off,cfg.K);
        vx = [x, x + R*cos(ang)*dthPx, x];
        vy = [u, u + R*sin(ang)*duPx, u];
        n0 = size(V,1);
        V = [V; vx(:) vy(:)];
        F = [F; n0+(1:cfg.K+2)];
        C = [C; col];
    end
end
end

function drawTangentTicks(ax,p,mp)
% 只在 theta_f 画一条相切短线: mu_s 支与 Phi2 相切 (F=Phi2'), 取 mu 族
% 中该方向的颜色 (红端), 加粗 + 白描边并置于最上层 (本函数在曲线/扇形/标注
% 之后调用), 保证颜色显示在曲线上层. 长度约为扇形半径的一半, 醒目又不压住
% 彩色扇形; 其余各点只画彩色扇形, 不逐点叠短线.
xl = get(ax,'XLim');
pos = get(ax,'Position');  fp = get(get(ax,'Parent'),'Position');
Wpx = pos(3)*fp(3);  Hpx = pos(4)*fp(4);
if ~(Wpx > 0 && Hpx > 0), return; end
dthPx = (xl(2)-xl(1))/Wpx;
yl = get(ax,'YLim');  duPx = (yl(2)-yl(1))/Hpx;
ratio = dthPx/duPx;
cfg = fieldCfg();
tc = mp.theta_c;  tf = mp.theta_f;
if isempty(tc) || isempty(tf) || ~(tf > tc), return; end
if ~(mp.theta_f_found && tf >= xl(1) && tf <= xl(2)), return; end
segPx = (tf-tc)/dthPx;
Lhl = min(cfg.hlMaxPx, max(cfg.hlMinPx, cfg.hlFrac*segPx));
rr = 0.45*0.5*Lhl;                    % 半长 = 0.45*Rhl
x = tf;  u = refU(x,p);
if ~isfinite(u), return; end
ph = atan(dRefUF(x,p)*ratio);
ex = rr*cos(ph)*dthPx;  ey = rr*sin(ph)*duPx;
plotSafe(ax,[x-ex x+ex],[u-ey u+ey],'Color','w','LineWidth',3.4, ...
         'HandleVisibility','off');
plotSafe(ax,[x-ex x+ex],[u-ey u+ey],'Color',fieldMuZ(1), ...
         'LineWidth',2.2,'HandleVisibility','off');
end

% ============================================ 默认 w0 的智能选择 (图 20)
function info = w0ScanInfoM(p)
% 一次 ODE 积分即可扫描整族 w0.
% solveTheta 中 q=lnK 与 yy 都与 w0/v0 无关, 且
%   u = 2*kR*(C-yy)/K,  C = w0^2/(2*kR)
% => u(theta;w) = u(theta;w0) + (w^2-w0^2)/K(theta).
% 返回每个 w0 在基础视窗内的交点数与交点位置.
[th,u0,~,~,K] = solveTheta(p);
xl0 = baseViewX(p);
wmax = max([50.0, 2.0*p.v0/max(p.l,1e-12), 1.2*p.w0]);
wg = linspace(0,wmax,801);
n = numel(wg);
counts = zeros(1,n);  xs = cell(1,n);
for k = 1:n
    uw = u0 + (wg(k)^2 - p.w0^2)./K;
    cr = crossPoints(th,uw,p,xl0(1),xl0(2));
    counts(k) = size(cr,1);
    xs{k} = cr(:,1)';
end
info = struct('w0_grid',wg,'counts',counts,'crossings',{xs}, ...
              'th',th,'u0',u0,'K',K,'xl0',xl0,'wmax',wmax);
end

function seg = longestW0SegmentM(wg,counts,target)
% 交点数恰为 target 的最长连续 w0 区间 [lo,hi]; 不存在返回 [].
best = [];  st = [];
n = numel(counts);
for k = 1:n
    c = counts(k);
    if c == target && isempty(st), st = k; end
    if ~isempty(st) && (c ~= target || k == n)
        if c == target && k == n, e = k; else, e = k-1; end
        if e >= st && (isempty(best) || wg(e)-wg(st) > best(2)-best(1))
            best = [wg(st) wg(e)];
        end
        st = [];
    end
end
seg = best;
end

function [used, meta] = autoW0M(p)
% 未输入 w0 但输入了其它数值参数时的默认 w0:
% 优先取 Phi1 与 Phi2 有 2 个交点的最长 w0 区间中点; 无则取 1 交点区间
% 中点; 连 1 个交点都没有才回退原始默认值 20.
info = w0ScanInfoM(p);
s2 = longestW0SegmentM(info.w0_grid,info.counts,2);
s1 = longestW0SegmentM(info.w0_grid,info.counts,1);
if ~isempty(s2),      seg = s2;  target = 2;
elseif ~isempty(s1),  seg = s1;  target = 1;
else,                 seg = [];  target = [];
end
if ~isempty(seg)
    used = 0.5*(seg(1)+seg(2));  mode = 'auto';
else
    used = 20.0;  mode = 'fallback';
end
meta = struct('mode',mode,'target_crossings',target, ...
              'interval',seg,'chosen',used, ...
              'scan_max',info.wmax,'scan_n',801,'fallback',20.0);
end

function figCrossW0(p,outdir,meta)
% 交点 theta_x 随 w0 的轨迹 (类比 figV0 的 v0 版), 未输入 w0 时生成.
% (a) 若干条不同 w0 下的 Phi1 曲线与固定 Phi2, 交点用圆点标出;
% (b) 两条交点分支 theta_x(w0) + 2 交点区间阴影 + 当前有效 w0 竖线.
mp = motionParts(p);
th = mp.th;  u0 = mp.u;  K = mp.K;
xl0 = baseViewX(p);  xl = viewX(p);
wcur = p.w0;
if ~isempty(meta) && isfield(meta,'scan_max') && ~isempty(meta.scan_max)
    wmax = meta.scan_max;
else
    wmax = max([50.0, 2.0*p.v0/max(p.l,1e-12), 1.2*wcur]);
end
wg = linspace(0,wmax,360);
br1 = nan(size(wg));  br2 = nan(size(wg));
for k = 1:numel(wg)
    uw = u0 + (wg(k)^2 - wcur^2)./K;
    cr = crossPoints(th,uw,p,xl0(1),xl0(2));
    if size(cr,1) >= 1, br1(k) = cr(1,1);   end
    if size(cr,1) >= 2, br2(k) = cr(end,1); end
end
ok = isfinite(br1) | isfinite(br2);
if any(ok)
    ids = find(ok);  lo = wg(ids(1));  hi = wg(ids(end));
    pad = 0.14*max(hi-lo,1.0);
    wlo = max(0.0,lo-pad);  whi = hi+pad;
else
    wlo = 0.0;  whi = wmax;
end

C = palette();  crossCol = [0.56 0.11 0.42];
fig = figure('Color','w','Position',[80 40 1340 540]);
ax1 = axes('Parent',fig,'Position',[0.070 0.150 0.405 0.700]);
hold(ax1,'on');  grid(ax1,'on');  set(ax1,'XLim',xl);
tv = linspace(xl(1),xl(2),2400);
plotSafe(ax1,tv,refU(tv,p),'-.','Color',C(2,:),'LineWidth',2.0, ...
         'DisplayName','$\Phi_2$ (fixed)');
wshow = linspace(wlo,whi,5);
fam = cell(1,5);
for j = 1:5
    fam{j} = clipView(th,u0+(wshow(j)^2-wcur^2)./K,xl);
end
set(ax1,'YLim',ylimU(fam));
for j = 1:5
    cj = C(mod(j-1,size(C,1))+1,:);
    uw = fam{j};  uw(uw < 0) = NaN;
    plotSafe(ax1,th,uw,'Color',cj,'LineWidth',1.9, ...
             'DisplayName',sprintf('$w_0=%.2f$',wshow(j)));
    cr = crossPoints(th,u0+(wshow(j)^2-wcur^2)./K,p,xl0(1),xl0(2));
    if ~isempty(cr)
        plotSafe(ax1,cr(:,1),cr(:,2),'o','MarkerFaceColor','w', ...
                 'MarkerEdgeColor',cj,'MarkerSize',6,'LineStyle','none', ...
                 'LineWidth',1.8,'HandleVisibility','off');
    end
end
marks(ax1,p);
deco(ax1,'$\dot\theta^2$');
title(ax1,['(a) family of $\Phi_1$ for five $w_0$, ' ...
           '$\circ$ = intersection'],'Interpreter','latex','FontSize',10.2);

ax2 = axes('Parent',fig,'Position',[0.560 0.150 0.405 0.700]);
hold(ax2,'on');  grid(ax2,'on');
plotSafe(ax2,wg,br1,'Color',C(1,:),'LineWidth',2.1, ...
         'DisplayName','left branch $\theta_{\times,1}$');
plotSafe(ax2,wg,br2,'Color',C(3,:),'LineWidth',2.1, ...
         'DisplayName','right branch $\theta_{\times,2}$');
seg = [];
if ~isempty(meta) && isfield(meta,'interval'), seg = meta.interval; end
if numel(seg) == 2
    patch(ax2,[seg(1) seg(2) seg(2) seg(1)], ...
          [xl(1) xl(1) xl(2) xl(2)],crossCol,'FaceAlpha',0.10, ...
          'EdgeColor','none','HandleVisibility','off');
    plotSafe(ax2,[seg(1) seg(1)],xl,':','Color',crossCol, ...
             'LineWidth',1.2,'HandleVisibility','off');
    plotSafe(ax2,[seg(2) seg(2)],xl,':','Color',crossCol, ...
             'LineWidth',1.2,'HandleVisibility','off');
end
plotSafe(ax2,[wcur wcur],xl,':','Color','k','LineWidth',1.4, ...
         'HandleVisibility','off');
cr0 = crossPoints(th,u0,p,xl0(1),xl0(2));
if ~isempty(cr0)
    plotSafe(ax2,repmat(wcur,size(cr0,1),1),cr0(:,1),'o', ...
             'MarkerFaceColor','w','MarkerEdgeColor','k','MarkerSize',6.5, ...
             'LineStyle','none','LineWidth',1.8,'HandleVisibility','off');
end
set(ax2,'XLim',[wlo whi],'YLim',xl);
if numel(seg) == 2
    msg = sprintf(['2-intersection $w_0\\in[%.3f,%.3f]$\n' ...
                   'current $w_0=%.3f$'],seg(1),seg(2),wcur);
else
    msg = sprintf(['no 2-intersection interval found\n' ...
                   'current $w_0=%.3f$'],wcur);
end
text(ax2,0.02,0.97,msg,'Units','normalized','Interpreter','latex', ...
     'FontSize',8.0,'Color',crossCol,'HorizontalAlignment','left', ...
     'VerticalAlignment','top','BackgroundColor','w');
xlabel(ax2,'$w_0$  (rad/s)','Interpreter','latex');
ylabel(ax2,'$\theta_\times$  (rad)','Interpreter','latex');
set(ax2,'FontSize',9);
h2 = legend(ax2,'Location','southeast','FontSize',8.0);
set(h2,'Interpreter','latex');
title(ax2,'(b) intersection locus vs. $w_0$ (view-limited)', ...
      'Interpreter','latex','FontSize',10.2);
lowerAxes(fig,0.855);
ttl(sprintf(['Intersections $\\Phi_1\\cap\\Phi_2$ vs. ' ...
             '$w_0=\\dot\\theta_{t=0}$   |   ' ...
             '$v_0=%.3f$ m/s, $l=%.4f$ m, current $w_0=%.3f$'], ...
            p.v0,p.l,wcur));
savepng(fig, fullfile(outdir,'20_crossings_w0.png'));
close(fig);
end

function ttl(str)
annotation('textbox',[0.010 0.936 0.980 0.058],'String',str, ...
           'EdgeColor','none','HorizontalAlignment','center', ...
           'VerticalAlignment','middle','Interpreter','latex','FontSize',11.5);
end

function lg(loc,fs)
h = legend('Location',loc,'FontSize',fs);
set(h,'Interpreter','latex');
end

% ===================================================================== 图 1
function figBaseline(p,th,u,w,outdir)
% baseline: Phi1/Phi2/Phi1' 实虚线分段 + theta0 右侧整个平面的对称双圆扇形
C = palette();
mp = motionParts(p);
xl = viewX(p);
[au1,au2,au1p] = tripletCurves(p,mp,th,'u');
[aw1,aw2,aw1p] = tripletCurves(p,mp,th,'w');
uv = {clipView(th,au1,xl), clipView(th,au2,xl), clipView(th,au1p,xl)};
wv = {clipView(th,aw1,xl), clipView(th,aw2,xl), clipView(th,aw1p,xl)};
segs = tripletSegs(p,mp);
cr = mp.crossings;
cols = [C(1,:); 0.56 0.11 0.42; C(2,:)];    % Phi1 蓝 / Phi2 紫红 / Phi1' 橙
labs = {'$\Phi_1$','$\Phi_2$','$\Phi_1''$'};

fig = figure('Color','w','Position',[70 60 1250 610]);
ax1 = subplot(1,2,1); hold on; grid on;
set(ax1,'XLim',xl,'YLim',ylimMotion(uv{1},uv{3},'u'));
ax2 = subplot(1,2,2); hold on; grid on;
set(ax2,'XLim',xl,'YLim',ylimMotion(wv{1},wv{3},'w'));
% 先固定 axes 尺寸 (lowerAxes), 使扇形的屏幕角度换算与最终 print 一致;
% 再按 底层(阴影/扇形) -> 中层(曲线/标记) -> 顶层(相切短线) 顺序绘制.
lowerAxes(fig, 0.845);
shadeNeg(ax1);
drawSlopeField(ax1,p,mp);            % 全平面对称双圆扇形 (底层)
drawTriplet(ax1,th,uv,segs,cols,labs,2.3);
plotSafe(ax1,[xl(1) xl(2)],[p.w0^2 p.w0^2],'--','Color',[.45 .45 .45], ...
     'LineWidth',0.9,'HandleVisibility','off');
plotSafe(ax1,p.th0,p.w0^2,'o','Color',cols(1,:),'MarkerSize',7, ...
     'HandleVisibility','off');
markCross(ax1,cr,false,7);
marks(ax1,p);
fieldMarks(ax1,p,mp);
deco(ax1,'$\dot\theta^2$');
title(ax1,['(a) $\dot\theta^2(\theta)$; symmetric two-lobe fans ' ...
      'over the whole $\theta>\theta_0$ plane'],'Interpreter','latex');

drawTriplet(ax2,th,wv,segs,cols,{[], [], []},2.3);
plotSafe(ax2,[xl(1) xl(2)],[p.w0 p.w0],'--','Color',[.45 .45 .45], ...
     'LineWidth',0.9,'HandleVisibility','off');
plotSafe(ax2,p.th0,p.w0,'o','Color',cols(1,:),'MarkerSize',7, ...
     'HandleVisibility','off');
if ~isempty(cr)
    markCross(ax2,[cr(:,1) sqrt(max(cr(:,2),0))],false,6);
end
marks(ax2,p);
fieldMarks(ax2,p,mp);
deco(ax2,'$\dot\theta$');
title(ax2,'(b) $\dot\theta(\theta)$ (positive branch)','Interpreter','latex');

% 图例: 3 条曲线 + 2 种扇形 + 虚线说明 (NaN 占位, 降级时也不缺项)
plot(ax1,nan,nan,'-','Color',cols(1,:),'LineWidth',2.3, ...
     'DisplayName','$\Phi_1$');
plot(ax1,nan,nan,'-','Color',cols(2,:),'LineWidth',2.3, ...
     'DisplayName','$\Phi_2$');
plot(ax1,nan,nan,'-','Color',cols(3,:),'LineWidth',2.3, ...
     'DisplayName','$\Phi_1''$');
plot(ax1,nan,nan,'s','MarkerFaceColor',fieldMuZ(0.85), ...
     'MarkerEdgeColor','none','DisplayName', ...
     'coloured fans + tangent tick $[\theta_c,\theta_f]$');
plot(ax1,nan,nan,'s','MarkerFaceColor',[0.72 0.72 0.72], ...
     'MarkerEdgeColor','none','DisplayName', ...
     'grey fans (elsewhere): brightness by $\mu$');
plot(ax1,nan,nan,'--','Color',[.45 .45 .45],'LineWidth',1.2, ...
     'DisplayName','dashed = inactive part of each curve');
h = legend(ax1,'Orientation','horizontal','FontSize',7.8);
set(h,'Interpreter','latex','Position',[0.04 0.010 0.92 0.060]);
ttl(sprintf(['Baseline (view %s): $\\Phi_1,\\Phi_2,\\Phi_1''$ + ' ...
             '$\\mu\\in[-\\mu_s,\\mu_s]$ slope field   |   ' ...
             '$\\mu_m=%.2f$, $\\mu_s=%.2f$, $\\dot\\theta_{t=0}=%.2f$'], ...
            viewLabel(p), p.mu, p.muS, p.w0));
drawTangentTicks(ax1,p,mp);          % 相切短线置于最顶层

if isempty(mp.theta_c) || ~isfinite(mp.theta_c), tcS = 'n/a';
else, tcS = sprintf('%.4f',mp.theta_c); end
if isempty(mp.theta_f) || ~isfinite(mp.theta_f), tfS = 'n/a';
else, tfS = sprintf('%.4f',mp.theta_f); end
if isempty(mp.theta_plus_prime) || ~isfinite(mp.theta_plus_prime), tppS = 'n/a';
else, tppS = sprintf('%.4f',mp.theta_plus_prime); end
if isempty(mp.w_f) || ~isfinite(mp.w_f), wfS = 'n/a';
else, wfS = sprintf('%.3f',mp.w_f); end
note = sprintf(['$\\theta_c=%s$, $\\theta_f=%s$, $\\theta_{+}''=%s$, ' ...
                '$\\dot\\theta|_{t_f}=%s$;  right edge $=\\max(%s,\\theta_{+}'')+$pad'], ...
               tcS,tfS,tppS,wfS,viewEndLbl(p));
if ~mp.theta_c_found
    note = [note '   [no intersection: no theta_c / theta_f / Phi1'']'];
elseif ~mp.theta_f_found
    note = [note '   [no tangency: $\theta_f\equiv\theta_c$]'];
end
fanTxt = ['fans: 2 symmetric sectors/point, $\mu\in[-\mu_s,\mu_s]$, ' ...
          'blue$\to$purple$\to$red / dark$\to$light; tangent tick at $\theta_f$'];
text(ax1,0.015,0.030,sprintf('%s\n%s',note,fanTxt), ...
     'Units','normalized','Interpreter','latex','FontSize',7.7, ...
     'Color',[0.25 0.25 0.25],'HorizontalAlignment','left', ...
     'VerticalAlignment','bottom','BackgroundColor','w');
savepng(fig, fullfile(outdir,'01_baseline.png'));
close(fig);
end

% ===================================================================== 图 19
function figSlopeField(p,outdir)
% 斜率场专用说明图: (a) 对称双圆扇形全景 + 色标; (b) theta_f 相切条件诊断
C = palette();
mp = motionParts(p);
th = mp.th;
xl = viewX(p);
[au1,au2,au1p] = tripletCurves(p,mp,th,'u');
uv = {clipView(th,au1,xl), clipView(th,au2,xl), clipView(th,au1p,xl)};
segs = tripletSegs(p,mp);
cols = [C(1,:); 0.56 0.11 0.42; C(2,:)];

fig = figure('Color','w','Position',[70 60 1250 600]);
ax1 = subplot(1,2,1); hold on; grid on;
set(ax1,'XLim',xl,'YLim',ylimMotion(uv{1},uv{3},'u'));
ax2 = subplot(1,2,2); hold on; grid on;
lowerAxes(fig, 0.900);
drawSlopeField(ax1,p,mp);            % 扇形底层 (axes 尺寸已固定)
drawTriplet(ax1,th,uv,segs,cols,{'$\Phi_1$','$\Phi_2$','$\Phi_1''$'},1.9);
marks(ax1,p);  fieldMarks(ax1,p,mp);
deco(ax1,'$\dot\theta^2$');
title(ax1,['(a) symmetric two-lobe circular fans over the whole ' ...
      '$\theta>\theta_0$ plane'],'Interpreter','latex');
h = legend(ax1,'Location','northeast','FontSize',8.0);
set(h,'Interpreter','latex');

tg = linspace(xl(1), min(xl(2),pi-0.02), 900);
mus = linspace(-p.muS,p.muS,9);       % [-mu_s,mu_s] 上的一族方向
cmap = jet(numel(mus));
allv = [];
for j = 1:numel(mus)
    fv = arrayfun(@(t) slopeFieldF(t,refU(t,p),mus(j),p), tg);
    fv(~isfinite(fv) | abs(sin(tg)) < 0.06) = NaN;
    allv = [allv fv(isfinite(fv))];
    if any(j == [1 ceil(numel(mus)/2) numel(mus)])
        lab = sprintf('$\\mu=%.2f$',mus(j));
        plotSafe(ax2,tg,fv,'Color',cmap(j,:),'LineWidth',1.6, ...
                 'DisplayName',lab);
    else
        plotSafe(ax2,tg,fv,'Color',cmap(j,:),'LineWidth',1.6, ...
                 'HandleVisibility','off');
    end
end
dref = dRefUF(tg,p);
dref(~isfinite(dref) | abs(sin(tg)) < 0.06) = NaN;
allv = [allv dref(isfinite(dref))];
if isempty(allv), allv = [-1 1]; end
blo = min(allv);  bhi = max(allv);
pad = 0.08*max(bhi-blo,1);  blo = blo-pad;  bhi = bhi+pad;
plotSafe(ax2,tg,dref,'k','LineWidth',2.2, ...
         'DisplayName','$\Phi_2''(\theta)$');
if ~isempty(mp.theta_c)
    plotSafe(ax2,[mp.theta_c mp.theta_c],[blo bhi],':', ...
         'Color',[0.05 0.48 0.29],'LineWidth',1.3, ...
         'HandleVisibility','off');
end
if mp.theta_f_found && ~isempty(mp.theta_f)
    tf = mp.theta_f;  yf = dRefUF(tf,p);
    plotSafe(ax2,[tf tf],[blo bhi],'--','Color',[0.56 0.11 0.42], ...
         'LineWidth',1.5,'HandleVisibility','off');
    plotSafe(ax2,tf,yf,'o','MarkerFaceColor','w', ...
         'MarkerEdgeColor',[0.56 0.11 0.42],'MarkerSize',8, ...
         'LineWidth',2,'HandleVisibility','off');
    text(ax2,tf,yf,sprintf('  $\\theta_f$: tangency $%.4f$',tf), ...
         'Interpreter','latex','FontSize',8.6,'Color',[0.56 0.11 0.42], ...
         'VerticalAlignment','bottom','BackgroundColor','w');
end
set(ax2,'XLim',xl,'YLim',[blo bhi]);
plotSafe(ax2,xl,[0 0],':','Color',[.6 .6 .6],'LineWidth',1.0, ...
     'HandleVisibility','off');
xlabel(ax2,'$\theta$  (rad)','Interpreter','latex');
ylabel(ax2,'$\mathrm{d}\dot\theta^2/\mathrm{d}\theta$  (slope)', ...
       'Interpreter','latex');
set(ax2,'FontSize',9);
if mp.theta_f_found
    bt = ['(b) $\theta_f$: $\mu_s$-branch $=\Phi_2''(\theta)$ ' ...
          '(field tangent to $\Phi_2$)'];
else
    bt = '(b) no tangency found in this parameter set';
end
title(ax2,bt,'Interpreter','latex');
h2 = legend(ax2,'Location','southwest','FontSize',7.8);
set(h2,'Interpreter','latex');

ttl(sprintf(['Slope field $\\frac{\\mathrm{d}\\dot\\theta^2}' ...
             '{\\mathrm{d}\\theta}=-\\left(\\frac{2I_2}{I_1}\\dot\\theta^2' ...
             '+2k_R\\frac{\\theta-\\theta_\\alpha}{I_1}\\right)$, ' ...
             '$\\mu\\in[-\\mu_s,\\mu_s]=[-%.2f,%.2f]$'], p.muS, p.muS));

% 简易色标 (全部用归一化坐标, 与 print 分辨率无关)
cax = axes('Parent',fig,'Position',[0.36 0.030 0.30 0.016]);
hold(cax,'on');
for j = 1:64
    z = (j-0.5)/64;
    patch(cax,[z-1/128 z+1/128 z+1/128 z-1/128],[0 0 1 1], ...
          fieldMuZ(z),'EdgeColor','none');
end
set(cax,'XLim',[0 1],'YLim',[0 1],'YTick',[], ...
    'XTick',[0 0.5 1], ...
    'XTickLabel',{sprintf('%.2f',-p.muS),'0',sprintf('%.2f',p.muS)}, ...
    'FontSize',7.2,'Box','on');
title(cax,['fan colour / grey brightness = $\mu\in[-\mu_s,\mu_s]$ ' ...
      '(blue$\to$purple$\to$red, dark$\to$light; ' ...
      '$\mu_s$ end tangent at $\theta_f$)'], ...
      'Interpreter','latex','FontSize',7.4);
drawTangentTicks(ax1,p,mp);          % 相切短线置于最顶层
savepng(fig, fullfile(outdir,'19_slope_field.png'));
close(fig);
end

% ===================================================================== 图 2-4
function figScan(key,vals,p,outdir,fname,ttlstr)
% 参数变化图: 每个取值画 Phi1/Phi1' 的实虚线分段, 共用一条 Phi2;
% 按需求 scan 图不画斜率场. Phi1 在 [theta0,theta_c] 实线,
% Phi1' 在 [theta_f,theta_+'] 实线, Phi2 在 [theta_c,theta_f] 实线,
% 每条曲线的其余部分一律虚线.
n = numel(vals);
C = palette();
xl = viewX(p);
mp0 = motionParts(p);  t0 = mp0.th;
[au1,au2,~] = tripletCurves(p,mp0,t0,'u');
[aw1,aw2,~] = tripletCurves(p,mp0,t0,'w');
u20 = clipView(t0,au2,xl);  w20 = clipView(t0,aw2,xl);
seg0 = tripletSegs(p,mp0);
c2 = repmat([0.56 0.11 0.42],3,1);

fig = figure('Color','w','Position',[90 50 1150 610]);
ax1 = subplot(1,2,1); hold on; grid on;
ax2 = subplot(1,2,2); hold on; grid on;

drawTriplet(ax1,t0,{[],u20,[]},seg0,c2,{[], '$\Phi_2$', []},1.8);
drawTriplet(ax2,t0,{[],w20,[]},seg0,c2,{[],[],[]},1.8);
ums = cell(1,n);  wms = cell(1,n);  ups = cell(1,n);  wps = cell(1,n);
for j = 1:n
    q = p;  q.(key) = vals(j);
    mq = motionParts(q);
    t = mq.th;
    [cu1,~,cu1p] = tripletCurves(q,mq,t,'u');
    [cw1,~,cw1p] = tripletCurves(q,mq,t,'w');
    us = {clipView(t,cu1,xl), [], clipView(t,cu1p,xl)};
    ws = {clipView(t,cw1,xl), [], clipView(t,cw1p,xl)};
    segs = tripletSegs(q,mq);
    cj = C(mod(j-1,size(C,1))+1,:);
    cc = repmat(cj,3,1);
    switch key
        case 'mu'
            lab = sprintf('$\\mu_m=%.2f,\\ \\theta_{\\mathrm{stop}}=%.3f$', ...
                          vals(j), thetaStop(q));
        case 'F0',   lab = sprintf('$F_0=%.2f$', vals(j));
        case 'th0',  lab = sprintf('$\\theta_0=%.3f$', vals(j));
        case 'w0',   lab = sprintf('$w_0=%.2f$', vals(j));
        otherwise,   lab = sprintf('$%s=%.3f$', key, vals(j));
    end
    drawTriplet(ax1,t,us,segs,cc,{lab,[],[]},1.8);
    drawTriplet(ax2,t,ws,segs,cc,{lab,[],[]},1.8);
    crj = mq.crossings;
    if ~isempty(crj)
        plotSafe(ax1,crj(:,1),crj(:,2),'o','MarkerFaceColor','w', ...
             'MarkerEdgeColor',[0.05 0.48 0.29],'MarkerSize',4.8, ...
             'LineWidth',1.5,'HandleVisibility','off');
    end
    ums{j} = us{1};  wms{j} = ws{1};
    ups{j} = us{3};  wps{j} = ws{3};
end

set(ax1,'XLim',xl,'YLim',ylimMotion(ums,ups,'u'));
set(ax2,'XLim',xl,'YLim',ylimMotion(wms,wps,'w'));
shadeNeg(ax1);
deco(ax1,'$\dot\theta^2$');
deco(ax2,'$\dot\theta$');
marks(ax1,p);  marks(ax2,p);
if ~strcmp(key,'w0')
    % w0 扫描时每条曲线的起点就是各自的 w0^2, 再画固定基线水平线会误导
    plotSafe(ax1,[xl(1) xl(2)],[p.w0^2 p.w0^2],'--','Color',[.45 .45 .45], ...
         'LineWidth',0.9,'HandleVisibility','off');
end
title(ax1,'(a) $\dot\theta^2(\theta)$: solid = active segment, $\circ$: $\Phi_1\cap\Phi_2$', ...
      'Interpreter','latex');
title(ax2,'(b) $\dot\theta(\theta)$ (positive branch only)','Interpreter','latex');
h = legend(ax1,'Location','best','FontSize',7.9);
set(h,'Interpreter','latex');
lowerAxes(fig, 0.850);
if strcmp(key,'w0')
    ttl(ttlstr);
else
    ttl([ttlstr '   [$\dot\theta_{t=0}=' sprintf('%.2f',p.w0) '$]']);
end
savepng(fig, fullfile(outdir,fname));
close(fig);
end

% ===================================================================== 图 5
function figKRI(p,outdir,given)
% kR/I 各扫 5 值, 与 figScan 同一套 Phi1/Phi2/Phi1' 实虚线规则, 不画斜率场.
C = palette();
xl = viewX(p);
keys = {'kR','I'};
syms = {'$k_R$','$I$'};
keep = find(~ismember(keys, given));
if isempty(keep), return; end
keys = keys(keep);  syms = syms(keep);
nr = numel(keys);
mp0 = motionParts(p);  t0 = mp0.th;
[au1,au2,~] = tripletCurves(p,mp0,t0,'u');
[aw1,aw2,~] = tripletCurves(p,mp0,t0,'w');
u20 = clipView(t0,au2,xl);  w20 = clipView(t0,aw2,xl);
seg0 = tripletSegs(p,mp0);
c2 = repmat([0.56 0.11 0.42],3,1);

fig = figure('Color','w','Position',[100 30 1120 400*nr]);
for row = 1:nr
    key = keys{row};  sym = syms{row};
    vals = scanVals(key,p);
    n = numel(vals);
    ths = cell(1,n);  us = cell(1,n);  ws = cell(1,n);
    ups = cell(1,n);  wps = cell(1,n);  mqs = cell(1,n);
    for j = 1:n
        q = p;  q.(key) = vals(j);
        mq = motionParts(q);
        t = mq.th;
        [cu1,~,cu1p] = tripletCurves(q,mq,t,'u');
        [cw1,~,cw1p] = tripletCurves(q,mq,t,'w');
        ths{j} = t;  mqs{j} = mq;
        us{j}  = {clipView(t,cu1,xl), [], clipView(t,cu1p,xl)};
        ws{j}  = {clipView(t,cw1,xl), [], clipView(t,cw1p,xl)};
        ups{j} = us{j}{3};  wps{j} = ws{j}{3};
        us{j}  = us{j}{1};  ws{j} = ws{j}{1};
    end
    for col = 1:2
        a = subplot(nr,2,(row-1)*2+col); hold on; grid on;
        set(a,'XLim',xl);
        if col == 1, series = us;  s2 = u20;  pseries = ups;  kind = 'u';
        else,        series = ws;  s2 = w20;  pseries = wps;  kind = 'w';  end
        drawTriplet(a,t0,{[],s2,[]},seg0,c2,{[], '$\Phi_2$', []},1.7);
        for j = 1:n
            cj = C(mod(j-1,size(C,1))+1,:);
            cc = repmat(cj,3,1);
            lab = sprintf('$%s=%.3f$', strrep(sym,'$',''), vals(j));
            drawTriplet(a,ths{j},{series{j},[],pseries{j}}, ...
                        tripletSegs(p,mqs{j}),cc,{lab,[],[]},1.8);
            if col == 1
                crj = mqs{j}.crossings;
                if ~isempty(crj)
                    plotSafe(a,crj(:,1),crj(:,2),'o', ...
                         'MarkerFaceColor','w', ...
                         'MarkerEdgeColor',[0.05 0.48 0.29], ...
                         'MarkerSize',4.6,'LineWidth',1.4, ...
                         'HandleVisibility','off');
                end
            end
        end
        if col == 1
            set(a,'YLim',ylimMotion(series,pseries,kind));  shadeNeg(a);
            plotSafe(a,[xl(1) xl(2)],[p.w0^2 p.w0^2],'--', ...
                 'Color',[.45 .45 .45],'LineWidth',0.9,'HandleVisibility','off');
            deco(a,'$\dot\theta^2$');
        else
            set(a,'YLim',ylimMotion(series,pseries,kind));
            deco(a,'$\dot\theta$');
        end
        marks(a,p);
        h = legend(a,'Location','southwest','FontSize',7.6);
        set(h,'Interpreter','latex');
        if col == 1, sup = '^2'; else, sup = ''; end
        title(a, sprintf('(%c) %s sweep: $\\dot\\theta%s$', ...
              96+(row-1)*2+col, sym, sup), 'Interpreter','latex');
    end
end
lowerAxes(fig, 0.862);
ttl(['Varying ' strjoin(syms,' and ') '  (view ' viewLabel(p) ...
     ', $\dot\theta_{t=0}=' sprintf('%.3f',p.w0) '$)']);
savepng(fig, fullfile(outdir,'05_kR_I.png'));
close(fig);
end

% ===================================================================== 图 6
function figSummary(p,outdir,given)
keys = {'mu','F0','th0','w0'};
labs = {'$\mu_m$','$F_0$','$\theta_0$','$\dot\theta_{t=0}$'};
keep = find(~ismember(keys, given));
if isempty(keep), return; end
keys = keys(keep);  labs = labs(keep);
n = numel(keys);
if n > 2, nr = 2; nc = 2; elseif n > 1, nr = 1; nc = 2;
else, nr = 1; nc = 1; end
fig = figure('Color','w','Position',[110 30 1120 390*nr]);
for k = 1:n
    key = keys{k};  vals = summaryRange(key,p);
    t0_v = nan(1,numel(vals));  hi_v = t0_v;
    for j = 1:numel(vals)
        q = p;  q.(key) = vals(j);
        [t,uu] = solveTheta(q, [], [], 5000);
        [~,hj] = mainWindow(t,uu,q.th0);
        t0_v(j) = q.th0;  hi_v(j) = hj;
    end
    a = subplot(nr,nc,k); hold on; grid on;
    wid = hi_v - t0_v;
    if all(isfinite([t0_v hi_v]))
        patch(a,[vals fliplr(vals)],[t0_v fliplr(hi_v)],[0.12 0.37 0.82], ...
              'FaceAlpha',0.10,'EdgeColor','none','HandleVisibility','off');
    end
    plotSafe(a,vals,t0_v,'Color',[0.12 0.37 0.82],'LineWidth',2.0, ...
         'DisplayName','$\theta_0$');
    plotSafe(a,vals,hi_v,'Color',[0.84 0.33 0.10],'LineWidth',2.0, ...
         'DisplayName','$\theta_+$');
    plotSafe(a,vals,wid,'--','Color',[0.16 0.62 0.36],'LineWidth',1.6, ...
         'DisplayName','$\theta_+-\theta_0$');
    if strcmp(key,'mu')
        plotSafe(a,vals,pi/2-atan(vals),'--','Color',[.45 .45 .45], ...
             'LineWidth',1.5,'DisplayName','$\theta_{\mathrm{stop}}$');
    end
    yl0 = get(a,'YLim');
    set(a,'YLim',[0 yl0(2)]);
    xe = viewEnd(p);
    plotSafe(a,[vals(1) vals(end)],[xe xe],':','Color',[.45 .45 .45], ...
         'LineWidth',1.2,'HandleVisibility','off');
    yl = get(a,'YLim');
    text(a,vals(end),xe,['$\theta=' viewEndLbl(p) '$ (view end)'], ...
         'Interpreter','latex', ...
         'FontSize',8.0,'HorizontalAlignment','right','VerticalAlignment','bottom', ...
         'Color',[.45 .45 .45],'BackgroundColor','w');
    plotSafe(a,[p.(key) p.(key)],yl,'k:','HandleVisibility','off');
    xlabel(a,labs{k},'Interpreter','latex');
    ylabel(a,'$\theta$  (rad)','Interpreter','latex');
    title(a, sprintf('(%c) varying %s', 96+k, labs{k}), 'Interpreter','latex');
    if strcmp(key,'F0'), loc = 'northwest'; else, loc = 'southwest'; end
    h = legend(a,'Location',loc,'FontSize',7.2);
    set(h,'Interpreter','latex');
end
lowerAxes(fig, 0.870);
ttl(['Summary: stroke $[\theta_0,\theta_+]$ and its width ' ...
     '$\theta_+-\theta_0$ vs. each parameter  (dotted vertical = current value)']);
savepng(fig, fullfile(outdir,'06_summary.png'));
close(fig);
end

% ===================================================================== 图 7
function figDiff(p,outdir,given)
C = palette();
xl = viewX(p);
[th,u] = solveTheta(p);
um = clipView(th,u,xl);
tv = th(:);  uv = um(:);  z = zeros(numel(tv),1);
showV = ~any(strcmp(given,'v0'));
showM = ~any(strcmp(given,'mu'));
extra = {};
if showV, extra{end+1} = 'v0'; end
if showM, extra{end+1} = 'mu'; end
if showV, vlist = scanVals('v0',p); else, vlist = []; end
if showM, mus = [0.55 0.80 1.00 1.30] * p.mu; else, mus = []; end

% 扩展视窗下 csc^2 在 pi 发散: 屏蔽参考解超出 (a) 面板纵轴的段,
% 保证差值纵轴不被拉爆 (默认视窗 ytopA 为空, 行为不变)
ytopA = [];
if extendedView(p)
    yu = ylimU({um});  ytopA = yu(2);
end
d0 = diffCurve(tv,uv,p,ytopA);
dall = d0(:);
dv = cell(1,numel(vlist));
for j = 1:numel(vlist)
    q = p;  q.v0 = vlist(j);
    dv{j} = diffCurve(tv,uv,q,ytopA);
    dall = [dall; dv{j}(:)];
end
dm = cell(1,numel(mus));  tm = cell(1,numel(mus));
for j = 1:numel(mus)
    q = p;  q.mu = mus(j);
    [t2,u2] = solveTheta(q);
    u2v = clipView(t2,u2,xl);
    tm{j} = t2(:);
    dm{j} = diffCurve(t2(:),u2v(:),q,ytopA);
    dall = [dall; dm{j}(:)];
end
fin = dall(isfinite(dall));
if isempty(fin), fin = 0; end
lo_d = min([0; fin]);  hi_d = max([0; fin]);
pad = 0.10*(hi_d-lo_d);
if ~(pad > 0), pad = 0.1; end
yld = [lo_d-pad, hi_d+2.2*pad];

if isempty(extra), nr = 1; else, nr = 2; end
fig = figure('Color','w','Position',[80 25 1150 400*nr]);

% ---------- (a) 两曲线叠加 + 差值填充
a = subplot(nr,2,1); hold on; grid on;
up = uv;  up(~(up >= 0)) = NaN;
set(a,'XLim',xl,'YLim',ylimU({um}));
ylA = get(a,'YLim');
shadeNeg(a);
r = refU(tv,p);  r(~isfinite(r) | r > ylA(2)) = NaN;
fillSafe(a,tv,up,r,[0.56 0.11 0.42],0.18);
plotSafe(a,th,up,'Color',C(1,:),'LineWidth',2.2, ...
     'DisplayName','$u=\dot\theta^2$ (ODE)');
drawRefU(a,p,xl,ylA(2));
cr7 = crossPoints(th,um,p,xl(1),xl(2));
markCross(a,cr7,true,8);
plotSafe(a,p.th0,p.w0^2,'o','Color',C(1,:),'MarkerSize',6, ...
     'HandleVisibility','off');
marks(a,p);
deco(a,'$\dot\theta^2$');
title(a,'(a) overlay at baseline','Interpreter','latex');
lg('south',7.8);
if any(isfinite(r))
    text(a,0.03,0.06,'shaded $=u-u_{\rm ref}$','Units','normalized', ...
         'Interpreter','latex','FontSize',8,'Color',[0.56 0.11 0.42]);
else
    text(a,0.03,0.06,'ref. above frame; $\Delta u$ in the panels below', ...
         'Units','normalized','Interpreter','latex','FontSize',7.6, ...
         'Color',[.45 .45 .45],'BackgroundColor','w');
end

% ---------- (b) 基准差值
b = subplot(nr,2,2); hold on; grid on;
set(b,'XLim',xl,'YLim',yld);
dp = d0;  dp(dp < 0)  = NaN;
dn = d0;  dn(dn >= 0) = NaN;
fillSafe(b,tv,z,dp,[0.16 0.62 0.36],0.25);
fillSafe(b,tv,z,dn,[0.76 0.18 0.18],0.18);
plotSafe(b,[xl(1) xl(2)],[0 0],'k:','LineWidth',1.0,'HandleVisibility','off');
plotSafe(b,th,d0,'Color',C(1,:),'LineWidth',2.1,'HandleVisibility','off');
marks(b,p);
deco(b,'$\Delta u=u-u_{\rm ref}$');
title(b,'(b) $\Delta u(\theta)$ at baseline','Interpreter','latex');
if extendedView(p)
    % 扩展视窗里参考解在 pi 发散, 超出框的段已省略, 右侧因此留白
    text(b,0.35,0.06, ...
         'ref. $\csc^2\theta\to\infty$ at $\pi$: above-frame part omitted', ...
         'Units','normalized','HorizontalAlignment','left', ...
         'VerticalAlignment','bottom','Interpreter','latex','FontSize',7.4, ...
         'Color',[.45 .45 .45],'BackgroundColor','w');
end

% ---------- (c)/(d): 只对未被输入的参数取多个值画多条曲线
for idx = 1:numel(extra)
    a2 = subplot(nr,2,2+idx); hold on; grid on;
    tag = char(98+idx);
    plotSafe(a2,[xl(1) xl(2)],[0 0],'k:','LineWidth',1.0, ...
         'HandleVisibility','off');
    if strcmp(extra{idx},'v0')
        ylc = [yld(1), yld(2)+0.45*(yld(2)-yld(1))];
        set(a2,'XLim',xl,'YLim',ylc);
        for j = 1:numel(vlist)
            plotSafe(a2,th,dv{j},'Color',C(mod(j-1,size(C,1))+1,:), ...
                 'LineWidth',1.9, ...
                 'DisplayName',sprintf('$v_0=%.2f$ m/s',vlist(j)));
        end
        marks(a2,p);
        deco(a2,'$\Delta u$');
        title(a2, sprintf('(%c) $\\Delta u$ vs. $v_0$ (ODE solution fixed)', ...
              tag), 'Interpreter','latex');
    else
        set(a2,'XLim',xl,'YLim',yld);
        for j = 1:numel(mus)
            plotSafe(a2,tm{j},dm{j},'Color',C(mod(j-1,size(C,1))+1,:), ...
                 'LineWidth',1.9, ...
                 'DisplayName',sprintf('$\\mu_m=%.3f$',mus(j)));
        end
        marks(a2,p);
        deco(a2,'$\Delta u$');
        title(a2, sprintf('(%c) $\\Delta u$ vs. $\\mu_m$', tag), ...
              'Interpreter','latex');
    end
    lg('northeast',8);
end

lowerAxes(fig, 0.870);
ttl(sprintf(['Difference on %s:  ' ...
             '$\\Delta u=u-u_{\\rm ref}$, $u=\\dot\\theta^2$ (ODE), ' ...
             '$u_{\\rm ref}=(v_0/l)^2\\csc^2\\theta$     [$v_0=%.4f$ m/s]'], ...
             viewLabel(p), p.v0));
savepng(fig, fullfile(outdir,'07_difference.png'));
close(fig);
end

% ===================================================================== 图 8
function figV0(p,th,u,outdir)
C = palette();
xl = viewX(p);
um = clipView(th,u,xl);
[gmin,vstar,tstar] = gRange(th,u,p,xl);
vlist = scanVals('v0',p);
vlo = max(0.01, 0.80*gmin);
vhi = max(1.15*vstar, 1.05*vlo);
vs = linspace(vlo, vhi, 240);

fig = figure('Color','w','Position',[80 40 1150 560]);

% ---------- (a) 固定坐标轴下的一族参考曲线 + 交点
ax1 = subplot(1,2,1); hold on; grid on;
set(ax1,'XLim',xl,'YLim',ylimU({um}));
shadeNeg(ax1);
plotSafe(ax1,th,um,'Color',C(1,:),'LineWidth',2.3, ...
     'DisplayName','$\dot\theta^2$ (ODE, fixed)');
yl1 = get(ax1,'YLim');
for j = 1:numel(vlist)
    q = p;  q.v0 = vlist(j);
    cj = C(mod(j-1,size(C,1))+1,:);
    drawRefU(ax1,q,xl,yl1(2),cj,sprintf('$v_0=%.2f$ m/s',vlist(j)),1.7);
    crj = crossPoints(th,u,q,xl(1),xl(2));
    if ~isempty(crj)
        markCross(ax1,crj,false,6.0,cj);
    end
end
% 参考解在视窗内的最小值由 max|sin(theta)| 决定; 扩展视窗不含 pi/2,
% 用视窗内 csc^2 下界修正提示阈值 (默认视窗 smax=1, 与原式一致)
smax = 1.0;
if extendedView(p)
    tg = linspace(xl(1), xl(2), 2000);
    smax = max(abs(sin(tg)));
end
thr = p.l*sqrt(yl1(2))*smax;
text(ax1,0.5,0.955,sprintf('$v_0>%.2f$ m/s: ref. curve above frame',thr), ...
     'Units','normalized','HorizontalAlignment','center', ...
     'VerticalAlignment','top','Interpreter','latex','FontSize',7.8, ...
     'Color',[0.56 0.11 0.42],'BackgroundColor','w');
marks(ax1,p);
deco(ax1,'$\dot\theta^2$');
title(ax1,'(a) fixed axes, $\circ$ = intersection (if any)', ...
      'Interpreter','latex');

% ---------- (b) 交点随 v0 的轨迹 (横轴聚焦临界带)
ax2 = subplot(1,2,2); hold on; grid on;
br1 = nan(size(vs));  br2 = nan(size(vs));
for k = 1:numel(vs)
    q = p;  q.v0 = vs(k);
    cp = crossPoints(th,u,q,xl(1),xl(2));
    if size(cp,1) >= 1, br1(k) = cp(1,1);   end
    if size(cp,1) >= 2, br2(k) = cp(end,1); end
end
plotSafe(ax2, vs, br1, 'Color',C(1,:), 'LineWidth',2.1, ...
     'DisplayName','left branch $\theta_{\times,1}$');
plotSafe(ax2, vs, br2, 'Color',[0.84 0.33 0.10], 'LineWidth',2.1, ...
     'DisplayName','right branch $\theta_{\times,2}$');
set(ax2,'XLim',[vlo vhi],'YLim',xl);
yl2 = get(ax2,'YLim');  xlv = get(ax2,'XLim');
plotSafe(ax2,[vstar vstar],yl2,'--','Color',[.45 .45 .45], ...
     'LineWidth',1.2,'HandleVisibility','off');
plotSafe(ax2,[gmin gmin],yl2,':','Color',[.45 .45 .45], ...
     'LineWidth',1.1,'HandleVisibility','off');
plotSafe(ax2,xlv,[tstar tstar],':','Color',[.45 .45 .45], ...
     'LineWidth',1.0,'HandleVisibility','off');
if p.v0 >= vlo && p.v0 <= vhi
    plotSafe(ax2,[p.v0 p.v0],yl2,':k','LineWidth',1.2,'HandleVisibility','off');
end
for j = 1:numel(vlist)
    if vlist(j) < vlo || vlist(j) > vhi, continue; end
    q = p;  q.v0 = vlist(j);
    cp = crossPoints(th,u,q,xl(1),xl(2));
    if ~isempty(cp)
        plotSafe(ax2, vlist(j)*ones(size(cp,1),1), cp(:,1), 'o', ...
             'MarkerFaceColor','w', ...
             'MarkerEdgeColor',C(mod(j-1,size(C,1))+1,:), ...
             'MarkerSize',5.5,'LineWidth',1.6,'HandleVisibility','off');
    end
end
text(ax2,0.02,0.97,'intersection only for $v_0\in[g_{\min},v_0^*]$', ...
     'Units','normalized','HorizontalAlignment','left','VerticalAlignment','top', ...
     'Interpreter','latex','FontSize',8.0,'Color',[.45 .45 .45], ...
     'BackgroundColor','w');
text(ax2,vstar,tstar,sprintf('  $v_0^*=%.3f$',vstar), ...
     'Interpreter','latex','FontSize',8.0,'Color',[.45 .45 .45], ...
     'VerticalAlignment','bottom');
if p.v0 < vlo || p.v0 > vhi
    text(ax2,0.02,0.03,sprintf('current $v_0=%.2f$ m/s: right of view',p.v0), ...
         'Units','normalized','HorizontalAlignment','left', ...
         'VerticalAlignment','bottom','Interpreter','latex','FontSize',8.0, ...
         'Color','k','BackgroundColor','w');
end
xlabel(ax2,'$v_0$  (m/s)','Interpreter','latex');
ylabel(ax2,'$\theta_\times$  (rad)','Interpreter','latex');
set(ax2,'FontSize',9);
title(ax2,'(b) intersection locus vs. $v_0$ (view-limited)','Interpreter','latex');

lowerAxes(fig, 0.860);
% 图例在 lowerAxes 之后设置 (位置不再被 lowerAxes 重置)
h2 = legend(ax2,'Location','southeast','FontSize',8.2);
set(h2,'Interpreter','latex');
h1 = legend(ax1,'Orientation','horizontal','FontSize',8.2);
set(h1,'Interpreter','latex','Position',[0.10 0.014 0.80 0.055]);
ttl(sprintf(['Chalk speed $v_0$ as a free parameter  ' ...
             '(view-limited $v_0^*=%.4f$ m/s at $\\theta^*=%.3f$; ' ...
             '$g_{\\min}=%.4f$ m/s);  $\\dot\\theta_{t=0}=%.2f$'], ...
            vstar, tstar, gmin, p.w0));
savepng(fig, fullfile(outdir,'08_v0.png'));
close(fig);
end

% ===================================================================== 图 9
function figNegative(p,th,u,w,outdir)
% showNeg=true 时才生成: 完整物理窗口下的 +/- sqrt(u) 闭合轨道
C = palette();
[lo,hi] = mainWindow(th,u,p.th0);
wm = clipArr(th,w,lo,hi);
mx = max(wm(isfinite(wm)));
if ~(mx > 0), mx = 1; end
ymx = 1.18*mx;

fig = figure('Color','w','Position',[120 60 900 580]);
a = axes('Parent',fig); hold on; grid on;
set(a,'Layer','top');
plotSafe(a,th,wm,'Color',C(1,:),'LineWidth',2.3, ...
     'DisplayName','$+\sqrt{\dot\theta^2}$');
plotSafe(a,th,-wm,'--','Color',C(1,:),'LineWidth',2.3, ...
     'DisplayName','$-\sqrt{\dot\theta^2}$');
xlf = [lo-0.25 hi+0.25];
set(a,'XLim',xlf,'YLim',[-ymx ymx]);
plotSafe(a,xlf,[0 0],'k:','HandleVisibility','off');
plotSafe(a,[lo hi],[0 0],'o','Color',C(1,:),'MarkerSize',5.5, ...
     'HandleVisibility','off');
plotSafe(a,[p.th0 p.th0],[p.w0 -p.w0],'o','Color',C(1,:), ...
     'MarkerSize',7,'HandleVisibility','off');
plotSafe(a,[p.th0 p.th0],[-ymx ymx],'k--','HandleVisibility','off');
xe = viewEnd(p);  ts = thetaStop(p);
xeIn = (xe >= xlf(1) && xe <= xlf(2));
tsIn = (ts >= xlf(1) && ts <= xlf(2));
if xeIn
    plotSafe(a,[xe xe],[-ymx ymx],':','Color',[.45 .45 .45], ...
         'HandleVisibility','off');
end
if tsIn
    plotSafe(a,[ts ts],[-ymx ymx],'--', ...
         'Color',[.45 .45 .45],'HandleVisibility','off');
end
text(a,p.th0+0.02,0.93*ymx,'$\theta_0$','Interpreter','latex', ...
     'FontSize',9);
if xeIn
    text(a,xe+0.02,0.86*ymx,['$' viewEndLbl(p) '$'],'Interpreter','latex', ...
         'FontSize',9,'Color',[.35 .35 .35]);
end
if tsIn
    text(a,ts+0.02,0.79*ymx,'$\theta_{\mathrm{stop}}$', ...
         'Interpreter','latex','FontSize',9,'Color',[.35 .35 .35]);
end
xlabel(a,'$\theta$  (rad)','Interpreter','latex');
ylabel(a,'$\dot\theta$','Interpreter','latex');
title(a,'$\dot\theta(\theta_\pm)=0$;  $\dot\theta(\theta_0)=\pm w_0$', ...
      'Interpreter','latex');
h = legend(a,'Location','northeast','FontSize',9.5);
set(h,'Interpreter','latex');
lowerAxes(fig, 0.845);
ttl('Dedicated figure: negative branch / closed orbit  (full physical window $[\theta_-,\theta_+]$)');
savepng(fig, fullfile(outdir,'09_negative.png'));
close(fig);
end

% ===================================================================== 工具
function plotSafe(ax,x,y,varargin)
%PLOTSAFE  Only create a line object when at least two finite vertices exist.
x = x(:);  y = y(:);
if isempty(x) || isempty(y), return; end
if numel(x) == 1 && numel(y) == 1
    x = [x; x];  y = [y; y];
end
if numel(x) ~= numel(y), return; end
g = isfinite(x) & isfinite(y);
if sum(g) < 2, return; end
plot(ax,x,y,varargin{:});
end

function fillSafe(ax,x,y1,y2,col,alpha)
% 逐段填充 y1..y2, 跳过含 NaN 的段 (避免 print 的顶点数报错)
x = x(:);  y1 = y1(:);  y2 = y2(:);
if numel(x) ~= numel(y1) || numel(x) ~= numel(y2), return; end
ok = isfinite(x) & isfinite(y1) & isfinite(y2);
d = diff([false; ok; false]);
s = find(d == 1);  e = find(d == -1) - 1;
for k = 1:numel(s)
    idx = s(k):e(k);
    if numel(idx) < 2, continue; end
    patch(ax,[x(idx); flipud(x(idx))],[y1(idx); flipud(y2(idx))],col, ...
          'FaceAlpha',alpha,'EdgeColor','none','HandleVisibility','off');
end
end

function savepng(fig, filename)
try
    print(fig,'-dpng','-r150','-opengl',filename);
catch
    try
        print(fig,'-dpng','-r150','-painters',filename);
    catch ME
        warning('theta_sweep:print', 'PNG export failed: %s', ME.message);
        rethrow(ME);
    end
end
end

function lowerAxes(fig, topFrac)
%LOWERAXES  Push every axes' top edge below topFrac (avoid title/annotation
%  overlap).  Legends are left untouched: callers set their own locations.
axs = findobj(fig,'Type','axes');
for k = 1:numel(axs)
    ax = axs(k);
    p = get(ax,'Position');
    top = p(2) + p(4);
    if top > topFrac
        p(4) = max(0.10, p(4) - (top - topFrac));
        set(ax,'Position',p);
    end
end
end
