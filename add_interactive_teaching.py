#!/usr/bin/env python3
"""给每个互动仿真器加入儿童可读说明、公式翻译和面试问答。"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Guide:
    summary: str
    analogy: str
    steps: str
    formula: str
    interview: str
    debug: str


PAGES = {
    "pid_explorer.html": Guide(
        "PID 就像洗澡时调水温：冷了加热，冷很久再多加一点，变化太快就提前收手。",
        "P 看现在差多少，I 记过去一直差多少，D 看误差变化有多快。",
        "先选纯 P，再切到 PD、PI、PID；每次只动一个滑块，看曲线和极点怎样变。",
        "u=Kp·e+Ki·∫e+Kd·de/dt：动作 = 当前误差的份量 + 过去误差的积累 + 误差变化速度的份量。",
        "问：P、I、D 分别做什么？答：P 立即纠偏，I 消除长期小误差，D 提前刹车；三者都过大时可能带来超调、噪声或不稳定。",
        "先查反馈正负号，再查饱和和采样，最后一次只改一个增益。",
    ),
    "servo_motor_pid.html": Guide(
        "这页把 PID 放到真实电机的电阻、电感、惯量和电压上限里。",
        "像推一辆有重量、轮胎摩擦和最大力气限制的小车，想多用力也不能超过电源。",
        "先选温和 PID，再增加负载或减小电压上限，观察抗积分饱和是否阻止冲过头。",
        "电机公式把电压变成电流、电流变成转矩、转矩再让转子加速；PID 只负责决定此刻给多少电压。",
        "问：仿真 PID 为什么不能直接证明真机稳定？答：模型没有完整包含摩擦、延迟、噪声、温升和机械间隙，真机还要限幅与安全验证。",
        "依次查单位、转矩方向、电压限幅、积分状态和采样周期。",
    ),
    "lqr_explorer.html": Guide(
        "LQR 像给多个愿望打分：位置误差、速度、电流和用电量谁更重要，由 Q、R 权重告诉它。",
        "不是手工猜四个反馈增益，而是先说“我更怕偏远，还是更怕用力太猛”。",
        "从平衡预设开始，只改一个 Q 或 R；看自动算出的 K 和响应怎样改变。",
        "J=∫(xᵀQx+uᵀRu)dt：总分 = 状态偏差罚分 + 控制动作罚分；LQR 找总罚分最小的反馈。",
        "问：Q、R 变大分别怎样？答：某个 Q 变大表示更讨厌对应状态误差；R 变大表示更舍不得用控制量，动作通常更温和。",
        "先查状态顺序和单位，再查 Q/R 缩放、可控性和 Riccati 求解结果。",
    ),
    "servo_qp_mpc.html": Guide(
        "QP-MPC 像下棋前看几步，而且每一步都不能撞墙、超电压或超电流。",
        "它会规划一串动作，但只做第一步；下一次测量后再重新计划。",
        "先运行默认约束，再把电压上限收紧，对比 LQR 想做什么、QP-MPC 实际允许做什么。",
        "最小化预测误差和动作代价，同时满足每一步的电压、电流边界；这就是带约束的二次规划。",
        "问：约束不生效时 MPC 与 LQR 有什么关系？答：在线性二次问题里，预测足够长且没有约束卡住时，两者会非常接近。",
        "先看问题是否可行，再查预测模型、约束单位、采样周期和求解器停止状态。",
    ),
    "zero_effect_explorer.html": Guide(
        "零点像推小车的位置：车的脾气没变，但刚开始可能更快，甚至先往反方向动。",
        "右半平面零点像从船尾侧面推船，船头可能先朝反方向摆一下。",
        "从无零点开始，再一次加入一个左半平面或右半平面零点，盯住响应最初方向。",
        "传递函数分子为零的位置叫零点；它主要塑造输入怎样激发系统的瞬态。",
        "问：右半平面零点为什么麻烦？答：它造成逆响应和速度上限，不能靠稳定控制器完美取消。",
        "先核对输入输出方向，再看零点在哪个半平面，最后检查是否误做极零抵消。",
    ),
    "adrc_explorer.html": Guide(
        "ADRC 像边走边猜风力，再把风的影响抵消。",
        "它把摩擦、负载和模型误差放进一个“总捣乱”盒子，由 ESO 来估计。",
        "先比较 PID 与 ADRC 的扰动恢复，再提高观测器带宽，看恢复变快时噪声是否也变大。",
        "控制动作约等于任务需要的动作减去估计扰动；ESO 用测量误差不断修正自己的猜测。",
        "问：观测器带宽越大越好吗？答：不是；更快通常也更容易放大测量噪声和离散误差。",
        "先查输入增益符号，再看 ESO 估计是否合理，最后检查噪声与采样。",
    ),
    "observer_explorer.html": Guide(
        "观测器像只看位置也能猜速度的侦探。",
        "模型先预测，传感器再告诉它猜错多少，它用误差把估计拉回来。",
        "先遮住一个状态，再移动观测器极点；比较真实曲线与估计曲线。",
        "下一次估计 = 模型预测 + L×测量误差；L 决定纠错速度。",
        "问：观测器极点为什么通常比控制极点快？答：估计应先跟上控制，但太快会放大噪声，所以不是越快越好。",
        "先查可观性和测量矩阵，再查状态顺序、单位和观测器极点。",
    ),
    "sysid_explorer.html": Guide(
        "系统辨识像轻推一辆未知重量的小车，再从它的反应猜参数。",
        "要让小车充分展示脾气，输入不能一直不动；拟合数据和考试数据也要分开。",
        "先生成激励和训练数据，再用另一段数据验证，不要只看训练误差。",
        "选择参数，让模型预测与真实输出之间的误差平方和尽量小。",
        "问：为什么训练拟合好仍可能是坏模型？答：可能过拟合、激励不足或验证数据分布不同，必须留出独立数据。",
        "先查时间戳和单位，再查激励范围、数据泄漏、模型阶次和残差。",
    ),
    "sensor_bandwidth_explorer.html": Guide(
        "传感器带宽像眼睛刷新速度：看得慢，控制器收到的就是迟到消息。",
        "用慢相机拍快风扇可能看错方向；控制器增益再大也补不回没看到的信息。",
        "逐步降低传感器带宽，观察测量落后和闭环振荡风险。",
        "传感器相当于测量通道里的额外动态，会衰减快速变化并增加相位延迟。",
        "问：能否靠提高控制增益补偿慢传感器？答：通常不行，还可能把噪声和相位滞后放大到不稳定。",
        "先测传感器幅相响应，再查滤波、采样率、时间戳和通信延迟。",
    ),
    "root_locus_explorer.html": Guide(
        "根轨迹像看一群点随着音量旋钮 K 转动时在地图上搬家。",
        "极点走到右半平面就像小球越滚越远，表示系统不稳定。",
        "从小 K 开始慢慢增加，只看闭环极点怎样移动以及何时穿过稳定边界。",
        "特征方程 1+K·G(s)=0 决定每个 K 对应的闭环极点位置。",
        "问：根轨迹主要回答什么？答：一个反馈增益变化时，闭环极点怎样移动，从而怎样改变稳定、速度和振荡。",
        "先核对开环极点零点，再查反馈符号和 K 范围。",
    ),
    "lead_lag_explorer.html": Guide(
        "超前像提前转弯，滞后像上坡时慢慢多加一点力。",
        "极点和零点的先后位置决定它是在关键频率补相位还是补低频增益。",
        "一次只移动一个极点或零点，先看相位裕度，再看阶跃速度和稳态误差。",
        "补偿器用一对极点零点重新分配不同频率的增益和相位。",
        "问：超前和滞后各解决什么？答：超前主要增加相位裕度和速度，滞后主要增加低频增益、减小稳态误差。",
        "先查极点零点顺序，再看交越频率、相位裕度和高频噪声。",
    ),
    "pole_placement_explorer.html": Guide(
        "极点配置像把系统的几个‘自然脾气点’拖到你希望的位置。",
        "点放得更左通常更快，但像要求小车瞬间刹停，会需要更大力并放大噪声。",
        "先拖一个目标极点，再看自动算出的反馈 K；不要一开始把所有极点放得极快。",
        "选择 K，让 A-BK 的特征值等于目标极点。",
        "问：为什么不能把极点放到无限左？答：理论上更快，实际会导致大控制量、饱和、噪声放大和模型误差敏感。",
        "先查可控性，再查状态顺序、目标极点和控制量峰值。",
    ),
}


STYLE = """<style id="cn-learning-style">
.cn-learning{position:fixed;top:58px;left:12px;right:auto;z-index:2147483000;width:min(560px,calc(100vw - 24px));max-height:calc(100vh - 76px);overflow:auto;border:1px solid #2383e2;border-radius:10px;background:#eef7ff;color:#183b56;font:14px/1.7 system-ui,-apple-system,sans-serif;box-shadow:0 12px 38px rgba(0,0,0,.22)}
.cn-learning:not([open]){width:auto;overflow:visible}.cn-learning summary{cursor:pointer;font-weight:750;padding:9px 12px;list-style:none}.cn-learning summary::-webkit-details-marker{display:none}.cn-learning .cn-body{padding:0 16px 14px}.cn-learning b{color:#1269aa}.cn-learning h3{font-size:15px;margin:12px 0 4px}.cn-learning p{margin:6px 0}.cn-learning ol{padding-left:20px}.cn-learning code{font-family:ui-monospace,monospace}
.cn-learning h3{padding-top:9px;border-top:1px solid color-mix(in srgb,currentColor 18%,transparent)}.cn-learning h3:first-of-type{border-top:0;padding-top:0}.cn-learning li{margin:5px 0}.cn-learning .cn-check{padding:9px 11px;border-radius:8px;background:color-mix(in srgb,#2383e2 9%,transparent)}
body[data-theme="night"] .cn-learning,.dark .cn-learning{background:#102534;color:#d8efff;border-color:#58a6ff}.dark .cn-learning b,body[data-theme="night"] .cn-learning b{color:#82c8ff}
@media(max-width:640px){.cn-learning{top:52px;left:6px;right:auto;width:calc(100vw - 12px);max-height:calc(100vh - 62px)}}
</style>"""


def card(guide: Guide) -> str:
    return f'''<details class="cn-learning"><summary>📘 本页怎么学（点开）</summary><div class="cn-body">
<h3>1. 这页学完要会什么</h3>
<p><b>先记一句话：</b>{guide.summary}</p>
<p>看完后，你至少应该能做到三件事：说清本页解决什么问题；知道先动哪个控件、再看哪条曲线；能用自己的话解释一个核心公式。暂时不要求背完整推导。</p>

<h3>2. 先用生活里的事情理解</h3>
<p><b>生活类比：</b>{guide.analogy}</p>
<p><b>类比怎样对应：</b>“想达到的结果”对应目标值，“机器现在的情况”对应测量或状态，“你决定推多大力”对应控制量，“机器不能超过的力气”对应电压、电流或速度限制。</p>

<h3>3. 动手前先猜一次</h3>
<p>在拖动滑块前，先猜一猜：把参数调大以后，响应会更快、变慢、超调更多，还是控制量更大？先有预测，再看图验证，才容易真正记住。</p>
<ol>
  <li><b>恢复起点：</b>先选默认或温和预设，避免多个参数一起变化。</li>
  <li><b>只改一个：</b>{guide.steps}</li>
  <li><b>先看结果：</b>观察输出是否靠近目标，有没有超调、振荡或反方向运动。</li>
  <li><b>再看代价：</b>检查电压、电流、控制量和约束是否变得更大。</li>
</ol>

<h3>4. 公式怎样一字一句读</h3>
<p>{guide.formula}</p>
<ol>
  <li>先读等号左边：这一行最终要算的是谁？</li>
  <li>再读右边：每一项分别代表目标、误差、状态、权重还是限制？</li>
  <li>把字母换成当前页面显示的小数字，并带上单位。</li>
  <li>最后检查结果是否超过机器真正能做到的范围。</li>
</ol>

<h3>5. 图上应该先看哪里</h3>
<p>第一眼看目标线和实际输出是否靠近；第二眼看有没有冲过头或持续振荡；第三眼看控制电压、电流或控制量有没有碰到上限。零极点图中，连续系统的极点跑到右半平面通常表示不稳定。</p>

<h3>6. 面试可能会怎样问</h3>
<p>{guide.interview}</p>
<p><b>推荐回答顺序：</b>先说它解决的现实问题，再说核心做法，然后说适用条件和一个失败模式。最后补一句你会用什么曲线、指标或测试来验证。</p>

<h3>7. 结果不对时怎样排查</h3>
<p>{guide.debug}</p>
<ol>
  <li>确认目标值、测量值和反馈方向没有弄反。</li>
  <li>确认单位一致，例如弧度与角度、秒与毫秒没有混用。</li>
  <li>确认执行器没有进入饱和，采样周期也没有设得过慢。</li>
  <li>回到默认预设，一次只恢复或改变一个参数。</li>
</ol>

<h3>8. 离开本页前自测</h3>
<div class="cn-check">不用看文字，试着回答：这个方法像生活中的什么？哪个参数最值得先动？调大后你预测曲线怎样变化？它在什么条件下可能失败？能答出这四个问题，再进入下一页。</div>

<p><b>证据边界：</b>本页展示的是教学仿真，只能说明当前模型和参数下的现象，不能直接证明真实电机或机器人已经稳定运行。</p>
</div></details>'''


def replace_or_insert(text: str, name: str, guide: Guide) -> str:
    style_pattern = re.compile(r'<style id="cn-learning-style">.*?</style>', re.S)
    text = style_pattern.sub(STYLE, text, count=1) if style_pattern.search(text) else text.replace("</head>", STYLE + "\n</head>", 1)
    card_pattern = re.compile(r'<details class="cn-learning".*?</details>', re.S)
    new_card = card(guide)
    if card_pattern.search(text):
        text = card_pattern.sub(new_card, text, count=1)
    else:
        text = re.sub(r"(<body\b[^>]*>)", r"\1\n" + new_card, text, count=1, flags=re.I)
    return text


def main() -> None:
    root = Path(__file__).resolve().parent
    for name, guide in PAGES.items():
        path = root / name
        old = path.read_text(encoding="utf-8")
        new = replace_or_insert(old, name, guide)
        if new != old:
            path.write_text(new, encoding="utf-8")
            print(f"更新: {name}")
        else:
            print(f"已就绪: {name}")


if __name__ == "__main__":
    main()
