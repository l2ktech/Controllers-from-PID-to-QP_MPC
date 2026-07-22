# 超越线性：非线性模型预测控制

<!-- zero-baseline-teaching:start -->

> [!summary] 小学生先记这一句话
> 非线性 MPC 像预测会打滑的自行车：路线不是直线规则时，也要一边预测一边修正。

## 先别看公式：把它想成生活里的事情

小角度时秋千近似线性，大角度时这种近似变差，必须用真实的弯曲关系预测。

## 用很小的数字先试一次

预测 10 步，每步试一个动作；只执行第一步，下一拍用新测量重新计划。

> [!tip] 做题顺序
> 先找“目标是多少”，再找“现在是多少”，算出差多少；然后检查机器最多能做多大动作。不要一上来背字母。

## 公式翻译器：公式其实在说什么

把非线性动力学直接放进有限时域优化，并滚动重复求解。

读公式时按这个顺序：

1. 先读等号左边：这一步到底要算谁？
2. 再读等号右边：用了哪些已知量？
3. 把每个字母换成当前数字和单位。
4. 最后问一句：结果有没有超过电压、电流、速度等真实限制？

> [!note]- 小词卡：`NMPC`
> **它是什么意思：**非线性模型预测控制。看到它时先读中文意思，不必先背英文。

> [!note]- 小词卡：`horizon`
> **它是什么意思：**预测时域，向前看多少步。看到它时先读中文意思，不必先背英文。

> [!note]- 小词卡：`receding horizon`
> **它是什么意思：**滚动时域，只执行计划第一步。看到它时先读中文意思，不必先背英文。

## 本知识点常见面试问题与答案

面试时先用一句生活语言回答，再补公式和工程限制。不要只背名词。

### 问题 1：这个知识点解决什么问题？

**参考答案：**处理线性模型无法覆盖的运动和约束。

### 问题 2：为什么不用更简单的方法就好？

**参考答案：**线性 MPC 在大范围、强耦合或几何变化下预测会偏。

### 问题 3：核心公式怎样用普通话解释？

**参考答案：**把非线性动力学直接放进有限时域优化，并滚动重复求解。

### 问题 4：它在什么条件下才靠谱？

**参考答案：**模型、初值、求解速度和可行性必须满足实时要求。

### 问题 5：结果不对时，第一步怎样排查？

**参考答案：**先查求解器是否收敛，再查初值和约束，最后查模型导数。

> [!warning] 事实边界
> 本页互动图和计算属于教学仿真，只能说明当前模型与参数下的现象，不能直接证明真实电机或机器人已经稳定运行。

<!-- zero-baseline-teaching:end -->

**到目前为止一切都假设为$x_{k+1} = A x_k + B u_k$。这个假设给我们带来了很多好处——封闭式 Riccati 解、凸 QP、保证全局最优性。现实是非线性的。这是一次关于什么变化、什么破坏以及该领域如何反应的概览。**

---

## 1. 为什么线性是拐杖

LQR 和线性 MPC 的整个体系依赖于一个属性：动态是仿射的，成本是二次的。它们共同为您提供：

1. **压缩后成本仍然是二次的。**价值函数在贝尔曼递归的每一步都保持二次。这就是黎卡蒂方程发挥作用的原因。

2. **QP 是凸的。** $H \succeq 0$ 得到保证。任何局部最小值都是全局的。求解器不会卡住。

3. **$H$ 独立于状态。** 您将其分解一次并永久重复使用。在线计算只是每个时间步的矩阵向量乘法加上固定 Hessian 的 QP 求解。

当 $x_{k+1} = f(x_k, u_k)$ 与非线性 $f$ 时，所有这三个都会崩溃。

---

## 2.什么破坏了

### 2.1 $U$ 中成本不再是二次方

凭借线性动力学，凝聚产生了$J = \frac{1}{2} U^T H U + (F^T x_0)^T U + \text{const}$。对于非线性动力学 $x_{k+1} = f(x_k, u_k)$，状态轨迹变为 $U$ 的非线性函数：

$$x_k = \underbrace{f(f(\ldots f(x_0, u_0), u_1), \ldots, u_{k-1})}_{\text{nonlinear in } u_0, \ldots, u_{k-1}}$$

当您将其代入二次阶段成本 $\ell(x_k, u_k) = x_k^T Q x_k + u_k^T R u_k$ 时，结果是 $U$ 的一般非凸函数。没有任何压缩技巧可以使它成为二次方。没有 Riccati 递归可以分解它。

### 2.2 优化是非凸的

$J(U)$ 的 Hessian 不再是常数。它通过 $f$ 的线性化依赖于 $U$。 QP 求解器假设固定的正定 Hessian 矩阵，不能直接应用。

您仍然可以“近似”Hessian 矩阵。这就是 SQP 所做的事情（第 4 节）。但这种近似会引入误差，并且收敛不再是一次性的。

### 2.3 $H$ 取决于轨迹

在线性 MPC 中，$H = 2(\mathcal{B}^T \bar{Q} \mathcal{B} + \bar{R})$ 根据 $A$ 和 $B$ 计算一次。在非线性 MPC 中，$A$ 和 $B$ 的等价物（雅可比行列式 $\frac{\partial f}{\partial x}$ 和 $\frac{\partial f}{\partial u}$）根据状态和控制轨迹的当前猜测进行评估。随着求解器迭代，线性化点移动，有效 $H$ 发生变化。预分解不再是一次性成本——它在每次 SQP 迭代时支付，或者如果您执行单次 RTI，则最多在每个 MPC 时间步支付一次。

### 2.4 最优原则仍然成立，但是……

贝尔曼的原则是通用的——它适用于任何动态和任何成本。动态规划方程：

$$V_k(x) = \min_u \big[ \ell(x, u) + V_{k+1}(f(x, u)) \big]$$

对于非线性 $f$ 有效。问题是 $V_k(x)$ 不再是二次的。它是 $\mathbb{R}^n$ 上的一般非线性函数，准确地表示它需要无限量的信息。这就是**维度的诅咒**——贝尔曼本人创造了这个术语的原因。

所以是的，这个原则是成立的。但对于非线性系统来说，以封闭形式计算 $V_k(x)$ 是不可能的。您要么近似它（DDP、iLQR），要么完全避免计算它并直接求解完整的 NLP（多次射击）。

---

## 3. 方法的层次结构

在处理非线性、权衡在线计算与准确性方面，大致有四个层次的野心。

### 3.1 级别 1：每步单一线性化 (LTV-MPC)

**有时最简单的事情也有效。**

在每个时间步，围绕当前状态 $x_k$ 和移位的前一个控制序列对 $f(x, u)$ 进行一次线性化：

$$x_{i+1} \approx f(\bar{x}_i, \bar{u}_i) + \underbrace{\frac{\partial f}{\partial x}\bigg|_{\bar{x}_i, \bar{u}_i}}_{A_i} (x_i - \bar{x}_i) + \underbrace{\frac{\partial f}{\partial u}\bigg|_{\bar{x}_i, \bar{u}_i}}_{B_i} (u_i - \bar{u}_i) + \underbrace{f(\bar{x}_i, \bar{u}_i) - A_i \bar{x}_i - B_i \bar{u}_i}_{d_i,\ \text{affine offset}}$$

这是一个 LTV（线性时变）系统：$x_{i+1} = A_i x_i + B_i u_i + d_i$。仿射偏移 $d_i$ 捕获线性化点处的线性项无法解释的非线性。

然后，您将此 LTV 系统压缩为 QP — 与线性情况相同的结构，但 $A$ 和 $B$ 在每个时间步都会发生变化。 Hessian $H$ 必须在每个时间步重新形成（而不仅仅是重构），因为预测矩阵 $\mathcal{A}$ 和 $\mathcal{B}$ 取决于时变 $A_i, B_i$。

```
Each MPC step (single-linearization):
  1. Shift previous solution: (u_0,...,u_{N-1}) → (u_1,...,u_{N-1}, u_{N-1})
  2. Simulate the shifted sequence through f to get (x̄_0,...,x̄_N)
  3. Linearize f around (x̄_i, ū_i) → A_i, B_i, d_i
  4. Condense the LTV system → H, F, g
  5. Solve QP → U*
  6. Apply u*_0
```

**工作时：** 平滑的非线性、缓慢的动态、相对于系统带宽的高控制频率。 MPC 在每一步的重新规划都会补偿线性化误差。

**失败时：** 强烈的非线性会导致线性化模型即使领先一步，也成为一个很差的预测器。悬停时的四旋翼飞行器线性化良好。四旋翼飞行器则不会进行翻转。

### 3.2 第二级：顺序二次规划（SQP）

**在同一时间步长内迭代线性化。**

您无需线性化一次，而是求解一系列 QP，每个 QP 都使用前一个 QP 的解作为新的线性化点：

```
Within one MPC time step:
  Initialize (X̄, Ū) from previous step's solution, shifted
  Repeat:
    Simulate: X̄ ← f(x_k, Ū)
    Linearize f around (X̄, Ū) → A_i, B_i, d_i
    Build QP for ΔU:  min ½ΔU^T H ΔU + g^T ΔU   s.t. constraints
    Solve for ΔU
    Update: Ū ← Ū + α·ΔU       (α from line search or trust region)
    Compute continuity gap: ||X̄_next - f(X̄, Ū)||
  Until gap < ε and ||ΔU|| < ε
  Apply Ū[0]
```

每个QP子问题与线性MPC具有相同的结构——$H$是块结构的，约束是线性的。但 $A_i, B_i$ 在每次迭代时都会发生变化，因此 $H$ 也会发生变化。这是一般非线性优化的主力（SQP 是 SNOPT、acados 和大多数生产 NLP 求解器的基础）。

当使用精确的 Hessian 矩阵时，SQP 在解附近二次收敛，并且在良好近似的情况下超线性收敛（BFGS 更新）。

**实时迭代 (RTI)** 是实际的折衷方案：每个 MPC 时间步精确执行*一次* SQP 迭代。这个想法源自 Diehl 等人。 (2002)，优化器在连续的时间步骤中“跟踪”真正的最优值，而不是在每个步骤中完全收敛。由于 $x_k$ 在步骤之间发生少量变化，之前的最佳轨迹是一个极好的热启动，并且一次 SQP 迭代使您接近最优。这使得非线性 MPC 在 50-200 Hz 的频率下在自动驾驶和无人机的嵌入式硬件上变得可行。

### 3.3 第三级：直接多重射击

**使状态轨迹成为显式决策变量。**

多重射击不是压缩（消除状态并仅在 $U$ 上进行优化），而是保留状态 $x_1, \ldots, x_N$ 并控制 $u_0, \ldots, u_{N-1}$ 作为决策变量，并强制动态作为等式约束：

$$\begin{aligned}
\min_{x_1,\ldots,x_N, u_0,\ldots,u_{N-1}} \quad & \sum_{k=0}^{N-1} \ell(x_k, u_k) + V_f(x_N) \\
\text{s.t.} \quad & x_{k+1} = \Phi(x_k, u_k) \quad k = 0, \ldots, N-1 \quad \text{(continuity)} \\
& x_0 = \hat{x} \quad \text{(initial state)} \\
& g(x_k, u_k) \leq 0 \quad \text{(path constraints)} \\
& h(x_N) \leq 0 \quad \text{(terminal constraints)}
\end{aligned}$$

where $\Phi$ is a numerical integrator (RK4, say) that propagates the continuous-time dynamics $\dot{x} = f_c(x, u)$ over one sampling interval.

The continuity constraints ensure the optimizer finds a dynamically consistent trajectory. At convergence, the integrated dynamics match the decision-variable states. During optimization, the gap is non-zero — this is the "shooting" gap that the optimizer drives to zero.

**Why this is better than condensing for nonlinear systems:**

1. **The NLP has exploitable sparsity.** Each continuity constraint $x_{k+1} - \Phi(x_k, u_k) = 0$ couples only $(x_k, u_k, x_{k+1})$. The KKT matrix is banded. Specialized solvers (acados, Forces Pro) exploit this for $O(N)$ complexity in the horizon length, compared to $O(N^3)$ for condensing.

2. **Better numerical conditioning.** The decision variables $(x_k, u_k)$ have physical meaning. The Hessian doesn't blow up for long horizons the way a condensed Hessian can.

3. **Initialization is more flexible.** You can initialize the state trajectory from a previous simulation or a coarse plan, giving the solver a much better starting point than guessing $U$.

4. **Path constraints on states are natural.** They become simple bounds or inequalities on the decision variables $x_k$.

The tradeoff is a larger but sparser problem. The NLP is solved by SQP or interior-point methods, with the sparsity pattern exploited in the linear algebra.

### 3.4 Level 4: Differential Dynamic Programming (DDP) / iLQR

**Apply Bellman directly to the nonlinear problem, with local quadratic approximations.**

DDP (Jacobson & Mayne, 1970) and its simplified variant iLQR (Tassa et al., 2014) are trajectory optimization methods that do backwards Riccati-like passes on the nonlinear dynamics, linearized around the current trajectory:

**Repeat until convergence:**

1. **Simulate** the current control sequence through $f$ to get a nominal trajectory $(\bar{x}_0, \ldots, \bar{x}_N)$, $(\bar{u}_0, \ldots, \bar{u}_{N-1})$.

2. **Linearize** dynamics and **quadratize** cost around each $(\bar{x}_i, \bar{u}_i)$. Define deviations $\delta x_i = x_i - \bar{x}_i$ and $\delta u_i = u_i - \bar{u}_i$. The dynamics $x_{i+1} = f(x_i, u_i)$ expand as:

$$x_{i+1} \approx \bar{x}_{i+1} + A_i \,\delta x_i + B_i \,\delta u_i
\quad\Longleftrightarrow\quad
\delta x_{i+1} \大约 A_i \,\delta x_i + B_i \,\delta u_i$$

其中 $\bar{x}_{i+1} = f(\bar{x}_i, \bar{u}_i)$ 是步骤 1 中的 标称 下一个状态。阶段成本 $\ell(x_i, u_i)$ 扩展为：

$$\begin{aligned}
\ell(x_i, u_i) &\approx \ell_i + q_i^T \delta x_i + r_i^T \delta u_i
                  + \tfrac{1}{2}\delta x_i^T Q_i \,\delta x_i
                  + \delta x_i^T S_i \,\delta u_i
                  + \tfrac{1}{2}\delta u_i^T R_i \,\delta u_i
\end{aligned}$$

$A_i = \frac{\partial f}{\partial x}$, $B_i = \frac{\partial f}{\partial u}$ evaluated at $(\bar{x}_i, \bar{u}_i)$, and $Q_i, S_i, R_i, q_i, r_i$ are the Taylor coefficients of the cost.

3. **Backwards Riccati recursion** — march $i = N-1, \ldots, 0$:

$$\boxed{\begin{aligned}
K_i &= (R_i + B_i^T V_{i+1} B_i)^{-1} (B_i^T V_{i+1} A_i + S_i^T) \\[4pt]
k_i &= (R_i + B_i^T V_{i+1} B_i)^{-1} (B_i^T v_{i+1} + r_i) \\[4pt]
V_i &= Q_i + A_i^T V_{i+1} A_i - K_i^T (R_i + B_i^T V_{i+1} B_i) K_i \\[4pt]
v_i &= q_i + A_i^T v_{i+1} - K_i^T (R_i + B_i^T V_{i+1} B_i) k_i
\end{对齐}}$$

终端条件 $V_N = Q_f$ 和 $v_N = q_f$ 来自终端成本。

4. **向前传递** — 使用线搜索参数 $\alpha \in (0, 1]$ 行进 $i = 0, \ldots, N-1$。完整的 DDP 通过 **非线性推出** 应用增益 - 通过扰动控制模拟实际动态 - 而 iLQR 使用线性推出，如下所示：

$$\delta u_i = -K_i \,\delta x_i - \alpha\,k_i, \qquad \delta x_{i+1} = A_i \,\delta x_i + B_i \,\delta u_i$$

等效于绝对变量：$u_i = \bar{u}_i + \delta u_i$，然后 $x_{i+1} = f(x_i, u_i)$ 用于非线性推出。反馈增益 $K_i$ 纠正与 标称 轨迹的偏差。 前馈 $k_i$ 将整个轨迹转向最佳状态。 $\alpha$（Armijo回溯）上的线搜索确保了单调成本的降低。

这是 *Riccati 递归的非线性推广。* 在每次迭代中，DDP 围绕当前 标称 轨迹计算局部最优反馈策略 $\delta u = -K \delta x - k$，其中 $k_i$ 是 前馈 改进，$K_i$ 是反馈增益。前向传递中的线搜索确保单调成本降低。

**关键属性：**
- **地平线中的线性。** 向后传递是 $O(N)$ — 比求解 $N m \times N m$ 压缩 QP 便宜得多。
- **不需要显式 QP 求解器。** Riccati 递归取代了它。
- **处理约束很差。** DDP/iLQR 基本上不受约束（如 LQR）。控制上的盒子约束可以通过在前传中夹紧来处理，但这打破了 Riccati 最优性保证。一般不平等约束需要增强拉格朗日或势垒扩展。
- **局部收敛。** 与牛顿方法一样，DDP 在最优值附近二次收敛，但可能因初始化不佳而发散。

DDP 及其变体（iLQR、SLQ、FDDP）广泛应用于机器人领域的轨迹优化——步行机器人、操纵、自动驾驶。他们的优势在于速度和他们产生的自然反馈政策。它们的弱点是约束处理，这就是为什么约束变体（box-DDP、控制限制 DDP）是活跃的研究领域。

#### Crocoddyl：DDP 实践

[Crocoddyl](https://github.com/loco-3d/crocoddyl)（通过微分动态库的 Control-RObot-COntrol）是一个带有 Python 绑定的开源 C++ 库，由 LAAS-CNRS 和 Inria 机器人小组开发。它实现了 DDP、FDDP（可行性驱动的 DDP）和多次射击 DDP——所有这些都构建在刚体动力学库 [Pinocchio](https://github.com/stack-of-tasks/pinocchio) 之上。

这个名字源自“鳄鱼”（DDP→鳄鱼→鳄鱼），因为DDP对于轨迹优化就像鳄鱼对于沼泽一样：古老、高效，并且在50年后仍然是顶级捕食者。

**具体场景——四足小跑：**

12 自由度四足机器人（例如 Solo、ANYmal）需要以 1 m/s 的速度小跑。您指定：

- 接触时间表：哪些脚在什么时间着地（例如，4 阶段爬行或 2 阶段快步）。
- 接触约束：当脚 $i$ 接触时，其速度为零并且保持在摩擦锥内。
- 成本：跟踪所需的 CoM 速度、保持躯干直立、最小化关节扭矩和接触力。

Crocoddyl 将其建模为一系列受限最优控制问题（每个步态阶段一个），每个问题都由 DDP 解决，接触力作为控制向量的一部分。典型设置：

```python
import crocoddyl
import pinocchio

# Build the robot model from URDF
model = pinocchio.buildModelFromUrdf("solo.urdf")
state = crocoddyl.StateMultibody(model)
actuation = crocoddyl.ActuationModelFull(state)

# Running cost: track desired velocity + regularize torques
running_model = crocoddyl.IntegratedActionModelEuler(
    crocoddyl.DifferentialActionModelFreeFwdDynamics(
        state, actuation,
        crocoddyl.CostModelSum(state, actuation)))
running_model.differential.costs.add(
    "velTrack", crocoddyl.CostModelResidual(
        state, crocoddyl.ResidualModelFrameVelocity(...)), weight=10)
running_model.differential.costs.add(
    "torqueReg", crocoddyl.CostModelResidual(
        state, crocoddyl.ResidualModelControl(state)), weight=0.01)

# Stack N shooting nodes → the OCP
problem = crocoddyl.ShootingProblem(x0, [running_model]*N, running_model)

# FDDP solver: feasibility-driven DDP (handles infeasible warm-starts)
solver = crocoddyl.SolverFDDP(problem)
solver.solve([x0]*N, [np.zeros(12)]*N)  # warm-start from standing
```

每个 FDDP 迭代都会执行一次向后 Riccati 传递（第 3.4 节中的 $O(N)$ 递归），然后进行前向线搜索，以确保满足动态性 - “可行性驱动”部分意味着即使在早期迭代，它也不会产生违反接触约束的轨迹。对于 50 个节点的范围，典型的求解需要 5-20 次迭代，在现代笔记本电脑 CPU 上以 50-100 Hz 的重新规划速率运行。

输出是扭矩 前馈 轨迹加上每个节点的时变反馈增益 $K_k$ — 正是轨迹跟踪的 $u_k = u^{\text{ff}}_k - K_k (x_k - \bar{x}_k)$ 结构。机器人执行第一个扭矩命令，重新测量其状态，移动轨迹并重新求解。这是带有 DDP 引擎而不是 QP 引擎的 MPC。

**为什么对腿式机器人进行 DDP，而不是多次射击？** 腿式机器人驱动不足，接触和断开接触，并且飞行阶段较短，您需要快速找到解决方案。 DDP 的向后传递是 $O(N)$，没有大小为 $N$ 的矩阵分解，当您有 12 个状态和 100 Hz 的 50 节点水平时，这一点很重要。对于同一问题，使用通用 NLP 求解器进行多次射击每次迭代的速度会慢 10-100 倍。

该库是生产级的：它已用于在实时实验中控制 Solo 四足动物、Talos 人形机器人和 Tiago 移动机械臂。如果您想看到基于 DDP 的非线性 MPC 在真实硬件上运行，Crocoddyl 是参考实现。

#### 转变：为什么 RL 正在取代 DDP/MPC 进行人形运动

尽管基于 DDP 的 MPC 在数学上很优雅，但如果你看看 2025-2026 年当前一代人形机器人的动力来源——Unitree H1、Tesla Optimus、Figure 02、Boston Dynamics Atlas（电动机器人）——控制堆栈不是 DDP。它是从神经网络学习到的策略，通常通过强化学习 (RL) 进行模拟训练，并通过域随机化在硬件上进行零样本部署。

这是一次真正的政权更迭，值得理解为什么会发生。

**1. DDP 需要明确的联系时间表； RL 发现接触时间。**

DDP 需要您指定每只脚接触的*时间*。对于四足动物小跑来说，这很简单——四个阶段，固定时间。对于在不平坦的地形上行走、推车或从推力中恢复的人形机器人来说，接触序列是解决方案的一部分，而不是输入的一部分。 DDP 可以通过互补约束或混合整数公式来处理可变的接触时间，但这会将平滑的 OCP 转变为组合的 OCP。强化学习并不关心——策略通过模拟中的反复试验隐式地学习接触，没有显式的模式枚举。

**2.模型差距是真实存在的，RL 通过在差距上进行训练来作弊。**

DDP 的动力学模型（通常是具有简化接触的刚体动力学）在一些重要方面是错误的。变速箱间隙、电缆拉伸、脚变形、执行器带宽限制、传感器延迟。 DDP 为您提供错误模型的最佳计划，而反馈项 $-K_k(x_k - \bar{x}_k)$ 只能纠正这么多。强化学习在模拟器中进行训练，您可以“选择”要包含的物理特性 - 您可以在训练期间添加随机运动滞后、脚滑、质量变化和传感器噪声。由此产生的政策之前已经看到了差距并学会了弥补。它不是经典意义上的“最佳”，但它很强大。

**3.感知集成在 RL 中是自然而然的，在 MPC 中是固定的。**

人形机器人穿过门口或踏上盒子需要将视觉、本体感觉和脚部接触融合到单个控制决策中。在 MPC 管道中，这通常意味着：运行感知模块来提取高度图或成本图，将其输入脚步规划器，将脚步输入轨迹优化器，将轨迹输入全身控制器——一系列显式优化问题，每个问题都有自己的假设和故障模式。在强化学习管道中，观察向量可以包括高度图编码、关节状态、基本速度和先前的动作，并且策略学习从像素到端到端扭矩的映射。中间表征（脚步声、CoM 轨迹）消失。这降低了工程复杂性并消除了链式优化器的复合错误。

**4.部署：一次前向传递与优化循环。**

在运行时，强化学习策略是单个神经网络前向传递——在 GPU 或板载加速器上通常为 0.1–0.5 毫秒，延迟是确定性的。即使采用 FDDP 优化，DDP 在 CPU 上也需要 2-20 毫秒的优化，并且求解时间根据热启动与最优值的距离而变化。对于以 500+ Hz 联合控制运行的 50 自由度人形机器人，延迟预算很紧张。你正在与状态估计、感知和沟通共享它。

**5.训练的痛苦被摊销。**

支持 MPC 的反驳是，它不需要训练——你写下动态和成本，它就有效。强化学习需要数周的 GPU 模拟训练、仔细的奖励塑造、域随机化调整以及模拟到真实的验证。这是一笔巨大的前期成本。但对于您将向数千个单位提供相同保单的产品（Optimus、Atlas、H1）来说，前期成本是摊销的。 MPC 的原型制作速度更快；大规模部署 RL 的成本更低。

**DDP/MPC 仍然获胜的地方（目前）：**

这并不是说基于 DDP 的控制已经过时。它在以下领域仍然占主导地位：

- 接触模式是已知且简单的（四足动物，固定步态运动）。
- 该任务需要精确的约束满足（具有严格公差的工业操作）。
- 环境结构化，模型良好（工厂车间、实验台）。
- 您需要可解释的故障模式——违反约束的 MPC 具有明确的优化意义；输出危险的大扭矩的强化学习策略是一个需要调试的黑匣子。

而且界限正在变得模糊。一些最佳结果将两者结合起来：RL 策略提出参考轨迹，DDP/MPC 层通过约束保证跟踪它。这大致就是波士顿动力公司对其 Spot 控制器的描述。 RL 处理“做什么”（接触策略、步态选择），MPC 处理“如何做”（关节限制下的扭矩计算）。

**底线：** 控制的历史是从手动调整 (PID) 到基于模型的最优 (LQR) 再到约束在线优化 (MPC) 的稳步前进。第四幕现在在人形机器人中上演，是用从观察到行动的学习映射来替换整个堆栈（模型、优化器、约束）。从哲学上讲，它比 LQR 更接近 PID：运行时没有显式模型，没有在线优化，只是当前状态的函数。不同的是，PID的函数是三个增益，而RL的函数是几百万个参数。

---

## 4. 风景

|方法|每步的 QP / NLP|动力满意度|约束处理|典型用途|
|----------|---------------------|-----------------------|---------------------|-------------|
|**LTV-MPC**（单线性化）|1 个 QP|无法保证，误差随着时间的推移而增加|$U$ 的线性约束|缓慢的过程，轻微的非线性|
|**SQP**（完全收敛）|2–10 个 QP|在公差范围内|每个 QP 中的线性约束|具有中等非线性的中速系统|
|**RTI**（1 SQP 迭代/步骤）|1 个 QP|随着时间的推移而改善，而不是一步到位|与SQP相同|自动驾驶、无人机、快速嵌入式NMPC|
|**多次拍摄**|1 NLP（SQP 或 IP）|精确收敛|Full — 路径约束、终端约束|化学过程、火箭着陆、腿式运动|
|**DDP / iLQR**|0 QP（Riccati 通过）|精确收敛|出身贫寒；约束的增广拉格朗日|轨迹优化、机器人运动规划|

---

## 5. 场地现在在哪里

非线性 MPC 的前沿在于使其更快并处理更困难的问题：

**学习动力学。** 不要从第一原理推导 $f(x, u)$，而是将神经网络与数据相匹配。网络的雅可比行列式输入 SQP 或多重射击求解器。这是基于模型的 RL 的标准，并且越来越多地用于工业 MPC，其中第一原理建模的成本很高。

**基于采样的 MPC (MPPI)。** 对于非线性或非平滑而无法进行基于梯度的优化（接触、混合动力学）的系统，模型预测路径积分控制会对数千个随机控制序列进行采样，在 GPU 上并行模拟它们，并按成本对它们进行加权。没有渐变。没有 QP。只是暴力模拟+指数加权。用于激进的自动驾驶和一些腿式机器人控制器。

**嵌入式优化。** 像 acados、Forces Pro 和 HPIPM 这样的解算器可以在嵌入式 ARM 处理器上在一毫秒内解决来自多重射击公式的 NLP，适用于具有 5-10 个状态和 10-50 个步骤范围的系统。这就是非线性 MPC 在无人机和小型机器人上变得实用的原因。

**非凸约束处理。** 最困难的问题——避障（非凸可行集）、接触动力学（互补约束）、混合系统（模式切换）——仍然部分开放。凸松弛、混合整数公式和基于采样的方法各自覆盖了部分空间，但没有通用的解决方案。

---

## 6. 带走什么

如果您已经按照此存储库的流程进行操作 — PID → LQR → 线性 MPC → 非线性 MPC — 弧线如下：

1. **PID** 在系统简单并且可以凭感觉调整时起作用。
2. **LQR** 在您拥有良好的线性模型且约束宽松时有效。它为您提供可证明的最优性和有保证的稳定性裕度。
3. **线性 MPC**（压缩 QP）在约束很重要时起作用。它将动态问题简化为在线解决的 QP。
4. **非线性 MPC** 在线性模型不够好时起作用。它用单次 QP 换取迭代：SQP 循环、多次射击或非线性动力学上类似 Riccati 的向后传递。

这一进程中的每一步都增加了现实性和计算性。 PID可以忽略不计。 LQR 是一种矩阵求解。线性 MPC 是每步一个 QP。非线性 MPC 是每个步骤的多个 QP 或完整的 NLP。

选择在此阶梯上停止的位置取决于三件事：被控对象 实际上的非线性程度、控制循环必须运行的速度以及稍微次优（线性化非线性 被控对象）的成本是否高于额外计算的成本。

---

## 7. 参考文献

1. **Diehl, M.、Bock, H.G.、Schlöder, J.P.、Findeisen, R.、Nagy, Z. 和 Allgöwer, F. (2002)。**“由微分代数方程控制的过程的实时优化和非线性模型预测控制。” *过程控制杂志。* — RTI 方案：每个时间步进行一次 SQP 迭代。

2. **Gros, S.、Zanon, M.、Quirynen, R.、Bemporad, A. 和 Diehl, M. (2020)。**“从线性到非线性 MPC：通过实时迭代弥合差距。” *国际控制杂志。* — 线性到非线性 MPC 转换策略的调查。

3. **雅各布森，D.H. 和梅恩，D.Q. (1970).** *微分动态规划。* Elsevier。 — 最初的 DDP：向后 Riccati 传递非线性动力学。

4. **Tassa, Y.、Mansard, N. 和 Todorov, E. (2014)。**“控制限制微分动态规划”。 *IEEE ICRA.* — iLQR，对控件进行框约束；广泛应用于机器人领域。

5. **Rawlings, J.B.、Mayne, D.Q. 和 Diehl, M. (2017)。** *模型预测控制：理论、计算和设计。* Nob Hill。 — 第 8-9 章全面介绍非线性 MPC。

6. **比格勒，L.T. (2010).** *非线性编程：化学过程的概念、算法和应用。* SIAM。 — 动态优化的 SQP 和内点方法的权威参考。

7. **Verschueren, R.、Frison, G.、Kouzoupis, D.、Frey, J.、van Duijkeren, N.、Zanelli, A.、Novoselnik, B.、Albin, T.、Quirynen, R. 和 Diehl, M. (2022)。**“acados — 用于快速嵌入式最优控制的模块化开源框架。” *数学编程计算。* — 许多现代嵌入式 NMPC 背后的求解器框架。

8. **Williams, G.、Aldrich, A. 和 Theodorou, E.A. (2017).**“模型预测路径积分控制：从理论到并行计算。” *《制导、控制和动力学杂志》。* — MPPI：具有 GPU 加速功能的基于采样的非线性 MPC。

9. **Kouzoupis, D.、Frison, G.、Zanelli, A. 和 Diehl, M. (2018)。**“非线性模型预测控制二次规划算法的最新进展。” *越南数学杂志。* — QP 求解器如何适应 NMPC 中的 SQP 子问题。

---

*本文档完成了 `Controllers-from-PID-to-QP_MPC` 存储库中的控制器演化弧。从 `pid_explorer.html`（经典控制）开始，继续通过 `lqr_explorer.html`（最优控制）、`servo_qp_mpc.html`（约束线性 MPC）以及本文档的非线性前沿。对于 LP → QP → LQR 优化层次结构，请参阅 `from_lp_to_qp_to_lqr.md`。有关使用 LQR 和 MPC 进行轨迹跟踪的信息，请参阅 `trajectory_tracking_lqr_mpc.md`。*
