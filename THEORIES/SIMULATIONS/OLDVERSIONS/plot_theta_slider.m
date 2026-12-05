%% =============================================================
%  plot_theta_slider.m  (optional, interactive version)
%  Drag the slider to sweep theta_c over [pi/4, pi/2] and watch
%  theta(t) = arccos( cos(theta_c) - (v0/l)*(t - t_c) ) in real time.
%
%  Run:  plot_theta_slider
% =============================================================
function plot_theta_slider

l  = 1.0;      % length   [m]
v0 = 0.5;      % velocity [m/s]
tc = 0.0;      % reference time [s]
k  = v0 / l;

f = figure('Color', 'w', 'Name', 'Interactive theta_c', ...
           'NumberTitle', 'off', 'Position', [200 200 760 500]);
ax = axes('Parent', f, 'Position', [0.10 0.22 0.86 0.72]);

sld = uicontrol('Parent', f, 'Style', 'slider', 'Units', 'normalized', ...
                'Position', [0.12 0.07 0.62 0.05], ...
                'Min', pi/4, 'Max', pi/2, 'Value', pi/3, ...
                'Callback', @(src, evt) draw(src, ax, k, tc));
uicontrol('Parent', f, 'Style', 'text', 'Units', 'normalized', ...
          'Position', [0.12 0.13 0.76 0.05], ...
          'String', 'Drag slider: theta_c in [pi/4, pi/2]', ...
          'HorizontalAlignment', 'left', 'BackgroundColor', 'w');

draw(sld, ax, k, tc);      % first plot

    function draw(src, ax, k, tc)
        thc = get(src, 'Value');
        a = tc + (cos(thc) - 1)/k;          % theta = 0
        b = tc + (cos(thc) + 1)/k;          % theta = pi
        t = linspace(a, b, 1500);
        u = min(max(cos(thc) - k*(t - tc), -1), 1);
        u(1) = 1;  u(end) = -1;
        th = acos(u);

        plot(ax, t, th/pi, 'b-', 'LineWidth', 2); hold(ax, 'on');
        plot(ax, tc, thc/pi, 'ro', 'MarkerFaceColor', 'r', 'MarkerSize', 8);
        plot(ax, [a b], [0 1], 'bs', 'MarkerFaceColor', 'b', ...
             'LineStyle', 'none');
        plot(ax, [a a], [-0.05 1.05], 'k--');
        plot(ax, [b b], [-0.05 1.05], 'k--');
        hold(ax, 'off');

        grid(ax, 'on'); box(ax, 'on');
        ylim(ax, [-0.05 1.05]);
        xlim(ax, [tc - 2.2/k, tc + 2.2/k]);   % fixed frame for easy comparison
        set(ax, 'YTick', 0:0.25:1, ...
                'YTickLabel', {'0', '\pi/4', '\pi/2', '3\pi/4', '\pi'});
        xlabel(ax, 't  /  s'); ylabel(ax, '\theta  /  \pi');
        title(ax, sprintf(['\\theta_c = %.3f\\pi = %.1f^\\circ    ' ...
                           't_0 = %.2f s,  t_1 = %.2f s,  t_1-t_0 = %.2f s'], ...
                          thc/pi, thc*180/pi, a, b, b-a));
    end
end
