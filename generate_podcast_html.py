#!/usr/bin/env python3
"""Generate self-contained HTML pages from markdown podcast scripts."""

import html
import sys
from pathlib import Path

TEMPLATE = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<script src="https://cdn.jsdelivr.net/npm/marked@5.1.2/marked.min.js"></script>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css">
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js"></script>
<style>
:root {{
  --bg: #0d1117;
  --surface: #161b22;
  --border: #30363d;
  --text: #e6edf3;
  --text-secondary: #8b949e;
  --accent: #58a6ff;
  --font: 'Segoe UI', system-ui, -apple-system, sans-serif;
  --mono: 'Cascadia Code', 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
  --orange: #f0883e;
}}

* {{ box-sizing: border-box; margin: 0; padding: 0; }}

body {{
  background: var(--bg);
  color: var(--text);
  font-family: var(--font);
  line-height: 1.7;
  min-height: 100vh;
}}

.back-bar {{
  padding: 16px 24px;
  border-bottom: 1px solid var(--border);
  background: var(--surface);
  position: sticky;
  top: 0;
  z-index: 10;
}}
.back-bar a {{
  color: var(--accent);
  text-decoration: none;
  font-size: 0.85rem;
  font-weight: 600;
}}
.back-bar a:hover {{ text-decoration: underline; }}

#content {{
  max-width: 820px;
  margin: 0 auto;
  padding: 32px 24px 80px;
}}

#content h1 {{
  font-size: 1.8rem;
  font-weight: 700;
  margin: 24px 0 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--border);
  letter-spacing: -0.5px;
}}
#content h2 {{
  font-size: 1.35rem;
  font-weight: 600;
  margin: 28px 0 10px;
  color: #f0f6fc;
}}
#content h3 {{
  font-size: 1.1rem;
  font-weight: 600;
  margin: 22px 0 8px;
  color: #c9d1d9;
}}
#content p {{
  margin: 8px 0 14px;
  color: var(--text);
  font-size: 0.92rem;
}}
#content ul, #content ol {{
  margin: 8px 0 14px;
  padding-left: 24px;
  color: var(--text);
  font-size: 0.92rem;
}}
#content li {{ margin: 4px 0; }}
#content strong {{ color: #f0f6fc; }}
#content em {{ color: #d2d9e0; }}
#content code {{
  font-family: var(--mono);
  font-size: 0.82rem;
  background: var(--surface);
  padding: 2px 6px;
  border-radius: 4px;
  border: 1px solid var(--border);
  color: var(--orange);
}}
#content pre {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 16px;
  overflow-x: auto;
  margin: 12px 0 18px;
}}
#content pre code {{
  background: none;
  border: none;
  padding: 0;
  color: var(--text);
  font-size: 0.78rem;
}}
#content blockquote {{
  border-left: 3px solid var(--accent);
  padding: 8px 16px;
  margin: 12px 0 18px;
  background: rgba(88,166,255,0.06);
  border-radius: 0 6px 6px 0;
  color: var(--text-secondary);
}}
#content blockquote p {{ color: inherit; }}
#content a {{ color: var(--accent); text-decoration: none; }}
#content a:hover {{ text-decoration: underline; }}
#content hr {{
  border: none;
  border-top: 1px solid var(--border);
  margin: 24px 0;
}}
#content table {{
  border-collapse: collapse;
  width: 100%;
  margin: 12px 0 18px;
  font-size: 0.85rem;
}}
#content th, #content td {{
  border: 1px solid var(--border);
  padding: 8px 12px;
  text-align: left;
}}
#content th {{ background: var(--surface); font-weight: 600; }}
#content img {{ max-width: 100%; border-radius: 6px; }}

.learning-card {{
  margin: 20px 0 28px;
  padding: 16px;
  border: 1px solid color-mix(in srgb, var(--accent) 45%, var(--border));
  border-radius: 10px;
  background: rgba(88,166,255,0.07);
}}
.learning-card h2 {{ margin-top: 0 !important; color: var(--accent) !important; }}
.learning-card ol {{ margin-bottom: 0 !important; }}
.formula-card {{
  margin: -2px 0 18px;
  padding: 9px 12px;
  border-left: 3px solid var(--orange);
  background: rgba(240,136,62,0.08);
  color: var(--text-secondary);
  font-size: .84rem;
}}

.loading {{
  text-align: center;
  padding: 60px 0;
  color: var(--text-secondary);
}}
</style>
</head>
<body>

<div class="back-bar">
  <a href="index.html">&larr; 返回控制器导航页</a>
</div>

<div id="content">
  <div class="loading">正在加载中文内容&hellip;</div>
</div>

<script type="text/markdown" id="md-source">
{content}
</script>

<script>
const md = document.getElementById('md-source').textContent;
var mathBlocks = [];
var p = md;
// Protect display math $$...$$ from markdown parsing
p = p.replace(/\\$\\$([\\s\\S]*?)\\$\\$/g, function(m) {{
  mathBlocks.push(m);
  return '@@@MATH' + (mathBlocks.length - 1) + '@@@';
}});
// Protect inline math $...$
p = p.replace(/\\$([^$]+)\\$/g, function(m) {{
  mathBlocks.push(m);
  return '@@@MATH' + (mathBlocks.length - 1) + '@@@';
}});
var html = marked.parse(p);
// Restore math blocks
html = html.replace(/@@@MATH(\\d+)@@@/g, function(m, idx) {{
  return mathBlocks[parseInt(idx)];
}});
document.getElementById('content').innerHTML = html;
renderMathInElement(document.getElementById('content'), {{
  delimiters: [
    {{left: '$$', right: '$$', display: true}},
    {{left: '$', right: '$', display: false}}
  ],
  throwOnError: false
}});

const guide = document.createElement('section');
guide.className = 'learning-card';
guide.innerHTML = `<h2>小学生也能懂：怎样使用这一页</h2>
<ol>
<li><strong>先看生活类比：</strong>把电机想成小车、秋千或水龙头，先明白它想做什么。</li>
<li><strong>再算小数字：</strong>先用 1、2、3 这样的小数字算一次，不要一开始背字母。</li>
<li><strong>最后看公式：</strong>先读等号左边“要算谁”，再把右边每个字母换成中文和单位。</li>
<li><strong>动手操作：</strong>从温和预设开始，一次只改一个参数，先猜结果再看曲线。</li>
<li><strong>面试回答：</strong>先说解决什么问题、怎样做、有什么限制，再补公式。</li>
<li><strong>别夸大：</strong>网页仿真只说明当前模型，不能代替真实电机或机器人验证。</li>
</ol>`;
const firstHeading = document.querySelector('#content h1');
if (firstHeading) firstHeading.insertAdjacentElement('afterend', guide);

document.querySelectorAll('#content .katex-display').forEach((formula) => {{
  const card = document.createElement('div');
  card.className = 'formula-card';
  card.innerHTML = '<strong>公式翻译卡：</strong>把公式当成一句话。先问“等号左边要算谁”，再把右边每个字母换成中文和当前数字。最后检查单位是否一样、结果有没有超过电压或电流上限。公式不是咒语，它只是把前面的生活动作写得更准确。';
  formula.insertAdjacentElement('afterend', card);
}});
</script>

</body>
</html>'''


def extract_title(md_text, fallback):
    """Extract title from first H1 line (# Title), stripping the '# ' prefix."""
    for line in md_text.splitlines():
        stripped = line.strip()
        if stripped.startswith('# ') and not stripped.startswith('## '):
            return stripped[2:].strip()
    return fallback


def main():
    script_dir = Path(__file__).resolve().parent

    # Files to skip (not deep-dive content)
    skip = {'README.md', 'README_cn.md', 'AGENTS.md', 'CLAUDE.md', 'diagram_check.md', 'project_curriculum_plan.md'}

    md_files = sorted(script_dir.glob('*.md'))
    count = 0

    for md_path in md_files:
        if md_path.name in skip:
            continue

        html_path = md_path.with_suffix('.html')

        md_text = md_path.read_text(encoding='utf-8')

        # Escape </script> and <!-- in the markdown to keep the embedding safe
        safe_content = md_text.replace('</script>', '<\\/script>').replace('<!--', '<\\!--')

        # Derive title from first H1 line, fall back to filename stem
        title = extract_title(md_text, md_path.stem)

        html_text = TEMPLATE.format(title=html.escape(title), content=safe_content)

        html_path.write_text(html_text, encoding='utf-8')
        print(f'Wrote: {html_path.name}')
        count += 1

    print(f'\n{count} HTML files generated.')


if __name__ == "__main__":
    main()
