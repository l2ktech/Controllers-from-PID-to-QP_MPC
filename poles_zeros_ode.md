# 极点、零点和微分方程

<!-- zero-baseline-teaching:start -->

> [!summary] 小学生先记这一句话
> 极点像系统自己的脾气，零点像外部推它时额外加上的动作方式。

## 先别看公式：把它想成生活里的事情

同一只秋千有自己的摆动速度，这是极点；你推的位置和方式改变刚开始怎么动，像零点。

## 用很小的数字先试一次

极点实部是 -2 时，影响大约按 e⁻²ᵗ 衰减；若实部是 +1，就会越来越大。

> [!tip] 做题顺序
> 先找“目标是多少”，再找“现在是多少”，算出差多少；然后检查机器最多能做多大动作。不要一上来背字母。

## 公式翻译器：公式其实在说什么

微分方程的特征根成为极点，输入到输出通道中的抵消或增强形成零点。

读公式时按这个顺序：

1. 先读等号左边：这一步到底要算谁？
2. 再读等号右边：用了哪些已知量？
3. 把每个字母换成当前数字和单位。
4. 最后问一句：结果有没有超过电压、电流、速度等真实限制？

> [!note]- 小词卡：`pole`
> **它是什么意思：**极点，决定自然模式和稳定性。看到它时先读中文意思，不必先背英文。

> [!note]- 小词卡：`zero`
> **它是什么意思：**零点，决定输入怎样激发输出。看到它时先读中文意思，不必先背英文。

> [!note]- 小词卡：`ODE`
> **它是什么意思：**常微分方程。看到它时先读中文意思，不必先背英文。

## 本知识点常见面试问题与答案

面试时先用一句生活语言回答，再补公式和工程限制。不要只背名词。

### 问题 1：这个知识点解决什么问题？

**参考答案：**从传递函数位置快速判断响应速度、振荡和反向动作。

### 问题 2：为什么不用更简单的方法就好？

**参考答案：**只看时域曲线不容易解释曲线为什么长成这样。

### 问题 3：核心公式怎样用普通话解释？

**参考答案：**微分方程的特征根成为极点，输入到输出通道中的抵消或增强形成零点。

### 问题 4：它在什么条件下才靠谱？

**参考答案：**结论依赖线性时不变模型，极零抵消在真实系统中不完美。

### 问题 5：结果不对时，第一步怎样排查？

**参考答案：**先看右半平面极点，再看主导极点，最后检查右半平面零点。

> [!warning] 事实边界
> 本页互动图和计算属于教学仿真，只能说明当前模型与参数下的现象，不能直接证明真实电机或机器人已经稳定运行。

<!-- zero-baseline-teaching:end -->

**您已经使用过 PID Explorer 中的滑块。您已经看到极点移动和阶跃响应改变形状。但要真正理解*为什么*−2 + j5 处的极点意味着以 5 rad/s 的速度振荡且衰减包络为 e^(−2t)，您必须回到微分方程。本文档就是沿着这条路走的。**

---

## 1. 每个传递函数都是变相的微分方程

传递函数不是一个单独的东西。它是具有常数系数的线性 ODE 的简写。

获取 被控对象：

$$G(s) = \frac{Y(s)}{U(s)} = \frac{\omega_n^2}{s^2 + 2\zeta\omega_n s + \omega_n^2}$$

叉乘：

$$(s^2 + 2\zeta\omega_n s + \omega_n^2) Y(s) = \omega_n^2 U(s)$$

算子 $s$ 是导数算子 $d/dt$ 的拉普拉斯域别名。所以 $sY(s)$ ↔ $\dot{y}(t)$，$s^2Y(s)$ ↔ $\ddot{y}(t)$。反转拉普拉斯变换即可得到 ODE：

$$\boxed{\ddot{y}(t) + 2\zeta\omega_n\,\dot{y}(t) + \omega_n^2\,y(t) = \omega_n^2\,u(t)}$$

这是**控制方程**。 PID Explorer 向您展示的所有内容（每个阶跃响应、每个超调、每个振荡）都是此 ODE（或其 闭环 扩展）的解决方案。

**$G(s)$ 的分母是 ODE 的左侧。分子是应用于输入的右侧微分运算符。**

---

## 2. 极点 = 均质解

### 2.1 特征方程

将输入设置为零 ($u(t) = 0$)。剩下的是**齐次方程**：

$$\ddot{y}(t) + 2\zeta\omega_n\,\dot{y}(t) + \omega_n^2\,y(t) = 0$$

假设解的形式为 $y(t) = e^{\lambda t}$。代替：

$$\lambda^2 e^{\lambda t} + 2\zeta\omega_n\,\lambda e^{\lambda t} + \omega_n^2 e^{\lambda t} = 0$$

分解出$e^{\lambda t}$（永远不为零）：

$$\boxed{\lambda^2 + 2\zeta\omega_n\lambda + \omega_n^2 = 0}$$

这就是**特征方程**。它的根是 $G(s)$ 的**极**。它们正是使分母为零的 $s$ 值。

### 2.2 各极点的含义

根源是：

$$\lambda_{1,2} = -\zeta\omega_n \pm \omega_n\sqrt{\zeta^2 - 1}$$

根据 $\zeta$，出现了三种机制：

|ZZToken0ZZ|波兰人|均质解 $y_h(t)$|行为|
|---|---|---|---|
|ZZToken0ZZ|两个实数：$-\sigma_1, -\sigma_2$|ZZToken0ZZ|两个衰减指数之和 - 无振荡|
|ZZToken0ZZ|重复：$-\sigma$|ZZToken0ZZ|最快非振荡恢复平衡|
|ZZToken0ZZ|复杂：$-\sigma \pm j\omega_d$|ZZToken0ZZ|阻尼振荡|

其中 $\sigma = \zeta\omega_n$ 和 $\omega_d = \omega_n\sqrt{1-\zeta^2}$。

**这是关键的见解**：实部 $\sigma$ 控制衰减*包络*。虚部 $\omega_d$ 控制振荡*频率*。复平面上的每个极点对应于 $y_h(t)$ 中的特定项：

- **$−\sigma$ 杆位**：贡献 $e^{-\sigma t}$
- **$−\sigma \pm j\omega_d$ 杆位**：贡献 $e^{-\sigma t}\sin(\omega_d t + \phi)$
- **$+ \sigma$ 的杆位**（RHP）：贡献 $e^{+\sigma t}$ — 无限增长 — **不稳定**
- **$0 \pm j\omega$ 处的极点**：贡献 $\sin(\omega t)$ — 无阻尼振荡 — **边缘稳定**

当您拖动 $K_p$ 滑块并观察 闭环 极点垂直行进（减少 $\zeta_{\text{eff}}$）时，您并没有更改衰减率 $\sigma$。实部 $-\zeta\omega_n$ 是固定的——$K_p$ 仅输入平方根下的判别式（参见第 5 节）。变化的是虚部 $\omega_d$，它随着 $K_p$ 一起增长。这使得 $\zeta_{\text{eff}} = \sigma / \sqrt{\sigma^2 + \omega_d^2}$ 下降和振荡更加明显，但指数衰减包络 $e^{-\sigma t}$ 保持完全相同。

### 2.3 全均质解

对于具有极点 $\lambda_1, \ldots, \lambda_n$ 的 $n$ 阶系统（假设不同）：

$$y_h(t) = C_1 e^{\lambda_1 t} + C_2 e^{\lambda_2 t} + \cdots + C_n e^{\lambda_n t}$$

每个极点贡献一种**模式**。系数 $C_i$ 由初始条件设置。您在阶跃响应图上看到的响应是这些模式加上强制响应的总和。

---

## 3. Zeros = 输入如何耦合到每种模式

### 3.1 零对系数的作用

极点决定*存在什么模式*。零决定*每种模式被输入激发的强度*。

考虑一个零位于 $s = -z$ 的系统：

$$G(s) = \frac{s + z}{s^2 + 2\zeta\omega_n s + \omega_n^2}$$

对应的常微分方程为：

$$\ddot{y} + 2\zeta\omega_n\dot{y} + \omega_n^2 y = \dot{u} + z\,u$$

右侧现在涉及输入的**导数**。对于阶跃输入（$u(t)=1$、$\dot{u}(t)=0$ 对于 $t > 0$），强制项简化为 $z \cdot 1 = z$。常微分方程变为：

$$\ddot{y} + 2\zeta\omega_n\dot{y} + \omega_n^2 y = z$$

要找到**特定解决方案**（强制 稳态 响应），请假设常数 $y_p$：然后是 $\dot{y}_p = 0$ 和 $\ddot{y}_p = 0$。代替：

$$0 + 0 + \omega_n^2 y_p = z \quad\Longrightarrow\quad y_p = \frac{z}{\omega_n^2}$$

等效地，从传递函数：$G(0) = \frac{0 + z}{0^2 + 2\zeta\omega_n\cdot 0 + \omega_n^2} = \frac{z}{\omega_n^2}$，它是从 $u$ 到 $y$ 的 **DC 增益**。特定的解决方案是直流增益乘以阶跃幅度。

但关键是零如何影响**残差**——每个模式前面的系数。当您对 $Y(s) = G(s)/s$ 进行部分分数展开时：

$$\frac{s+z}{s(s^2 + 2\zeta\omega_n s + \omega_n^2)} = \frac{A}{s} + \frac{B}{s - \lambda_1} + \frac{C}{s - \lambda_2}$$

$−z$ 处的零出现在 $B$ 和 $C$ 的分子中。它可以：
- **减少**附近极点的残差（极限零极点抵消为$z \to \lambda_i$）
- **翻转留数的符号**（导致反向响应 - 输出最初移动 RHP 零的*错误*方向）
- **放大**远处极点的残留

### 3.2 物理直觉

将 ODE 视为 $\mathcal{L}[y] = \mathcal{R}[u]$，其中 $\mathcal{L}$ 是分母（极点）的微分运算符，$\mathcal{R}$ 是分子（零）的微分运算符。

- $\mathcal{L}$ 描述了**系统如何存储和耗散能量**——惯性、摩擦力、弹簧。它定义了自然模式。
- $\mathcal{R}$ 描述了**输入及其导数的哪些组合实际上推动了系统**。 $−z$ 为零意味着系统对输入中的 $e^{-zt}$ 模式“不可见”。

**基本关系**：

$$\text{Step response} = \underbrace{\sum_i C_i e^{\lambda_i t}}_{\text{modes from poles}} + \underbrace{y_{ss}}_{\text{DC gain}}$$

极点 $\lambda_i$ 决定*指数*。零点决定*系数$C_i$*。两者都决定*您在绘图上看到的内容*。

### 3.3 为什么微分作用会加快速度

在 PID Explorer 中，添加 $K_d$ 会引入控制器零。 闭环 传递函数变为：

$$T(s) = \frac{(K_d s^2 + K_p s + K_i)\,\omega_n^2}{s^3 + (2\zeta\omega_n + K_d\omega_n^2)s^2 + \omega_n^2(1+K_p)s + K_i\omega_n^2}$$

查看分子：术语 $K_d s^2 + K_p s + K_i$ 表示 ODE 的右侧是：

$$K_d\,\ddot{u} + K_p\,\dot{u} + K_i\,u$$

对于参考 $r(t)$ 中的步骤，导数项 $\dot{r}$ 和 $\ddot{r}$ 在 $t=0$ 处产生脉冲。这些脉冲在最初的瞬间强烈“踢”系统，然后消失。结果：系统更快地达到目标（极点变化不大，但模式系数将能量转移到衰减更快的组件）。

---

## 4. 闭环 ODE — PID 的实际作用

开环 被控对象 ODE 是：

$$\ddot{y} + 2\zeta\omega_n\dot{y} + \omega_n^2 y = \omega_n^2 u$$

PID 控制器为（D 项具有输出导数）：

$$u = K_p(r - y) - K_d\,\dot{y} + K_i\!\int_0^t \!(r - y)\,d\tau$$

将 $u$ 替换为 被控对象 ODE。设$e = r - y$，并定义$e_I = \int e\,dt$：

$$\ddot{y} + 2\zeta\omega_n\dot{y} + \omega_n^2 y = \omega_n^2\big[K_p e - K_d\dot{y} + K_i e_I\big]$$

Since $y = r - e$, we have $\dot{y} = \dot{r} - \dot{e}$ and $\ddot{y} = \ddot{r} - \ddot{e}$. For a step reference, $\dot{r} = \ddot{r} = 0$ for $t > 0$, so $\dot{y} = -\dot{e}$ and $\ddot{y} = -\ddot{e}$.另请注意 $\dot{e}_I = e$。 闭环 ODE 的误差为：

$$\boxed{\ddot{y} + \big(2\zeta\omega_n + K_d\omega_n^2\big)\dot{y} + \omega_n^2(1+K_p)y = \omega_n^2\big[K_p r + K_i e_I\big]}$$

这是一个 **三阶** ODE（对 积分器 进行微分后）。 闭环 系统中的每个极点都是特征方程的根：

$$\lambda^3 + (2\zeta\omega_n + K_d\omega_n^2)\lambda^2 + \omega_n^2(1+K_p)\lambda + K_i\omega_n^2 = 0$$

Unlike the 2nd-order 被控对象 ODE — where each coefficient maps directly to a physical effect (the $\dot{y}$ coefficient sets the decay rate, the $y$ coefficient sets the restoring force) — this cubic has **three** roots, not two.三阶系统没有单一的“阻尼比”或“固有频率”。这些概念仅适用于根内的复共轭*对*。

建立直觉的最干净的方法是首先降低到二阶，然后将第三根加回来。

**PD控制（$K_i = 0$）：回到第二阶**

The constant term vanishes, so $\lambda = 0$ is a root.分解出来：

$$\lambda\big[\lambda^2 + (2\zeta\omega_n + K_d\omega_n^2)\lambda + \omega_n^2(1+K_p)\big] = 0$$

$\lambda=0$ 根意味着误差动态可以维持恒定的偏移（被控对象 本身没有 积分器）。 The bracket is a clean 2nd-order system. Its effective parameters are:

$$\omega_{\text{eff}} = \omega_n\sqrt{1+K_p}, \qquad \zeta_{\text{eff}} = \frac{2\zeta\omega_n + K_d\omega_n^2}{2\omega_n\sqrt{1+K_p}}$$

现在，从增益到物理行为的映射是透明的：
- **$K_p$** 增加 $\omega_{\text{eff}}$ — 它使系统变硬，缩短上升时间。但由于 $K_p$ 也出现在 $\zeta_{\text{eff}}$ 的“分母”中，因此提高 $K_p$ 会降低有效阻尼比，除非 $K_d$ 也增加。这就是高增益P控制振荡的原因。
- **$K_d$** 仅出现在 $\zeta_{\text{eff}}$ 的分子中 - 它增加纯阻尼而不影响固有频率。 This is why derivative action kills overshoot without slowing the response.

**完整PID ($K_i > 0$)：添加第三个根**

对于 $K_i > 0$，常数项不为零，并且系统是真正的立方系统。三个根通常是**一个实极点+一对复共轭对**。 $\zeta_{\text{eff}}$ 没有单一的公式可以涵盖整个系统，但定性效应会延续下去：

- **$K_p$** 仍然主要控制复数对的振荡频率（通过 $\lambda^1$ 系数）。
- **$K_d$** 仍然主要增加阻尼，将复数对和实极向左拉（通过 $\lambda^2$ 系数）。
- **$K_i$**控制实杆。小 $K_i$ 将其留在原点附近（稳态 错误重置缓慢）。适度的 $K_i$ 将其向左推（重置更快）。过多的 $K_i$ 会将其向右拉回并可能不稳定 - 经典的 积分器-积分饱和 不稳定。

**主导极图**

在大多数经过良好调整的 PID 环路中，实际极点相当快（它像 $e^{-10t}$ 一样衰减或更快），并且复杂的对主导可见的阶跃响应 - 振荡频率、超调、上升时间。这就是为什么 PD 情况下的二阶直觉通常会延续到完整的 PID：您正在观察复数对。当误差逐渐接近零时，实际极点主要影响长沉降尾部。

---

## 5.通过ODE透镜读取根轨迹

**根轨迹**回答：当一个参数（通常为$K_p$）从0变化到无穷大时，闭环特征方程的根如何移动？

从数学上讲，这只是跟踪以下问题的解决方案：

$$\lambda^n + a_{n-1}\lambda^{n-1} + \cdots + a_1\lambda + a_0 = 0$$

作为 $a_i$ 之一随增益变化。

当您使用 $K_i = 0$ 在 PID Explorer 中拖动 $K_p$ 时，您正在观察以下内容的根源：

$$\lambda^3 + (2\zeta\omega_n + K_d\omega_n^2)\lambda^2 + \omega_n^2(1+K_p)\lambda = 0$$

分解$\lambda$（当$K_i = 0$时，积分器极点被控制器零取消）：

$$\lambda^2 + (2\zeta\omega_n + K_d\omega_n^2)\lambda + \omega_n^2(1+K_p) = 0$$

这是一个**二次**。它的根源是：

$$\lambda_{1,2} = -\frac{\zeta\omega_n + \tfrac{1}{2}K_d\omega_n^2}{1} \pm \sqrt{\big(\zeta\omega_n + \tfrac{1}{2}K_d\omega_n^2\big)^2 - \omega_n^2(1+K_p)}$$

- 实部：$-\sigma = -(\zeta\omega_n + \frac{1}{2}K_d\omega_n^2)$ — 在这种 PD 情况下，**独立于 $K_p$**。阻尼由$K_d$和自然阻尼设置。
- 判别式：$D = \sigma^2 - \omega_n^2(1+K_p)$。随着$K_p$的增加，$D$变得更加负→根变得复杂→出现振荡。

**这是您在模拟器中看到的数学原因**：在没有 $K_d$ 的情况下增加 $K_p$ 会将极点沿着恒定实部的线拉向虚轴（在仅 PD 的情况下），减少 $\zeta_{\text{eff}}$ 直到系统振荡。

---

## 6. 零极点抵消

### 6.1 为什么要取消杆子？

开环 传递函数中的每个极点都会产生**相位滞后**。 $s = -p$ 处的极点将相位移动：

$$\angle G(j\omega) = -\arctan\left(\frac{\omega}{p}\right)$$

在极点频率 ($\omega = p$) 处，该值为 -45°。随着频率增加，它接近-90°。多极堆叠 — 两个极意味着高频时 -180° 的相位滞后。一旦环路周围的总相位滞后在增益交叉频率处达到-180°，相位裕度就会消失，系统就会振荡。

**慢极点**（小 $p$）尤其有害：它开始在低频时产生相位滞后，就在您需要控制带宽的地方。为了保持稳定性，您必须保持较低的增益，这会限制速度和干扰抑制。

将控制器调零在 $s = -z$ 注入相位**超前**：

$$\angle (j\omega + z) = +\arctan\left(\frac{\omega}{z}\right)$$

如果 $z = p$，则在每个频率下零的正相位抵消极的负相位。伯德图看起来好像极点从未存在过——极点消耗的相位裕度被恢复，并且可以提高环路增益。

这就是零极点消除的目的：不是表面简化，而是**恢复相位裕度**，以便控制器可以更加激进而不会变得不稳定。

### 6.2 取消如何机械地进行

当控制器零与 被控对象 极点完全匹配时，闭环 传递函数的部分分数展开式中的极点残差消失。 $e^{-pt}$ 模式在数学上仍然存在，但输入无法激发它 - 它的系数为零。

在 ODE 中，众数同时出现在齐次解和具有相反系数的强制解中。他们取消了。系统的反应就好像该杆不存在一样。

这就是为什么 PID 调节经常将控制器零点置于慢速 被控对象 极点附近：以“擦除”消耗相位裕度并限制性能的缓慢模式。

### 6.3 问题

精确的取消需要精确地了解极点位置。实际上，参数不确定性意味着零永远不会完美地落在极点上。结果是**偶极子** - 极点和零点靠近但不重合。偶极子留下一个小的残余模式：阶跃响应中的长而慢的尾部。

仅对于**稳定杆**（在 LHP 中），取消也是安全的。 RHP 极点不能被 RHP 零抵消——任何不匹配都会导致不稳定模式无限增长。

实际上，部分取消通常就足够了。将零放置在慢极点的左侧，可将其残差减少到阶跃响应中不再可见慢速模式的程度，而无需精确匹配。

---

## 7. 总结：ODE 是基本事实

|概念|传递函数视图|常微分方程视图|
|---|---|---|
|$-\sigma$ 的杆子|ZZToken0ZZ|$y_h(t)$ 中的 $e^{-\sigma t}$ 模式|
|$-\sigma \pm j\omega$ 的杆子|ZZToken0ZZ|$y_h(t)$ 中的 $e^{-\sigma t}\sin(\omega t + \phi)$ 模式|
|RHP 杆 ($\sigma > 0$)|具有正实部的分母根|无限增长的模式$e^{+\sigma t}$|
|$-z$ 归零|分子中的 $s+z$|RHS 上的 $\dot{u} + zu$ — 修改输入激发每种模式的方式|
|RHP 零|$s - z$ 与 $z>0$|导致反向响应——残差符号翻转，输出最初走错路|
|$K_p$ 增加|提高复杂极点的振荡频率（更高的$\omega_d$）|增加 $\lambda^1$ 系数 — 增加 $\omega_{\text{eff}}$ 但减少 $\zeta_{\text{eff}}$（除非 $K_d$ 补偿）|
|$K_d$ 增加|极点向左移动|增加 ODE 中的 $\dot{y}$ 系数 — 纯能量耗散|
|ZZToken0ZZ|在原点添加极点，添加控制器零点|添加 $\int e\,dt$ 术语 — 保证 $e \to 0$，将系统阶数增加 1|

每次移动 PID Explorer 中的滑块时，您都会修改微分方程的系数。地图上的极点和零点只是可视化该方程解的一种紧凑方式。阶跃响应是同一方程的数值解。 **ODE 是系统实际遵循的。**
