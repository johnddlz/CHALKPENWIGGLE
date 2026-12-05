## Differential Equations of Motion
$$
\begin{align}
m\ddot{x_c} &= F_x - F_\tau \\
m\ddot{y_c} &= - F_y + F_n \\
I\ddot{\theta} &= F_\tau l \sin{\theta} - F_n l \cos{\theta} - R

\end{align}
$$


## 简化
***简化 1***: $F_y = F_0 = const.$

***简化 2***: $R \propto \theta - {\theta}_0,~{\theta_0}为其初始角,~记R = k_R (\theta - {\theta}_0)$

## Constraints
***Constraint 0*** : $y_p \ge 0$

***Constraint A*** : $x_c \equiv 0$ 

***Constraint B*** : $R \equiv 0, \boldsymbol{F} \cdot \boldsymbol{\hat{l}} = const.$

## Phases
***Phase 1: 笔板接触，获得转动动能并转化为弹性势能*** 
**(1)** (接触（可能有碰撞），加速): $\dot{x_p} > -v_0,~ y_p = 0,\dot{y_p}\big|_{t=0}\le0$

**(2)** (共速): $\dot{x_p} = -v_0,~ y_p = 0$


***Phase 2: 势能释放并回落*** 
**(1)** (on the air): $\ddot{x_p} > 0,~ y_p\ge0$

**(2)** (landing or collision): $y_p \to 0$
# Qualitative Description of the Motion
## *Phase 1*
*第一阶段里，粉笔受黑板的拖曳而转动，$\theta\Uparrow$，转动动能部分转化为竖直和转动方向上的弹性势能，直至所要求的转动角速度 $\dot{\theta}$ 过大使得平衡破裂，进入第二阶段。*
### 1.1 接触并加速
在第一阶段第1部分，粉笔（以一定的竖直初速度 $\dot{y_p}\big|_{t=0}$ ）接触相对其水平（匀速）运动的黑板面），受接触合力（矩）的作用经过一段时间笔端与黑板共速。

从受力分析的角度，若要使得其能沿黑板方向（ $\theta$ 增大的方向）加速，其接触力矩 $\tau$ 与回复力矩 $R$ 之和 $R+\tau$ 必须大于0。而接触力矩，由其式 $F_\tau l (\mu_m\sin{\theta}- \cos{\theta})$ 可知，仅当 $\theta$ 大于自锁角 $\theta_{stop} = \frac{\pi}{2}-\arctan(\mu_m)$ 时其能提供正向的回复力矩，因而接触角 $\theta_0$ 必须大于 $\theta_{stop}$ 。这是粉笔能弹起来的角度下界。

回复力矩 $R$ 与偏转角 $\Delta\theta$ 成正比，由于偏转角不大而尚未累积；而（在合适的接触角下）接触力矩$\tau$正比于接触压力 $F_\tau$ 若其初始时刻（接触瞬间）竖直初速度 $\dot{y_p}$ 小于零，其接触时的冲量为手✋️与粉笔的动量差之和，会在接触时产生较大的反冲力，使得这段时间接触力矩 $\tau$ 远大于回复力矩 $R$ ，粉笔在很短的时间内就达到与黑板共速。由于其发生时间相对整个运动周期来说较为短暂，因而产生的笔端 $P$ 的水平位移 $\Delta x_p$ 在黑板水平速度不太大的情况下可以忽略，我们将其总效果视为粉笔有一个一个由冲量矩 $J\le\Delta p\cdot l (\mu \sin\theta-\cos\theta)$ 产生的初始转动角速度 $\dot{\theta}\big|_{t=0}$（注：由于动摩擦到静摩擦转换的原因， $\dot{\theta}\big|_{t=0}$ 小于等于共速角速度 $\dot{\theta}_c$ ）。但另一方面，如果接触力矩 $\tau$ 较小，其可能无法在回复力矩 $R$ 足以与其抗衡前达到与黑板共速，使得共速部分被跳过，由于转动使得接触压力减小乃至接触面分离，力矩平衡破裂，直接进入第二阶段。

### 1.2 共速

在第一阶段第2部分，粉笔笔端与黑板共速，形成一段时间较为稳定的运动模式。但由于 $\theta$ 的增大，回复力矩 $R$ 增加，使得所需的静摩擦力越来越大，如在合适的参数下，最终会超过静摩擦系数 $\mu _s$ 和下压力 $F_n$ 所能提供的最大水平摩擦力 ${F_\tau}_{max} = \mu _s F_n$ ，使得粉笔不再能保持共速而滑脱，反过来短暂进入1.1的运动模式。如果参数合适，粉笔会由于向上转动脱离黑板面，进入第二阶段。

# Analysis on Constraint A
## *Phase 1: $y_p = 0$ (Drawing The BOW)* 
### *Phase 1.1* :  $\dot{x_p} > -v_0,~ y_p = 0$

***Constraint 0***: $y_p \ge 0 \to y_p \equiv 0$

So we have: 
$$
\begin{align*}
y_c &= l \sin \theta\\
\dot{y_c} &= l\cos\theta\cdot\dot{\theta}\\
\ddot{y_c} &= -l\cdot(\sin\theta\cdot\dot{\theta}^2-\cos\theta\cdot\ddot{\theta}) 
\end{align*}
$$
Take into equation (2) and (3), we have:
$$
\begin{align}
    -ml\cdot(\sin\theta\cdot\dot{\theta}^2-\cos\theta\cdot\ddot{\theta}) &= - F_y + F_n \\
    I\ddot{\theta} &= F_\tau l \sin{\theta} - F_n l \cos{\theta} - R
\end{align}
$$
Because the relative velocity $\Delta v = v_p-(-v_0)$ between the contact surfaces is not 0, from using *the Coulomb Friction Model* we have for $F_\tau$:
$$
F_\tau = {\mu}_mF_n
$$
where ${\mu}_m$ is the coefficient of friction for the surfaces.
Thus we can deduce from the identity of $F_n$ in both equations that:
$$
\begin{align*}
    F_n &= -ml\cdot(\sin\theta\cdot\dot{\theta}^2-\cos\theta\cdot\ddot{\theta}) + F_y \\
    F_n &= \frac{I\ddot{\theta} + R}{l ({\mu}_m \sin\theta - \cos{\theta})}
\end{align*}
$$
So we can deduce the motion DE for this phase:
$$
\begin{align}
    I\ddot{\theta}=({\mu}_m \sin \theta -\cos \theta )\left[ F_0+ml(-\sin \theta\cdot \dot{\theta }^2 + \cos \theta \cdot  \ddot{\theta }) \right]l-k_R(\theta-{\theta}_0) 
\end{align}
$$
To simplify the expression, we denote:
$$
r_{\mu} \coloneqq {\mu}_m \sin\theta - \cos \theta
$$
then the equation becomes:
$$
\begin{align}
(I - r_{\mu} m l^2 \cos \theta )\ddot{\theta} + r_{\mu } m l^2 \sin \theta \cdot \dot{\theta }^2 -r_{\mu }F_0 l + k_R (\theta -{\theta }_0) =0 
\end{align}
$$
If we further denote:
$$
\begin{align*}
    I_1 &\coloneqq I - r_{\mu} m l^2 \cos \theta \\
I_2 &\coloneqq r_{\mu } m l^2 \sin \theta\\
\theta_\alpha &\coloneqq \frac{r_{\mu }F_0 l}{k_R} + {\theta }_0\\
\end{align*}
$$
The equation shall be:
$$
\begin{align}
    I_1 \ddot{ \theta} +I_2\dot{\theta }^2+k_R(\theta -\theta _\alpha)=0  
\end{align}
$$
By substituting $\ddot{\theta} = \frac{1}{2}\frac{\mathrm{d} (\dot{\theta}^2)}{\mathrm{d} \theta}$, the equation becomes a linear ODE:
$$
\begin{align}
\frac{\mathrm{d} (\dot{\theta}^2)}{\mathrm{d} \theta }  +\frac{2I_2}{I_1} \dot{\theta }^2+2k_R\frac{\theta -\theta _\alpha}{I_1}=0
\end{align}
$$
So the general solution would be:
$$
\begin{align}
    \dot{\theta}^2 = \frac{2k_R}{K(\theta)}\left (-\int_{\theta_0}^{\theta}\frac{K(\beta)}{I_1(\beta)}(\beta-\theta_\alpha(\beta))\mathrm{d}\beta+C\right) 
\end{align}
$$
where $K(\theta) = \mathrm{e}^{\int_{\theta_0}^{\theta}\frac{2I_2(\gamma)}{I_1(\gamma)}\mathrm{d}\gamma}$, and C is a constant determined by initial conditions($\theta_0$ and $\dot{y_p}\big|_{t=0}$). The expressions of the functions are listed below.
$$
\begin{align*}
    I_1 &\coloneqq I - r_{\mu} m l^2 \cos \theta \\
I_2 &\coloneqq r_{\mu } m l^2 \sin \theta\\
\theta_\alpha &\coloneqq \frac{r_{\mu }F_0 l}{k_R} + {\theta }_0\\
r_{\mu} &\coloneqq {\mu}_m \sin\theta - \cos \theta
\end{align*}
$$
To analyze its pattern of motion, we need to see 2 turning points: 
1. $\theta _c$: Sliding $\to$ Sticking
2. $\theta _f$: Sticking (back)$\to$ Sliding
   
For the first one, we just need to plot $\dot{\theta}^2$ as a function of $\theta$ in Phase 1.2, and compare where the two curves intersect.
As for the second, it would happen when $F_\tau\left(\theta\right)$ against $\theta$ and find where it exceeds maximum friction allowed:

Both above considerations would be proceeded after we deduce the equations of motion and mechanics of Phase 1.2.

#### *Note*: 
We might want to ensure that the stress $F_n$ is not to be reduced to zero, so that the surfaces would not lose contact because of the discontinuity of $F_n$.
In Phase 1.1, the expression for $F_n$ is:
$$
    F_n = \frac{I\ddot{\theta}-k_R(\theta-\theta_0)}{l(\mu_m \sin\theta - \cos\theta)}
$$
Since $\theta$ is considered to increase from its initial value $\theta_0$, the only part we need to calculate is the part above the fraction bar, namely $I\ddot{\theta}-k_R(\theta-\theta_0)$.
The upper part becomes zero when:
$$
    \frac{\mathrm{d}(\dot{\theta }^2 )}{\mathrm{d}\theta } + \frac{2k_R}{I}(\theta -\theta _0) = 0
$$
Let $f_1(\theta) = \frac{\mathrm{d}(\dot{\theta }^2 )}{\mathrm{d}\theta } + \frac{2k_R}{I}(\theta -\theta _0)$, and using the expression we derived for $\dot{\theta}$, we can plot a graph for $f_1(\theta)$:

### *Phase 1.2* :  $\dot{x_p} = -v_0,~ y_p = 0$

We can have directly from the condition of sticking $\dot{x_p} = -v_0$ and geometrical conditions $x_p = l\cos\theta$ (given by Constraint A) that:
$$
\begin{align}
    \dot{\theta} = \frac{v_0}{l}\frac{1}{\sin\theta}
\end{align}
$$
Its solution is:
$$
\begin{align}
    \cos\theta = \cos\theta _c - \frac{v_0}{l}(t-t_c)
\end{align}
$$
or
$$
\begin{align}
    \theta = \arccos\left(\cos\theta _c - \frac{v_0}{l}(t-t_c)\right)
\end{align}
$$
where $\theta_c$ and $t_c$ are the initial angle and time of Phase 1.2, namely where sliding motion switches to sticking motion.
![a plot of $\theta_c$](<Interactive theta_c.png>)

Our new equation for $\dot{\theta}^2$ is:
$$
\dot{\theta}^2=\frac{{v_0}^2}{l^2}\csc^2\theta
$$

Now we can put the two curves together and see their intersection. Phase 1.1 would transform to Phase 1.2 at the point.
*[figures and follow-on analysis to be added]*

### *The Breakdown Point for Phase 1*

The breakdown of sustained touch is caused by the breakdown of friction, or *the Stick-slip Phenomenon*. To explain it in detail, it involves the difference between the maximum static friction and sliding friction under the same load. Writing in friction coefficients, it's
$$
    \mu _s - \mu _m = \Delta \mu>0
$$
![alt text](Static_kinetic_friction_vs_time-1.png)
as shown in the graph.

So when the driving force gradually increases, and the pressing force remains unchanged, at the point where it's slightly above $\max\limits_{static} \{ F_\tau \} = \mu _s F_n$, the acceleration of the object would experience a sudden increase, and the object would quickly get into motion.

In our case, the recover torque $R$ works as the driving 'force'. Though we also need to consider the increase of $F_n$ in the process, it turns out that with appropriate parameters, the resulting drequired friction would exceed the limit of static friction and phase transition would happen: the mode of motion would turn back from Phase 1.2 to Phase 1.1, but with different initial values, especially a $\dot{\theta}_{t=t_f}$ that might exceed the limit of positive sliding(i.e. sliding that accelerates against velocity difference). In such cases, the contact would be lost due to the quick accleration of swinging back. We would first try to write out the expression for $F_\tau$ below and discuss under what conditions it can experience a breakdown. Then, analysis of the once again Phase 1.1 would follow up.

We can have from *Eq.2* (the equation for $y_c$) and *Eq.3* (the equation for $\theta$) that

$$
\begin{align}
    F_n &= m\ddot{y_c} + F_0\\
    F_{\tau} l \sin \theta &= I \ddot{\theta} + F_n l \cos \theta + R
\end{align}
$$

Taking in Eq.14 into Eq.15, we have:

$$
\begin{align}
    F_{\tau} l \sin \theta &= I \ddot{\theta} + (m\ddot{y_c} + F_0) l \cos \theta + R
\end{align}
$$

By geometrical conditions in Phase 1.2, we can deduce for $\ddot{\theta}$ and $\ddot{y_c}$ that

$$
\begin{align}
    \ddot{\theta} &= \left(\frac{\mathrm{d}\theta}{\mathrm{d}t}\frac{\mathrm{d}}{\mathrm{d}\theta}\right)^2 \theta \nonumber \\
    &=\frac{{v_0}^2}{l^2} \csc^2 \theta \cot \theta
\end{align}
$$
and
$$
\begin{align}
    \ddot{y_c} &= \frac{\mathrm{d}^2}{\mathrm{d}t^2} (l \sin \theta) \nonumber \\
    &= -\frac{{v_0}^2}{l} \csc^3 \theta
\end{align}
$$

Now let's deduce the expression for $F_\tau$ in Phase 1.2. Merge Eq.14 into Eq.15, we can have:

$$
\begin{align}
    F_\tau = \frac{1}{ l \sin\theta}\left[-\left(\frac{I}{l^2}+m\right){v_0}^2 \csc^2 \theta \cot \theta + F_0 l \sin \theta + k_R (\theta - \theta_0) \right]
\end{align}
$$

Now we need the difference between $F_{\tau}$ deduced from motion(the needed $F_\tau$) and the maximum $F_{\tau}$ given by static friction coefficient $\mu _m$ and the pressing force $F_n$:

$$
\begin{align}
    F_\tau -\max\limits_{static} \{ F_\tau \} &=  \frac{1}{ l \sin\theta}\left[-\left(\frac{I}{l^2}+m\right){v_0}^2 \csc^2 \theta \cot \theta + F_0 l \sin \theta + k_R (\theta - \theta_0) \right] - \mu _s F_n \nonumber \\
    &= \frac{1}{ l \sin\theta}\left\{ \left[m - \left(\frac{I}{l^2}+m\right) \cot\theta \right]{v_0}^2 \csc^2 \theta + F_0 l (\cos\theta - \sin\theta) + k_R(\theta - \theta_0) \right\}
\end{align}
$$