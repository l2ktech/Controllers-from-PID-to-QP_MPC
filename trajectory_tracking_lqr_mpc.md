# 使用 LQR 和 MPC 进行轨迹跟踪

<!-- zero-baseline-teaching:start -->

> [!summary] 小学生先记这一句话
> 轨迹跟踪不像走到一个终点，而像追着一条不断移动的彩带。

## 先别看公式：把它想成生活里的事情

跟着老师画圆时，目标位置每一秒都在变；只会回原点的调节器不够。

## 用很小的数字先试一次

目标下一秒从 1 米变到 1.2 米，控制器既要修正当前 0.1 米误差，也要知道目标正在向前走。

> [!tip] 做题顺序
> 先找“目标是多少”，再找“现在是多少”，算出差多少；然后检查机器最多能做多大动作。不要一上来背字母。

## 公式翻译器：公式其实在说什么

把状态和参考轨迹之差作为误差，并加入前馈或预测未来参考。

读公式时按这个顺序：

1. 先读等号左边：这一步到底要算谁？
2. 再读等号右边：用了哪些已知量？
3. 把每个字母换成当前数字和单位。
4. 最后问一句：结果有没有超过电压、电流、速度等真实限制？

> [!note]- 小词卡：`trajectory`
> **它是什么意思：**轨迹，随时间变化的目标。看到它时先读中文意思，不必先背英文。

> [!note]- 小词卡：`tracking error`
> **它是什么意思：**跟踪误差，实际与目标之差。看到它时先读中文意思，不必先背英文。

> [!note]- 小词卡：`feedforward`
> **它是什么意思：**前馈，提前使用已知目标动作。看到它时先读中文意思，不必先背英文。

## 本知识点常见面试问题与答案

面试时先用一句生活语言回答，再补公式和工程限制。不要只背名词。

### 问题 1：这个知识点解决什么问题？

**参考答案：**让 LQR 或 MPC 跟随移动目标，而不只是稳定在零点。

### 问题 2：为什么不用更简单的方法就好？

**参考答案：**只做调节会产生滞后或稳态偏差，尤其是快速变化目标。

### 问题 3：核心公式怎样用普通话解释？

**参考答案：**把状态和参考轨迹之差作为误差，并加入前馈或预测未来参考。

### 问题 4：它在什么条件下才靠谱？

**参考答案：**参考必须可达，模型、前馈和约束需一致。

### 问题 5：结果不对时，第一步怎样排查？

**参考答案：**先查参考是否平滑可达，再分开看前馈误差和反馈误差。

> [!warning] 事实边界
> 本页互动图和计算属于教学仿真，只能说明当前模型与参数下的现象，不能直接证明真实电机或机器人已经稳定运行。

<!-- zero-baseline-teaching:end -->

**法规要求“将状态推为零”。跟踪要求“跟随这个移动目标”。反馈增益根本不会改变 - 您只需添加一个 前馈 项，将参考转换为控制空间。**

---

## 1、监管与跟踪的区别

标准 LQR 解决了**调节问题**：将状态驱动为零，同时惩罚 控制量。最优控制是 $u_k = -K_k x_k$——来自当前状态的纯负反馈。

但几乎没有真正的系统调节为零。电机伺服系统跟踪位置命令。无人机遵循航路点路径。机器人手臂追踪所需的末端执行器轨迹。这些是**跟踪问题**：给定参考 $\{r_0, r_1, \ldots, r_N\}$，找到为所有 $k$ 生成 $x_k \approx r_k$ 的控件。

好消息是：除了监管之外，跟踪增加的机制少之又少。反馈增益 $K_k$ 是相同的。您只需要一个 前馈 术语。

---

## 2.LQR追踪

### 2.1 通过误差坐标推导

给定一个线性系统：

$$x_{k+1} = A x_k + B u_k$$

以及满足与某些 标称 控制 $u_k^{\text{ff}}$ 相同动态的参考轨迹 $\{r_0, r_1, \ldots, r_N\}$：

$$r_{k+1} = A r_k + B u_k^{\text{ff}}$$

定义跟踪误差 $e_k = x_k - r_k$ 和控制偏差 $\tilde{u}_k = u_k - u_k^{\text{ff}}$。从系统动力学中减去参考动力学：

$$e_{k+1} = A e_k + B \tilde{u}_k$$

这在形式上与原始动力学相同。输入为 $\tilde{u}_k$ 的错误系统具有相同的 $A$ 和 $B$。所以$(x, u)$上的追踪问题就变成了$(e, \tilde{u})$上的**监管问题：**

$$\min_{\tilde{u}_0, \ldots, \tilde{u}_{N-1}} \quad e_N^T P e_N + \sum_{k=0}^{N-1} \big( e_k^T Q e_k + \tilde{u}_k^T R \tilde{u}_k \big)$$

最优解是：

$$\tilde{u}_k = -K_k e_k$$

其中 $K_k$ 来自与调节问题**完全相同的 Riccati 递归**。展开回到原始变量：

$$u_k = u_k^{\text{ff}} - K_k (x_k - r_k)$$

### 2.2 两期结构

$$\underbrace{u_k}_{\text{applied control}} = \underbrace{u_k^{\text{ff}}}_{\text{feedforward}} - \underbrace{K_k (x_k - r_k)}_{\text{feedback correction}}$$

|学期|角色|取决于|
|------|------|------------|
|ZZToken0ZZ|如果一切都很完美，标称 控制将使系统保持在参考状态|ZZToken0ZZ|
|ZZToken0ZZ|纠正由干扰、初始偏移或模型不匹配引起的偏差|$Q, R$（LQR 调​​音）|

前馈 承担着繁重的任务——它知道轨迹的走向。反馈只会清除残留物。如果模型是完美的并且没有干扰，则反馈项将为零，并且仅 前馈 就可以完美跟踪。

### 2.3 计算前馈

理想的前馈需要$r_{k+1} = A r_k + B u_k^{\text{ff}}$，所以：

$$u_k^{\text{ff}} = B^+ (r_{k+1} - A r_k)$$

其中 $B^+$ 是 Moore-Penrose 伪逆。当 $r_{k+1} - A r_k$ 位于 $B$ 的列空间中时，这是准确的（引用是“动态可行”）。

对于许多实际参考（例如，位置的逐步变化），$r_{k+1} - A r_k$ 并不完全位于 $B$ 的列空间中。常见的解决方法：

- **稳态 前馈：** 根据直流增益计算 $u_{\text{ss}}$。对于常量引用 $r$，稳态 条件是 $r = A r + B u_{\text{ss}}$，因此 $u_{\text{ss}} = B^+ (I - A) r$。
- **LQI（积分增强）：** 用跟踪误差的积分来增强状态。然后，LQR 自动将 前馈 构建到增强增益中。这就是 `lqr_explorer.html` 对电机伺服的实现。
- **预览 前馈：** 如果已知完整的未来参考，请使用伪逆从每一步的参考动态计算 $u_k^{\text{ff}}$。当参考服从动态时，这是准确的。

### 2.4 无限视野稳态案例

对于常量参考 $r$ 和无限范围 LQR（$K_k \to K$ 为 $k \to \infty$）：

$$u_k = u_{\text{ss}} - K (x_k - r)$$

其中 $u_{\text{ss}} = B^+ (I - A) r$。 闭环系统：

$$x_{k+1} = A x_k + B [u_{\text{ss}} - K (x_k - r)] = (A - BK) x_k + B(K r + u_{\text{ss}})$$

在稳定状态下，$x_\infty = r$（当 $u_{\text{ss}}$ 精确时，从 $r$ 到 $x_\infty$ 的 闭环 DC 增益是恒等式，或者接近 LQI 增强恒等式）。

---

## 3.MPC追踪

### 3.1 监管QP（回顾）

由`from_lp_to_qp_to_lqr.md`中的凝聚式求导，调节MPC求解：

$$\min_U \quad \frac{1}{2} U^T H U + (F^T x_0)^T U \quad \text{s.t. constr.}$$

其中 $H = 2(\mathcal{B}^T \bar{Q} \mathcal{B} + \bar{R})$ 和 $F = 2 \mathcal{B}^T \bar{Q} \mathcal{A}$。 $H$ 固定；只有线性项随 $x_0$ 变化。

### 3.2 添加参考

定义堆叠引用 $\mathbf{R} = [r_1^T, r_2^T, \ldots, r_N^T]^T \in \mathbb{R}^{N n}$。跟踪成本惩罚 $\mathbf{X} - \mathbf{R}$ 而不仅仅是 $\mathbf{X}$：

$$\begin{aligned}
J &= (\mathbf{X} - \mathbf{R})^T \bar{Q} (\mathbf{X} - \mathbf{R}) + U^T \bar{R} U \\
&= \mathbf{X}^T \bar{Q} \mathbf{X} - 2 \mathbf{R}^T \bar{Q} \mathbf{X} + \mathbf{R}^T \bar{Q} \mathbf{R} + U^T \bar{R} U
\end{aligned}$$

Substitute $\mathbf{X} = \mathcal{A} x_0 + \mathcal{B} U$:

$$\begin{aligned}
J &= (\mathcal{A} x_0 + \mathcal{B} U)^T \bar{Q} (\mathcal{A} x_0 + \mathcal{B} U) - 2 \mathbf{R}^T \bar{Q} (\mathcal{A} x_0 + \mathcal{B} U) + \text{const} + U^T \bar{R} U \\
&= U^T (\mathcal{B}^T \bar{Q} \mathcal{B} + \bar{R}) U + 2 x_0^T \mathcal{A}^T \bar{Q} \mathcal{B} U - 2 \mathbf{R}^T \bar{Q} \mathcal{B} U + \text{(独立于}U\text{的术语)}
\end{对齐}$$

收集 $U$ 中的线性项：

$$J = \frac{1}{2} U^T H U + \big( F^T x_0 - 2 \mathcal{B}^T \bar{Q} \mathbf{R} \big)^T U + \text{const}$$

所以 QP 变为：

$$\boxed{\min_U \quad \frac{1}{2} U^T H U + \big( F^T x_0 + g_{\text{ref}} \big)^T U \quad \text{s.t. constraints}}$$

在哪里：

$$g_{\text{ref}} = -2 \,\mathcal{B}^T \bar{Q} \,\mathbf{R}$$

### 3.3 变化与保留

|成分|规定|追踪|改变了？|
|-----------|-----------|----------|----------|
|ZZToken0ZZ|ZZToken0ZZ|相同的|**不**|
|ZZToken0ZZ|ZZToken0ZZ|相同的|**不**|
|线性成本|ZZToken0ZZ|ZZToken0ZZ|**是** — 一个额外的向量|
|约束条件|ZZToken0ZZ|相同（或扩展）|**通常没有**|

$H$ 是最重的部分——它是 $N m \times N m$，并且因式分解它主导了求解时间。从调节切换到跟踪时，$H$ 不会改变的事实是关键的实际见解：**您对 $H$ 进行一次预因式分解，而跟踪仅在每个时间步长中向线性项添加廉价的向量加法。**

### 3.4 $g_{\text{ref}}$ 实际上做了什么

$g_{\text{ref}} = -2 \mathcal{B}^T \bar{Q} \mathbf{R}$ 编码整个未来参考轨迹对最优控制序列的影响。扩展：

$$\mathcal{B}^T \bar{Q} \mathbf{R} = \begin{bmatrix}
B^T Q r_1 + B^T A^T Q r_2 + B^T (A^2)^T Q r_3 + \cdots \\
B^T Q r_2 + B^T A^T Q r_3 + \cdots \\
\vdots \\
B^T Q r_N
\end{bmatrix}$$

Each component of $g_{\text{ref}}$ sums the effect of all future reference points that a given control $u_k$ can reach through the dynamics. A reference point $r_j$ influences $u_k$ only if $j > k$ (causality: $u_k$ can only affect future states, and the cost compares those future states to their references). The weight decays with the distance $j - k$ through powers of $A$.

Without constraints, the optimal tracking control is $U^* = -H^{-1}(F^T x_0 + g_{\text{ref}})$. The first control $u_0^*$ is:

$$u_0^* = -\underbrace{[H^{-1} F^T]_{0} x_0}_{\text{regulation feedback}} \;-\; \underbrace{[H^{-1}]_{0}\, g_{\text{ref}}}_{\text{feedforward from future reference}}$$

where $[H^{-1}]_0$ denotes the first $m$ rows of $H^{-1}$. This makes explicit that $u_0^*$ is a sum of state feedback and reference feedforward — exactly the two-term structure from the LQR case, but now the feedforward looks ahead over the full horizon.

### 3.5 Code sketch

The only change from regulation MPC is one extra line per time step:

```python
# —— Precompute (once) ——
H = 2 * (B_aug.T @ Qbar @ B_aug + Rbar)
F = 2 * B_aug.T @ Qbar @ A_aug       # same as regulation

# —— Each time step ——
ref_stack = build_reference_stack(k)  # [r_{k+1}, ..., r_{k+N}]
g_ref = -2 * B_aug.T @ Qbar @ ref_stack

prob = QP(H, F.T @ x0 + g_ref, u_min, u_max)   # <— g_ref is the only addition
U_opt = prob.solve()
u = U_opt[0]
```

That's it. The same QP solver. The same Hessian. One extra vector.

---

## 4. State constraints on tracking error

In regulation MPC, state constraints take the form $x_{\min} \leq x_k \leq x_{\max}$. In tracking, you often want the tracking error to stay within bounds: $|x_k - r_k| \leq e_{\max}$, or equivalently $r_k - e_{\max} \leq x_k \leq r_k + e_{\max}$.

Since $\mathbf{X} = \mathcal{A} x_0 + \mathcal{B} U$, the state constraint becomes a time-varying linear inequality on $U$:

$$\begin{bmatrix} \mathcal{B} \\ -\mathcal{B} \end{bmatrix} U \leq \begin{bmatrix} \mathbf{R} + \mathbf{e}_{\max} - \mathcal{A} x_0 \\ -\mathbf{R} + \mathbf{e}_{\max} + \mathcal{A} x_0 \end{bmatrix}$$

The constraint matrix ($\mathcal{B}$ stacked with $-\mathcal{B}$) is still fixed. Only the right-hand side changes with $\mathbf{R}$ and $x_0$.

---

## 5. Summary

| | LQR regulation | LQR tracking | MPC regulation | MPC tracking |
|---|---|---|---|---|
| **Gain / Hessian** | $K_k$ from Riccati | Same $K_k$ | $H, F$ from condensing | Same $H$, same $F$ |
| **What's added** | — | $u_k^{\text{ff}}$ | — | $g_{\text{ref}}$ in linear cost |
| **Structure** | $u_k = -K_k x_k$ | $u_k = u_k^{\text{ff}} - K_k (x_k - r_k)$ | $\min \frac{1}{2}U^T H U + (F^T x_0)^T U$ | $\min \frac{1}{2}U^T H U + (F^T x_0 + g_{\text{ref}})^T U$ |
| **Online cost** | None (offline) | None (offline) | Solve QP each step | Same QP cost + one vector add |

The pattern is universal: **tracking = regulation + reference translation.** The feedback machinery (Riccati gains, QP Hessian) doesn't know or care about the reference — it only knows how to stabilize deviations. The reference enters separately, through a feedforward path that maps the desired trajectory into the control space. This separation is one of the cleanest structural properties of linear-quadratic optimal control.

---

## 6. References

1. **Anderson, B.D.O. & Moore, J.B. (1990).** *Optimal Control: Linear Quadratic Methods.* Prentice-Hall. — Chapters 3–4 cover the tracking extension of LQR in detail.

2. **Borrelli, F., Bemporad, A., & Morari, M. (2017).** *Predictive Control for Linear and Hybrid Systems.* Cambridge University Press. — Chapter 9 covers reference tracking in MPC, including the condensed QP formulation.

3. **Maciejowski, J.M. (2002).** *Predictive Control with Constraints.* Prentice Hall. — Chapters 2–3 derive the tracking MPC formulation and discuss feedforward design.

4. **Rawlings, J.B., Mayne, D.Q., & Diehl, M. (2017).** *Model Predictive Control: Theory, Computation, and Design.* Nob Hill. — Chapter 1 covers the regulation-to-tracking transition; Chapter 5 covers state constraints on tracking error.

---

*This document is part of the `Controllers-from-PID-to-QP_MPC` repository. For the LQR derivation, see `bellman_to_lqr.md`. For the condensing derivation that produces $H$ and $F$, see `from_lp_to_qp_to_lqr.md` (Section 6). The interactive tracker `lqr_explorer.html` implements LQI — LQR tracking with integral augmentation for steady-state reference following.*
