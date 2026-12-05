## 2.4.3 共速
……

同样地，我们可以写出和2.4.1相同的 $\dot{\theta}^2$ 关于 $\theta$ 的表达式 $\Phi _2(\theta)$:
$$
\dot{\theta}^2 = \Phi _2 (\theta) = \frac{{v_0}^2}{l^2}\csc^2\theta
$$
与2.4.2中的表达式
$$
\dot{\theta}^2 = \Phi_1(\theta) = \frac{2k_R}{K(\theta)}\left (-\int_{\theta_0}^{\theta}\frac{K(\beta)}{I_1(\beta)}(\beta-\theta_\alpha(\beta))\mathrm{d}\beta+C\right)
$$
一同作图作出，其在初始角 $\theta_0$ 右侧的第一交点 $\theta _c$ 即为动静转换点。

## 2.4.4 滑脱

由于静摩擦存在最大值 $\max\limits_{static} \{ F_\tau \} = \mu _s F_n$ ，其中 $\mu _s$ 为（最大）静摩擦系数，由共速的运动方程解出的 $F_\tau$ 大于此值时滑脱，重新变回动摩擦，即：
$$
\begin{align}
    F_\tau -\max\limits_{static} \{ F_\tau \} &=  \frac{1}{ l \sin\theta}\left[-\left(\frac{I}{l^2}+m\right){v_0}^2 \csc^2 \theta \cot \theta + F_0 l \sin \theta + k_R (\theta - \theta_0) \right] - \mu _s F_n \nonumber \\
    &= \frac{1}{ l \sin\theta}\left\{ \left[m - \left(\frac{I}{l^2}+m\right) \cot\theta \right]{v_0}^2 \csc^2 \theta + F_0 l (\cos\theta - \sin\theta) + k_R(\theta - \theta_0) \right\}
    = 0 \nonumber
\end{align}
$$
在 $\left(\theta, {\dot{\theta}}^2\right)$ 图上，则是用最大静摩擦由2.4.2中微分方程解出的斜率与该点由2.4.3解出的斜率相同时。之后静摩擦骤降为动摩擦，发生快速滑脱。

最终腾空处 $F_n = 0$处。此处暂不详述。

## 2.4.5 “自由”飞翔

飞翔阶段由于不再接触，只需考虑回复力矩 $R$ 及转动阻尼 $\eta$ 共同作用的阻尼振动和由 $F_y$ 主导的下落即可。这两个运动相互独立，如果利用 $F_y \approx F_0$ 即 $F_y$ 为恒力的简化，可分别按含阻尼项的振动方程和自由落体方程来处理。反过来，也可从观察到的振动周期和自由落体时间，结合可以直接测得的 $m, l, I$ 等参数反推等效 $k_R$ 和 $F_0$。一份不严谨的反推得出 $\frac{k_R}{I} \approx 10000 s^{-2}$ ， $F_0 \approx 0.25N$ ，其中 $F_0$ 与粉笔重力数量级相同，比较符合预期。最终还可算出terminal speed并作为冲量代入计算角冲量，并由之得到初始角速度。

具体计算暂不详述。