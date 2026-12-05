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

**(1')** (滑脱): $\dot{x_p} > -v_0,~ y_p = 0,\dot{y_p}\big|_{t=0} = 0 \to \dot{y_p}\big|_{t=0} > 0$

***Phase 2: 势能释放并回落*** 
**(1)** (on the air): $\ddot{x_p} > 0,~ y_p>0$

**(2)** (landing or collision): $y_p \to 0$

# Qualitative Description of the Motion

## *Phase 1*

*第一阶段里，粉笔受黑板的拖曳而转动，$\theta\Uparrow$，由动 $\to$ 静摩擦驱动，转动动能部分转化为竖直和转动方向上的弹性势能。由于回复力矩 $R$ 随 $\theta \Uparrow$ 而 $\Uparrow$ ，在临界角处，静摩擦力矩无法抗衡回复力矩而使得静$\to$动摩擦。由于对于粉笔和黑板静摩擦 $\mu _s$ 和动摩擦系数 $\mu _m$ 间存在较大差值，回复力矩$R$对粉笔产生的反向角加速度作用显著，粉笔迅速滑脱取消解除，进入第二阶段。*

### 1.1 接触并加速

在第一阶段第1部分，粉笔（以一定的竖直初速度 $\dot{y_p}\big|_{t=0}$ ）接触相对其水平（匀速）运动的黑板面），受接触合力（矩）的作用经过一段时间笔端与黑板共速。

从受力分析的角度，粉笔受到几个作用力（为方便考虑，认为手作用在质心，真实情况则在回复力矩和下压力中加入重力项即可）：✋️给予：1. 回复力矩 $R$ 2. 下压力 $F_y$ 3. 水平力 $F_x$ 。黑板给予：1. 接触压力 $F_n$ 2. 切向接触力 $F_{\tau}$ ，在我们的例子中可视为摩擦力。我们采用文献中的受力分析图：
![alt text](DSCC2018-8906.jpg)
刚接触时，由于存在粉笔下端与黑板板面存在速度差， $F_{\tau}$ 为动摩擦，可写为 $F_{\tau} = \mu _m F_n$。若要使得其能沿黑板方向（ $\theta$ 增大的方向）加速，其接触力矩 $\tau$ 与回复力矩 $R$ 之和 $R+\tau$ 必须大于0。而接触力矩，由其式 $F_\tau l (\mu_m\sin{\theta}- \cos{\theta})$ 可知，仅当 $\theta$ 大于自锁角 $\theta_{stop} = \frac{\pi}{2}-\arctan(\mu_m)$ 时其能提供正向的回复力矩，因而接触角 $\theta_0$ 必须大于 $\theta_{stop}$ 。这是粉笔能弹起来的角度下界。

回复力矩 $R$ 与偏转角 $\Delta\theta$ 成正比，由于偏转角不大而尚未累积；而（在合适的接触角下）接触力矩$\tau$正比于接触压力 $F_\tau$ 若其初始时刻（接触瞬间）竖直初速度 $\dot{y_p}$ 小于零，其接触时的冲量为手✋️与粉笔的动量差之和，会在接触时产生较大的反冲力，使得这段时间接触力矩 $\tau$ 远大于回复力矩 $R$ ，粉笔在很短的时间内就达到与黑板共速。由于其发生时间相对整个运动周期来说较为短暂，因而产生的笔端 $P$ 的水平位移 $\Delta x_p$ 在黑板水平速度不太大的情况下可以忽略，我们将其总效果视为粉笔有一个一个由冲量矩 $J\le\Delta p\cdot l (\mu \sin\theta-\cos\theta)$ 产生的初始转动角速度 $\dot{\theta}\big|_{t=0}$（注：由于动摩擦到静摩擦转换的原因， $\dot{\theta}\big|_{t=0}$ 小于等于共速角速度 $\dot{\theta}_c$ ）。但另一方面，如果接触力矩 $\tau$ 较小，其可能无法在回复力矩 $R$ 足以与其抗衡前达到与黑板共速，使得共速部分被跳过，由于转动使得力矩平衡破裂，接触面分离，直接进入第二阶段。

实际观察到的现象是粉笔几乎总是瞬间达到共速状态，第1部分时间较短；这可能与粉笔笔尖与黑板板面的碰撞（竖直&水平）有关。

### 1.2 共速至滑脱

在第一阶段第2部分，粉笔笔端与黑板共速，形成一段时间较为稳定的运动模式。但由于 $\theta$ 的增大，回复力矩 $R$ 增加，使得所需的静摩擦力越来越大，如在合适的参数下，最终会超过静摩擦系数 $\mu _s$ 和接触压力 $F_n$ 所能提供的最大水平摩擦力 ${F_\tau}_{max} = \mu _s F_n$ ，使得粉笔不再能保持共速而滑脱，反过来短暂进入1.1(')的运动模式。由于静摩擦系数 $\mu _s$ 大于动摩擦系数 $\mu _m$ ，从1.2回到1.1(')，摩擦力 $F_\tau$ 突变，使得粉笔转动的角加速度 $\ddot{\theta}$ 由于动摩擦力无法抗衡回复力矩而突然减小为较大的负值，使得粉笔产生回复运动的趋势。如果参数合适，粉笔会由于向上转动脱离黑板面，进入第二阶段。

由于滑脱现象由回复力矩 $R$ 作为向上摆动的驱动力（矩），在下压力 $F_y$ 变化不大时，仅在 $\theta_0$ 小于 $\frac{\pi}{2}$ 时才能在其他参数合适的条件下确保产生向上的转动运动，使得此现象仅在粉笔笔端与黑板速度方向对冲时（ $\theta \le \frac{\pi}{2}$ ）时较为容易发生。

在某些情况下（如使用弹性杆的形变应力作为下压力源），如果下压力 $F_y$ 可以是变化的，则粉笔可能会由于下压力的减小而在快速达到滑脱阈值，使得初始角 $\theta _0$ 的影响变小而主要由下压力的变化（在弹性杆的粒子中为由摩擦力驱动的周期性振动使得应力随之周期性变化）且其下落过程的时间及运动状态也受下压力的调控影响较大。


## *Phase 2*

*第二阶段里，粉笔继续释放势能，受回复力矩 $R$ 的作用进行（有阻尼的）回复摆动并受下压力 $F_y$ 的作用向下回落。在实际情形中，由于转动阻尼 $\eta$ 较大，回复摆动往往在落地前即已可视为停止。由于 $F_y$ 的作用，其在重新接触黑板面时会有一个向下的初速度 $\dot{y_p}\big|_{t=0}<0$ 产生碰撞，在碰撞中竖直冲量转化为角冲量（冲量矩） $J$ ，给粉笔提供新的第一阶段运动时的初始角速度 $\dot{\theta} \big| _{t=0}$ 。之后重新开始新一轮的运动。*

### 2.1 空中摆动并下落

在第二阶段第1部分，粉笔刚好脱离板面，向上摆出并做有阻尼振动，同时粉笔重心受✋️的下压力作用回落至板面。从观察而看，该阻尼振动周期大约为 $\frac{1}{12}$ 秒，基本持续仅1个周期左右，而下落则大致需要 $\frac{1}{6}$ 秒，因而用手画线时几乎总是在下落前即结束振动，使得脱离接触 $\to$ 重新接触时间 ${\Delta t}_2$基本由下压力 $F_y$ 决定。

### 2.2 落地（可能有碰撞）

在第二阶段第2部分，由于振动基本停止，粉笔保持 $\theta$ 几乎不变回落至黑板面。由 $F_y$ 的性质即可计算出其落地时的速度 $\dot{y_p}\big|_{t=0}<0$ 。如果将 $F_y$ 视为常值，则粉笔近似作平抛运动。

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
\begin{align}
    F_n &= -ml\cdot(\sin\theta\cdot\dot{\theta}^2-\cos\theta\cdot\ddot{\theta}) + F_y \\
    F_n &= \frac{I\ddot{\theta} + R}{l ({\mu}_m \sin\theta - \cos{\theta})}
\end{align}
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
    \dot{\theta}^2 = \Phi_1(\theta) = \frac{2k_R}{K(\theta)}\left (-\int_{\theta_0}^{\theta}\frac{K(\beta)}{I_1(\beta)}(\beta-\theta_\alpha(\beta))\mathrm{d}\beta+C\right) 
\end{align}
$$
where $K(\theta) = \mathrm{e}^{\int_{\theta_0}^{\theta}\frac{2I_2(\gamma)}{I_1(\gamma)}\mathrm{d}\gamma}$, and C is a constant determined by initial conditions($\theta_0$ and $\dot{y_p}\big|_{t=0}$). The solution function of $\dot{\theta}^2$ in Phase 1.1 would be named $\Phi_1(\theta)$ . The expressions of the functions are listed below.
$$
\begin{align*}
    I_1 &\coloneqq I - r_{\mu} m l^2 \cos \theta \\
I_2 &\coloneqq r_{\mu } m l^2 \sin \theta\\
\theta_\alpha &\coloneqq \frac{r_{\mu }F_0 l}{k_R} + {\theta }_0\\
r_{\mu} &\coloneqq {\mu}_m \sin\theta - \cos \theta
\end{align*}
$$

For Phase 1, to analyze its pattern of motion, we need to see 3 turning points:

1. $\theta _c$: Sliding $\to$ Sticking
2. $\theta _f$: Sticking (back)$\to$ Sliding
3. $\theta _t$: Sliding $\to$ Flying

For the first one, we just need to plot $\dot{\theta}^2$ as a function of $\theta$ (we would name $\Phi_2(\theta)$) in Phase 1.2, and compare where the two curves intersect.

As for the second, we can examine $F_\tau\left(\theta\right)$ find where it exceeds maximum friction allowed $\max\limits_{static} \{ F_\tau \} = \mu _s F_n$ . Or, back to our $\left(\theta, {\dot{\theta}}^2\right)$ graph, it happens when ${\Phi _1}'(\theta)$ , the solution function with the initial values the same as $\Phi _2(\theta)$ but in the conditions of Phase 1.1 with $\mu _m$ substituted by $\mu _s$ , is tangent to $\Phi _2$ at its initial point (we would call it $\theta _f$ ).

For the third, we can watch for $F_n$ and find its zeros. Or, similar to $F_{\tau}$ , we can produce a graph that compares, in the $(\theta, \dot{\theta}^2)$ space, the slope of the curve of motion decided by the DEs $\frac{\mathrm{d}\Phi}{\mathrm{d}\theta}$ and the slope given when $F_n \equiv 0$.

All above considerations would be proceeded after we deduce the equations of motion and mechanics of Phase 1.2.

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
![alt text](<Interactive theta_c.png>)

Our new equation for $\dot{\theta}^2$ is:
$$
\begin{align}
    \dot{\theta}^2 = \Phi _2 (\theta) = \frac{{v_0}^2}{l^2}\csc^2\theta
\end{align}
$$

### *A Troughout Investigation on Phase 1 & The Breakdown*

#### General considerations

The breakdown of sustained touch happens in the wake of the breakdown of friction, or *the Stick-slip Phenomenon*. To explain it in detail, it involves the difference between the maximum static friction and sliding friction under the same load. Writing in friction coefficients, it's
$$
    \mu _s - \mu _m = \Delta \mu>0
$$
![alt text](Static_kinetic_friction_vs_time.png)
as shown in the graph.

So when the driving force gradually increases, and the pressing force remains unchanged, at the point where it's slightly above $\max\limits_{static} \{ F_\tau \} = \mu _s F_n$, the acceleration of the object would experience a sudden increase, and the object would quickly get into motion.

In our case, the recover torque $R$ works as the driving 'force'. Though we also need to consider the increase of $F_n$ in the process, it turns out that with appropriate parameters, the resulting required friction would exceed the limit of static friction and phase transition would happen: the mode of motion would turn back from Phase 1.2 to Phase 1.1', in the same form of motion DE but with different initial values, especially a $\dot{\theta}_{t=t_f}$ that might exceed the limit of positive sliding(i.e. sliding that accelerates against velocity difference). In such cases, the contact would be lost due to the quick accleration of swinging back.

Up to now, we haven't been treating Phase 1 as a whole. What we'll be doing next is to put the Phase 1.1, Phase 1.2 and Phase 1.1' together to show the overall pattern of moving during contact with the board, especially the transition points. 

The analysis on motion below will be done primarily in three spaces. The first is $\left(\theta, {\dot{\theta}}^2\right)$ space. We'll be seeing it as the ***ENERGY SPACE***. The second is $\left(\theta,\dot{\theta}\right)$ space. It would be referred to as the ***PHASE SPACE***. Finally, we'll go back to $\left(t,\theta \right)$ space, or the ***REAL SPACE***.

The three spaces can all be obtained from previous formulations of the motion equations. They would help us deal with the transition of modes of motion.

So ***first***, we put the two curves $\dot{\theta}^2 = \Phi_1(\theta)$ and $\dot{\theta}^2 = \Phi _2 (\theta)$ together and see their intersection $\theta = \theta _c$ . Phase 1.1 would transform to Phase 1.2 at the point.

***Second***, we'll consider the breakdown of static fiction $F_\tau$ , and show the transition 'back' to Phase 1.1' at $\theta = \theta _f$ .

***Finally***, we'll deal with the contact pressure $F_n$ . The point it reaches 0 , $\theta = \theta _t$, the chalk would swing up from the surface and surface contact is lost.

#### Transition analysis

In this part, we'll mainly do the analysis by the $\left(\theta, {\dot{\theta}}^2\right)$ graph.

First let's look at the transition from Phase 1.1 to Phase 1.2. The transition point is easy to find, what we need to do is to find the first intersection of $\Phi_1$ and $\Phi_2$ ( $>\theta_0$ ) and it would be $\theta _c$.
[plot of $\Phi_1$ and $\Phi_2$ to be added]

Now that we've dealt with the transition from Phase 1.1 to Phase 1.2, we are to find the transition from Phase 1.2 to Phase 1.1' .We can have from *Eq.2* (the equation for $y_c$) and *Eq.3* (the equation for $\theta$) that

$$
\begin{align}
    F_n &= m\ddot{y_c} + F_0\\
    F_{\tau} l \sin \theta &= I \ddot{\theta} + F_n l \cos \theta + R
\end{align}
$$

Taking in ***Eq.14*** into ***Eq.15***, we have:

$$
\begin{align}
    F_{\tau} l \sin \theta &= I \ddot{\theta} + (m\ddot{y_c} + F_0) l \cos \theta + R
\end{align}
$$

By geometrical conditions in Phase 1.2, we can deduce for $\ddot{\theta}$ and $\ddot{y_c}$ that

$$
\begin{align}
    \ddot{\theta} &= \left(\frac{\mathrm{d}\theta}{\mathrm{d}t}\frac{\mathrm{d}}{\mathrm{d}\theta}\right)^2 \theta \nonumber \\
    &=-\frac{{v_0}^2}{l^2} \csc^2 \theta \cot \theta
\end{align}
$$
and
$$
\begin{align}
    \ddot{y_c} &= \frac{\mathrm{d}^2}{\mathrm{d}t^2} (l \sin \theta) \nonumber \\
    &= -\frac{{v_0}^2}{l} \csc^3 \theta
\end{align}
$$

Now let's deduce the expression for $F_\tau$ in Phase 1.2. Merge ***Eq.14*** into ***Eq.15***, we can have:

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

[the plot of $F_{\tau} - \max\limits_{static} \{ F_\tau \}$ to be added]

Actually, just as we mentioned above, we can also find the transition point in our $\left(\theta, {\dot{\theta}}^2\right)$ graph. The point is that the mode of motion changes from sticking $\to$ slipping when the maximum static friction, which could be seen as sliding friction but with a friction coefficient $\mu _s$, can just barely support the mode of motion of Phase 1.2, and in our $\left(\theta, {\dot{\theta}}^2\right)$ graph, it's the point where $\Phi _2$ is tangent with ${\Phi_1}'$, a solution in Phase 1.1 conditions but a $\mu$ which is replaced by $\mu _s$ that starts at this point itself.

In the language of slope field, the ODE ***Eq.9*** directly gives, for any given $\mu$ (we shall call the one taken in the equation to be $\mu$, the real sliding friction coefficient $\mu _m$ ) , a slope field at any point in the $\left(\theta, {\dot{\theta}}^2\right)$ space. Considering the static friction, $\mu \in [-\mu _s , \mu _s]$ , and accordingly the slope everwhere has a range and could be seen as small sections (or two opposite fans🪭🪭) at each point. As long as the slope of the sticking motion solution $\Phi_2$ lies in the range of the two fans, the sticking can go on; so the transition point $\theta_f$ is where the slope of $\Phi _2$ , $\frac{\mathrm{d}\Phi_2}{\mathrm{d}\theta}\big|_{\theta _f}$ coincides with the slope solved at $\mu = \mu _s$ , or the slope of ${\Phi _1}'$ ,  $\frac{\mathrm{d}{\Phi _1}'}{\mathrm{d}\theta}\big|_{\theta _f}$ , where ${\Phi _1}'$ is the solution of Phase 1.1' with an initial value the same as this point $\left(\theta_f, \Phi _2(\theta _f)\right)$ .

In Phase 1, according to ***Eq.6***, the expression for $F_n$ is:

$$
\begin{align}
    F_n &= -ml \cdot ( \sin\theta\cdot\dot{\theta}^2-\cos\theta\cdot\ddot{\theta}) + F_0 \nonumber \\
    &= -ml\cdot \left(\sin\theta\cdot\dot{\theta}^2-\frac{1}{2}\cos\theta \cdot \frac{\mathrm{d}(\dot{\theta}^2)}{\mathrm{d}\theta} \right) + F_0
\end{align}
$$

Still, if we use the sign $\Phi$ to denote $\dot{\theta}^2$ , the expression for $F_n$ would be:
$$
\begin{align}
    F_n = - m l \cdot \left(\sin \theta \cdot \Phi - \cos \theta \cdot \frac{\mathrm{d}\Phi}{\mathrm{d}\theta} \right) + F_0
\end{align}
$$

On one hand, we could plot a graph with this expression to see its zeros, where the contact must be lost. On the other hand, we could use the same method applied earlier to find the transition point $\theta _f$, with the parameter changing from $\mu$ to $F_n$. Detailed treatment is as follows.

By simple transformation, ***Eq.24*** would give:
$$
\begin{align}
    \frac{\mathrm{d} \dot{\theta}^2}{\mathrm{d}\theta} = 2\left(\frac{F_n - F_0}{ml} \sec \theta + \dot{\theta}^2 \cot \theta \right)
\end{align}
$$
which can be used to plot the slope graph of the **ENERGY SPACE** and the **PHASE SPACE**.
