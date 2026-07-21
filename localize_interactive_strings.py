#!/usr/bin/env python3
"""Translate recurring user-visible labels without touching JavaScript identifiers."""
from pathlib import Path

PAGES = [
    "servo_motor_pid.html", "lqr_explorer.html", "servo_qp_mpc.html",
    "zero_effect_explorer.html", "adrc_explorer.html", "observer_explorer.html",
    "sysid_explorer.html", "sensor_bandwidth_explorer.html", "root_locus_explorer.html",
    "lead_lag_explorer.html", "pole_placement_explorer.html", "pid_explorer.html",
]

TEXT = {
    "Explorer": "探索器", "Motor Model": "电机模型", "Motor Parameters": "电机参数",
    "Parameters": "参数", "Performance": "性能", "Presets": "预设", "Reference": "参考输入",
    "Constraints": "约束", "Simulation": "仿真", "Settings": "设置", "Speed": "速度",
    "Position": "位置", "Velocity": "速度", "Current": "电流", "Voltage": "电压",
    "Amplitude": "幅值", "Frequency": "频率", "Horizon": "预测时域", "Iterations": "迭代次数",
    "Start": "开始", "Pause": "暂停", "Reset": "重置", "Running...": "运行中...",
    "Balanced": "平衡", "Slow": "慢", "Fast": "快", "Aggressive": "激进",
    "Open-Loop": "开环", "Closed-Loop": "闭环", "Step": "阶跃", "Square Wave": "方波",
    "Sine Wave": "正弦波", "Control Input": "控制输入", "Position Tracking": "位置跟踪",
    "Motor Shaft Position": "电机轴位置", "No constraints active": "当前没有激活约束",
    "constraint active": "个约束已激活", "constraints active": "个约束已激活",
    "QP horizon": "QP 预测时域", "Active bounds": "激活的边界", "QP iterations": "QP 迭代次数",
    "QP time": "QP 求解时间", "Cost": "代价", "Optimal Gains": "最优增益",
    "LQR Cost Weights": "LQR 代价权重", "PID Comparison": "PID 对比",
    "Overlay PID response": "叠加显示 PID 响应", "Overshoot %": "超调量 %",
    "Settle [s]": "调节时间 [s]", "SS Error %": "稳态误差 %",
    "Poles &amp; Zeros Explained": "极点与零点说明", "Interaction Mode": "交互方式",
    "Tune Gains K": "调节增益 K", "Place Poles": "配置极点", "Place Zeros": "配置零点",
    "Clear All": "全部清除", "Undo Last": "撤销上一步", "Root Locus": "根轨迹",
    "Lead / Lag": "超前 / 滞后", "Compensator": "补偿器", "Plant": "被控对象",
    "New Plant": "新建被控对象", "Reveal": "显示真实模型", "Fit Model": "拟合模型",
    "New Excitation": "重新生成激励", "Samples": "采样点数", "Structure": "模型结构",
    "Fit failed": "拟合失败", "Not fitted yet": "尚未拟合", "UNSTABLE": "不稳定",
    "SATURATED": "已饱和", "Cheap Control": "低控制代价", "Position Focus": "重视位置",
    "Expensive Ctrl": "高控制代价", "Heavy Damping": "高阻尼", "Fast Integrator": "快速积分", "Open-Loop Plant": "开环被控对象",
    "DC Motor Servo": "直流电机伺服", "Servo Motor": "伺服电机", "Controller": "控制器",
    "Quadratic Programming for Constrained Control": "用于受约束控制的二次规划",
    "Quadratic Programming": "二次规划", "Constrained Control": "受约束控制",
}

def main() -> None:
    root = Path(__file__).resolve().parent
    # Longest first avoids turning a longer phrase into a mixed-language fragment.
    for name in PAGES:
        path = root / name
        text = path.read_text(encoding="utf-8")
        original = text
        for english, chinese in sorted(TEXT.items(), key=lambda pair: len(pair[0]), reverse=True):
            text = text.replace(english, chinese)
        if text != original:
            path.write_text(text, encoding="utf-8")
            print(f"updated: {name}")

if __name__ == "__main__":
    main()
