#!/usr/bin/env python3
"""Inline zero-baseline Chinese guides into every standalone controller page."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
START, END = "<!-- teaching:start -->", "<!-- teaching:end -->"

TOPICS = {
    "pid": ("PID：用现在、累计和变化趋势缩小误差", "u=Kp·e+Ki∫e·dt+Kd·de/dt"),
    "lqr": ("LQR：把状态偏差和控制用力写成代价", "J=∫(xᵀQx+uᵀRu)dt，u=-Kx"),
    "mpc": ("MPC：预测未来并在约束内选第一步", "min ½UᵀHU+fᵀU，s.t. l≤GU≤u"),
    "observer": ("观测器：用模型和测量补全看不见的状态", "x̂_dot=Ax̂+Bu+L(y-Cx̂)"),
    "identification": ("系统辨识：从输入输出数据获得近似模型", "θ̂=arg min||Y-Φθ||²"),
    "root": ("根轨迹：增益变化时闭环极点的路线", "1+K·G(s)=0"),
    "zero": ("零点：会改变响应方向和速度的结构", "G(s)=K(s-z)/D(s)"),
    "adrc": ("自抗扰控制：估计并补偿总扰动", "u=(u₀-f̂)/b₀"),
    "h_infinity": ("H∞：为模型不确定性控制最坏情况放大", "||T||∞<γ"),
    "default": ("控制理论：把目标、测量和约束连接成可验证的闭环", "e=r-y，u=C(e)"),
}

RUNTIME = r'''<script data-controller-teaching="1">
(()=>{const p=window.__TEACHING__;if(!p)return;document.documentElement.lang='zh-CN';document.title=p.title;
const s=document.createElement('style');s.textContent='.teaching-guide{max-width:980px;margin:18px auto;padding:18px;border:1px solid #5c96db;border-radius:12px;background:rgba(47,118,208,.10);color:inherit}.teaching-guide h2{margin:0 0 8px}.teaching-guide-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:9px}.teaching-guide article,.formula-card{padding:10px;border:1px solid rgba(120,160,210,.45);border-radius:8px}.teaching-guide h3,.formula-card h3{margin:0 0 5px;font-size:1rem}.teaching-guide p,.formula-card p{margin:0;font-size:.9rem;line-height:1.65}.formula-card{margin:10px auto;max-width:980px;background:rgba(230,150,40,.10);border-left:4px solid #e4962a}';document.head.append(s);
const labels=[['怎样使用','use'],['为什么会被提出','why'],['它解决什么问题','problem'],['它基于什么模型和假设','model'],['它的数学原理是什么','math'],['适用条件与局限','limits'],['它和其他方法的关系','relation']];const g=document.createElement('section');g.className='teaching-guide';g.dataset.learningGuide='1';g.innerHTML='<h2>新手导航｜'+p.title+'</h2><div class="teaching-guide-grid"></div>';const grid=g.querySelector('div');labels.forEach(([l,k])=>{const a=document.createElement('article'),h=document.createElement('h3'),b=document.createElement('p');h.textContent=l;b.textContent=p[k];a.append(h,b);grid.append(a)});(document.getElementById('content')||document.body).prepend(g);
const add=()=>[...document.querySelectorAll('.katex-display,.katex')].filter(x=>!x.closest('.formula-card')&&!x.dataset.zhFormula).forEach((x,i)=>{if(x.parentElement?.closest('.katex-display')&&x.classList.contains('katex'))return;x.dataset.zhFormula='1';const c=document.createElement('aside');c.className='formula-card';c.dataset.formulaCard='1';c.innerHTML='<h3>公式怎么读</h3><p><b>当前公式：</b>'+((x.textContent||p.formula).replace(/</g,'&lt;')).slice(0,180)+'</p><p><b>为什么出现：</b>'+p.problem+'</p><p><b>模型和假设：</b>'+p.model+'</p><p><b>怎样观察：</b>'+p.use+'</p><p><b>局限：</b>'+p.limits+'</p><p><b>与其他方法：</b>'+p.relation+'</p>';(x.closest('.katex-display')||x).insertAdjacentElement('afterend',c)});add();addEventListener('load',add,{once:true});setTimeout(add,100)})();
</script>'''

def profile(name):
    key=next((k for k in TOPICS if k!='default' and k in name.lower()),'default')
    topic,formula=TOPICS[key]
    return {"title":topic,"formula":formula,
      "use":"先选择推荐预设或从第一节开始；一次只改一个参数，观察曲线、数值和提示的变化。",
      "why":"工程师需要在跟踪速度、误差、扰动、噪声、算力和执行器上限之间做可解释的取舍。",
      "problem":f"本页用{topic}把抽象的控制目标拆成可观察、可计算的输入、状态和输出。",
      "model":"页面示例基于有限维模型、给定采样步长和显示的参数；仿真结果不等于真实硬件表现。",
      "math":f"核心关系是 {formula}。先确认每个符号、单位和方向，再看它如何改变控制输入或预测。",
      "limits":"模型失配、传感器噪声、延迟、量化、饱和、快速非线性或不可行约束都会改变结果，必须单独验证。",
      "relation":"PID 从误差出发；状态反馈利用模型状态；LQR 以二次代价选反馈；MPC 在预测优化中显式处理约束。"}

def main():
    for page in ROOT.glob('*.html'):
        source=page.read_text(encoding='utf-8')
        start,end=source.find(START),source.find(END)
        payload=START+'\n<script data-controller-teaching="1">window.__TEACHING__='+json.dumps(profile(page.name),ensure_ascii=False).replace('</','<\\/')+';</script>\n'+RUNTIME+'\n'+END
        if start>=0 and end>start: source=source[:start]+payload+source[end+len(END):]
        else: source=re.sub(r'</body\s*>',lambda _:payload+'\n</body>',source,count=1,flags=re.I)
        source=re.sub(r'<html(?:\s+lang=["\'][^"\']*["\'])?', '<html lang="zh-CN"',source,count=1,flags=re.I)
        page.write_text(source,encoding='utf-8')
    print(json.dumps({'pages':len(list(ROOT.glob('*.html')))},ensure_ascii=False))
if __name__=='__main__': main()
