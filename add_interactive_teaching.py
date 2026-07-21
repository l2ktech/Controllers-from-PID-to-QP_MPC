#!/usr/bin/env python3
"""Add the same Chinese learning contract to every interactive simulator."""
from pathlib import Path

PAGES = {
    "servo_motor_pid.html": "从电机物理参数开始；先用温和预设，再一次只改变一个 PID 增益。它解决电机位置跟踪与电压饱和问题，基于线性直流电机模型；饱和、噪声和模型误差会限制结论。",
    "lqr_explorer.html": "先选“平衡”预设，再调 Q（状态误差代价）与 R（控制量代价），不要直接猜 K。它把多状态权衡写成二次代价，并在模型正确、状态可得、约束不活跃时适用。",
    "servo_qp_mpc.html": "先运行阶跃参考，再故意收紧电压或电流上限。它解决 LQR 指令超出执行器能力的问题：每个采样时刻求带盒约束的二次规划，只执行第一步；依赖模型、采样周期和求解时间。",
    "zero_effect_explorer.html": "从无零点的预设开始，逐个加入左半平面或右半平面零点，观察响应先后方向。它解释传递函数分子如何塑造瞬态；右半平面零点是物理限制，控制器不能消掉它。",
    "adrc_explorer.html": "先比较 PID 与 ADRC 的扰动恢复，再提高观测器带宽看噪声代价。它把未知项合成总扰动并由 ESO 估计；模型增益符号、测量噪声和带宽选择是关键边界。",
    "observer_explorer.html": "先让部分状态不可测，再改变观测器极点；比较估计值与真实状态。它解决“不能直接测全状态”问题，依据可观测性与线性模型；过快观测器会放大噪声。",
    "sysid_explorer.html": "先生成激励、拟合简单模型，再留出验证数据检查误差。它从输入输出数据得到模型；只有足够激励、数据质量和结构选择合理时才可信。",
    "sensor_bandwidth_explorer.html": "逐步降低传感器带宽，比较相位滞后与闭环响应。它解释测量链为何限制可实现带宽；噪声、延迟和未建模动态不能靠提高增益消除。",
    "root_locus_explorer.html": "放置极点/零点后缓慢提高 K，观察闭环极点路径。它把增益变化与稳定性联系起来，适用于单参数线性反馈；多变量与硬约束需转向状态空间和优化方法。",
    "lead_lag_explorer.html": "一次移动一个零点或极点，先看相位裕度再看速度。超前补偿补相位，滞后补低频增益；它基于频域线性模型，不能绕过饱和和非最小相位限制。",
    "pole_placement_explorer.html": "拖动目标极点或调 K，检查极点是否全在左半平面。它直接指定线性闭环特征值，需要系统可控；极点过快会放大控制量和噪声。",
    "pid_explorer.html": "从 P、PD、PI 到 PID 依次启用；每次只改变一个增益并观察极点与阶跃响应。它以误差为输入，适合低阶、单回路、模型不完整的场景；饱和和时延要求额外处理。",
}

STYLE = """<style id=\"cn-learning-style\">.cn-learning{margin:12px auto;max-width:1180px;padding:12px 16px;border:1px solid #2383e2;border-radius:9px;background:#eef7ff;color:#183b56;font:14px/1.6 system-ui,-apple-system,sans-serif}.cn-learning b{color:#1269aa}.cn-learning summary{cursor:pointer;font-weight:700}@media(prefers-color-scheme:dark){.cn-learning{background:#102534;color:#d8efff;border-color:#58a6ff}.cn-learning b{color:#82c8ff}}</style>"""

def card(file: str, usage: str) -> str:
    return f'''<details class="cn-learning" open><summary>中文使用说明：这一页在讲什么、怎样操作</summary>
<p><b>操作顺序：</b>{usage}</p>
<p><b>为什么提出／解决什么：</b>控制器不是为了“算得更复杂”，而是为了在速度、误差、能耗、稳定性与物理限制之间做可解释的取舍。</p>
<p><b>模型与数学：</b>先确认图中采用的是线性化模型还是数据模型；公式中左边是待求量，右边是状态、误差、权重或约束。先代入单位和数值，再判断是否满足模型假设。</p>
<p><b>适用条件、局限与关系：</b>仿真只验证此页的模型和参数，不能替代真实硬件验证。PID 是误差反馈起点，LQR 是无约束状态反馈，QP-MPC 在此基础上显式处理约束；其它页面用于补齐观测、辨识、频域和极零点直觉。</p>
</details>'''

def main() -> None:
    root = Path(__file__).resolve().parent
    for name, usage in PAGES.items():
        path = root / name
        text = path.read_text(encoding="utf-8")
        if 'id="cn-learning-style"' in text:
            continue
        text = text.replace("</head>", STYLE + "\n</head>", 1)
        text = text.replace("<body>", "<body>\n" + card(name, usage), 1)
        path.write_text(text, encoding="utf-8")
        print(f"updated: {name}")

if __name__ == "__main__":
    main()
