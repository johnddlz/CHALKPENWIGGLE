## Basic parameters for motion
1. $m ~\&~l$: $m_{HAGOROMO}=12.01~g=1.201\cdot 10^{-2}~kg, l_{HAGOROMO}\approx7~cm = 7\cdot 10^{-2} ~m$
2. $I = \frac{1}{3} m l^2 = 1.96163 \cdot 10^{-5}~kg\cdot m^{-2}$
3. $k_R$(can be treated together with $I$)
4. $F_0$: 
$$
\frac{1}{2}\frac{F}{m}{\Delta t}^2 = h\\
F = 2\frac{mh}{{\Delta t}^2}
$$
taking in
$$
\begin{align*}
    \Delta t &\approx 19 frames\\
    &= 19 \cdot \frac{1}{240}s\\
    &= 0.079s
\end{align*}
$$
and
$$
\begin{align*}
    m&=12.01g\\
    &=1.201 \cdot 10^{-2} kg\\
    h &\approx 6.125cm\\
    &=6.125 \cdot 10^{-2} m
\end{align*}
$$
we can estimate $F$ as about
$$
\begin{align*}
    F &= 2\frac{1.201\cdot 10^{-2}kg \cdot 6.125 \cdot 10^{-2}m}{(0.079s)^2}\\
    &= 0.23564 N
\end{align*}
$$
Or we might guess that $F$ should hav the same 

5.   $\mu_m \approx 0.4$, acquired through searching
6. $\theta_0$
### Combinations and Ratios
1. $\frac{k_R}{I}$ or $\frac{k_R}{I_1}$:

    acquired through measuring the period of oscilliations.
    $$
    \begin{align}
        T &\approx 20 frames\\
        &=20 \cdot\frac{1}{240}s\\
        &=\frac{1}{12}s\\
        &=0.083 s
    \end{align}
    $$
    The simplified motion equation:
    $$
    \begin{align}
        I\ddot{\theta} + k_R (\theta - \theta_0) = 0
    \end{align}
    $$
    So
    $$
    \begin{align}
        T &= 2\pi\sqrt{\frac{I}{k_R}}\\
        \frac{k_R}{I} &= \frac{4 {\pi} ^2}{T^2}\\
        &\approx \frac{4{\pi}^2}{6.94\cdot10^{-3}s^{2}}\\
        &= 5694.89 ~s^{-2}
    \end{align}
    $$
    
2. $r_{\mu} = \mu _m \sin\theta - \cos\theta$

    If the angle doesn't exceed $\frac{\pi}{2}$, 
    $$
        r_{\mu} \in (0, \mu _m)
    $$
    and if we use the approximation that $\mu _m \approx 0.4$
    $$
        r_{\mu} \in (0, 0.4)
    $$
