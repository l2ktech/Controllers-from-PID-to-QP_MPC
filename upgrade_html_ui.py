#!/usr/bin/env python3
"""统一给所有 HTML 加中文界面、术语说明和浅色/深色背景切换。"""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
STYLE_START = "<!-- universal-cn-ui-style:start -->"
STYLE_END = "<!-- universal-cn-ui-style:end -->"
SCRIPT_START = "<!-- universal-cn-ui-script:start -->"
SCRIPT_END = "<!-- universal-cn-ui-script:end -->"

TRANSLATIONS = {
    "Disturbance": "扰动",
    "Observer": "状态观测器",
    "Luenberger State Estimation": "龙伯格状态估计",
    "Pole Placement": "极点配置",
    "Eigenvalue Design": "特征值设计",
    "Sensor Bandwidth": "传感器带宽",
    "System Identification": "系统辨识",
    "Black-Box Modeling": "黑箱建模",
    "Zero Effect": "零点效应",
    "2nd-Order Systems": "二阶系统",
    "Brushed DC Motor": "有刷直流电机",
    "Position Control": "位置控制",
    "Step Response": "阶跃响应",
    "Pole-Zero Map": "零极点图",
    "Poles & Zeros": "极点与零点",
    "Parameters": "参数",
    "Controller": "控制器",
    "Plant": "被控对象",
    "Reference": "目标值",
    "Response": "响应",
    "Position": "位置",
    "Velocity": "速度",
    "Speed": "速度",
    "Voltage": "电压",
    "Current": "电流",
    "Time": "时间",
    "Settings": "设置",
    "Preset": "预设",
    "Presets": "预设",
    "Balanced": "平衡",
    "Aggressive": "激进",
    "Conservative": "保守",
    "Run": "运行",
    "Pause": "暂停",
    "Reset": "重置",
    "Start": "开始",
    "Stop": "停止",
    "Clear": "清空",
    "Apply": "应用",
    "Back": "返回",
    "Home": "主页",
    "Light": "浅色",
    "Dark": "深色",
    "Theme": "背景配色",
    "Stable": "稳定",
    "Unstable": "不稳定",
    "Open Loop": "开环",
    "Closed Loop": "闭环",
    "No Control": "无控制",
    "Noise": "噪声",
    "Model": "模型",
    "True State": "真实状态",
    "Estimated State": "估计状态",
    "Training Data": "训练数据",
    "Validation Data": "验证数据",
    "Bandwidth": "带宽",
    "Phase Margin": "相位裕度",
    "Gain Margin": "增益裕度",
}

TERM_HELP = {
    "PID": "比例-积分-微分控制：根据现在、过去和变化速度纠正误差。",
    "LQR": "线性二次型调节器：在状态误差和控制用力之间寻找最小总代价。",
    "LQI": "带积分状态的 LQR：让长期误差也进入优化。",
    "MPC": "模型预测控制：向前预测多步，每次只执行第一步。",
    "QP": "二次规划：目标里有平方项、同时可以带约束的优化问题。",
    "ADRC": "自抗扰控制：估计总扰动后主动抵消。",
    "ESO": "扩张状态观测器：用来估计状态和总扰动。",
    "CARE": "连续时间代数 Riccati 方程。",
    "DARE": "离散时间代数 Riccati 方程。",
    "ODE": "常微分方程：描述量随时间怎样变化。",
    "LHP": "左半平面，连续系统极点在这里通常表示会衰减。",
    "RHP": "右半平面，极点在这里通常不稳定；零点在这里会带来逆响应限制。",
    "RK4": "四阶 Runge-Kutta 数值积分方法。",
}

STYLE = f"""{STYLE_START}
<style id="universal-cn-ui-style">
:root{{--universal-bg:#f6f7f9;--universal-surface:#fff;--universal-text:#25262b;--universal-muted:#667085;--universal-border:#d0d5dd;--universal-accent:#1677c8}}
html[data-universal-theme="night"]{{--universal-bg:#0f1117;--universal-surface:#191d27;--universal-text:#e6edf3;--universal-muted:#9aa4b2;--universal-border:#354052;--universal-accent:#58a6ff;color-scheme:dark}}
html[data-universal-theme="day"]{{color-scheme:light}}
html[data-universal-theme="day"],html[data-universal-theme="day"] body,body[data-theme="day"]{{--bg:var(--universal-bg);--surface:var(--universal-surface);--surface2:#eef2f6;--text:var(--universal-text);--text-dim:var(--universal-muted);--border:var(--universal-border);background-color:var(--universal-bg);color:var(--universal-text)}}
html[data-universal-theme="night"],html[data-universal-theme="night"] body,body[data-theme="night"]{{--bg:var(--universal-bg);--surface:var(--universal-surface);--surface2:#222938;--text:var(--universal-text);--text-dim:var(--universal-muted);--border:var(--universal-border);background-color:var(--universal-bg);color:var(--universal-text)}}
#universal-cn-toolbar{{position:static;display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-start;width:100%;max-width:100%;margin:0 0 8px;padding:6px;border:1px solid var(--universal-border);border-radius:10px;background:var(--universal-surface);box-shadow:none;font:13px/1.2 system-ui,-apple-system,sans-serif}}
#universal-cn-toolbar button{{appearance:none;border:1px solid var(--universal-border);border-radius:8px;padding:7px 9px;background:var(--universal-surface);color:var(--universal-text);cursor:pointer;font:inherit}}
#universal-cn-toolbar button:hover,#universal-cn-toolbar button[aria-pressed="true"]{{border-color:var(--universal-accent);color:var(--universal-accent)}}
#universal-term-help{{position:fixed;inset:0;z-index:2147483647;display:none;place-items:center;padding:18px;background:rgba(0,0,0,.55);font:14px/1.65 system-ui,-apple-system,sans-serif}}
#universal-term-help.open{{display:grid}}
#universal-term-help .term-card{{width:min(680px,100%);max-height:85vh;overflow:auto;border:1px solid var(--universal-border);border-radius:14px;padding:18px;background:var(--universal-surface);color:var(--universal-text);box-shadow:0 18px 60px rgba(0,0,0,.35)}}
#universal-term-help h2{{margin:0 0 8px;font-size:20px}}#universal-term-help p{{margin:5px 0}}#universal-term-help strong{{color:var(--universal-accent)}}#universal-term-help .close{{float:right}}
@media(max-width:640px){{#universal-cn-toolbar{{gap:4px;margin-bottom:6px;padding:5px}}#universal-cn-toolbar button{{padding:6px 7px;font-size:12px}}}}
</style>
{STYLE_END}"""


def script_block() -> str:
    translations = json.dumps(TRANSLATIONS, ensure_ascii=False)
    terms = json.dumps(TERM_HELP, ensure_ascii=False)
    return f"""{SCRIPT_START}
<script id="universal-cn-ui-script">
(() => {{
  const THEME_KEY = 'controllersTheme';
  const translations = {translations};
  const termHelp = {terms};
  const skipped = new Set(['SCRIPT','STYLE','CODE','PRE','TEXTAREA','KBD']);

  function translateTextNode(node) {{
    if (!node?.parentElement || skipped.has(node.parentElement.tagName)) return;
    const raw = node.nodeValue || '';
    const compact = raw.trim();
    if (!compact || !translations[compact]) return;
    node.nodeValue = raw.replace(compact, translations[compact]);
  }}

  function translate(root = document.body) {{
    if (!root) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(translateTextNode);
    root.querySelectorAll?.('[aria-label],[title],[placeholder]').forEach(el => {{
      for (const attr of ['aria-label','title','placeholder']) {{
        const value = el.getAttribute(attr);
        if (translations[value]) el.setAttribute(attr, translations[value]);
      }}
    }});
    root.querySelectorAll?.('button,label,summary,h1,h2,h3,.section-title,.plot-label').forEach(el => {{
      const found = Object.keys(termHelp).filter(term => new RegExp('(^|[^A-Za-z])' + term + '([^A-Za-z]|$)').test(el.textContent || ''));
      if (found.length && !el.title) el.title = found.map(term => term + '：' + termHelp[term]).join('\\n');
    }});
  }}

  function setTheme(theme, persist = true) {{
    const value = theme === 'night' || theme === 'dark' ? 'night' : 'day';
    document.documentElement.dataset.universalTheme = value;
    document.documentElement.classList.toggle('dark', value === 'night');
    document.documentElement.classList.toggle('light', value === 'day');
    if (document.body) document.body.dataset.theme = value;
    document.querySelectorAll('[data-universal-theme]').forEach(btn => btn.setAttribute('aria-pressed', String(btn.dataset.universalTheme === value)));
    if (persist) {{ try {{ localStorage.setItem(THEME_KEY, value); }} catch (error) {{}} }}
    if (typeof window.setTheme === 'function' && window.setTheme !== setTheme) {{
      try {{ window.setTheme(value, {{ persist }}); }} catch (error) {{}}
    }}
  }}

  function buildTools() {{
    if (document.getElementById('universal-cn-toolbar')) return;
    const toolbar = document.createElement('div');
    toolbar.id = 'universal-cn-toolbar';
    toolbar.setAttribute('aria-label', '页面工具');
    toolbar.innerHTML = '<button type="button" data-universal-theme="day">☀️ 浅色背景</button><button type="button" data-universal-theme="night">🌙 深色背景</button><button type="button" data-open-terms>英文缩写说明</button>';
    const sidebar = document.querySelector('.sidebar, .left-panel');
    const backBar = document.querySelector('.back-bar');
    if (sidebar) sidebar.prepend(toolbar);
    else if (backBar) backBar.insertAdjacentElement('afterend', toolbar);
    else document.body.prepend(toolbar);
    const help = document.createElement('div');
    help.id = 'universal-term-help';
    help.innerHTML = '<section class="term-card" role="dialog" aria-modal="true" aria-label="英文缩写说明"><button type="button" class="close">关闭</button><h2>英文缩写说明</h2><p>这些缩写是行业通用名字，所以保留字母，同时给出中文解释：</p>' + Object.entries(termHelp).map(([term, explanation]) => '<p><strong>' + term + '</strong>：' + explanation + '</p>').join('') + '</section>';
    document.body.appendChild(help);
    toolbar.addEventListener('click', event => {{
      const button = event.target.closest('button');
      if (button?.dataset.universalTheme) setTheme(button.dataset.universalTheme);
      if (button?.hasAttribute('data-open-terms')) help.classList.add('open');
    }});
    help.addEventListener('click', event => {{ if (event.target === help || event.target.closest('.close')) help.classList.remove('open'); }});
  }}

  function start() {{
    buildTools();
    translate();
    let initial = 'day';
    try {{ initial = localStorage.getItem(THEME_KEY) || (matchMedia('(prefers-color-scheme: dark)').matches ? 'night' : 'day'); }} catch (error) {{}}
    setTheme(initial, false);
    const observer = new MutationObserver(records => records.forEach(record => {{
      record.addedNodes.forEach(node => {{
        if (node.nodeType === Node.TEXT_NODE) translateTextNode(node);
        else if (node.nodeType === Node.ELEMENT_NODE) translate(node);
      }});
    }}));
    observer.observe(document.body, {{ childList: true, subtree: true }});
  }}
  window.addEventListener('message', event => {{
    if (event.data?.type === 'notionnext-theme') setTheme(event.data.theme, false);
  }});
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
}})();
</script>
{SCRIPT_END}"""


def replace_block(source: str, start: str, end: str, replacement: str) -> str:
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    return pattern.sub(lambda _match: replacement, source, count=1) if pattern.search(source) else source


def upgrade(source: str) -> str:
    # 先替换静态可见文本；脚本中的动态文案由运行时翻译器处理。
    for english, chinese in TRANSLATIONS.items():
        source = re.sub(
            rf">(\s*){re.escape(english)}(\s*)<",
            lambda match: f">{match.group(1)}{chinese}{match.group(2)}<",
            source,
        )
    if STYLE_START in source:
        source = replace_block(source, STYLE_START, STYLE_END, STYLE)
    else:
        source = source.replace("</head>", STYLE + "\n</head>", 1)
    script = script_block()
    if SCRIPT_START in source:
        source = replace_block(source, SCRIPT_START, SCRIPT_END, script)
    else:
        source = source.replace("</body>", script + "\n</body>", 1)
    return source


def main() -> None:
    for path in sorted(ROOT.glob("*.html")):
        if path.name == "controllers-site-final.html":
            continue
        old = path.read_text(encoding="utf-8")
        new = upgrade(old)
        if new != old:
            path.write_text(new, encoding="utf-8")
            print(f"更新: {path.name}")
        else:
            print(f"已就绪: {path.name}")


if __name__ == "__main__":
    main()
