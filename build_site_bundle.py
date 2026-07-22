#!/usr/bin/env python3
"""把仓库根目录的独立 HTML 页面打包成单文件互动站点。"""

from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent

PAGE_BRIDGE = r"""
<script>
(() => {
  const localPage = href => {
    if (!href || /^(?:https?:|mailto:|tel:|javascript:|#)/i.test(href)) return null;
    const clean = href.split('#', 1)[0].split('?', 1)[0].replace(/^\.\//, '');
    if (!/\.html?$/i.test(clean)) return null;
    try { return decodeURIComponent(clean); } catch (error) { return clean; }
  };

  document.addEventListener('click', event => {
    const link = event.target.closest?.('a[href]');
    const page = localPage(link?.getAttribute('href'));
    if (!page || window.parent === window) return;
    event.preventDefault();
    window.parent.postMessage({ type: 'controller-navigate', page }, '*');
  });

  window.addEventListener('message', event => {
    if (event.data?.type !== 'notionnext-theme') return;
    const theme = event.data.theme === 'dark' ? 'night' : 'day';
    if (typeof window.setTheme === 'function') {
      window.setTheme(theme, { persist: true });
      return;
    }
    document.documentElement.classList.toggle('dark', theme === 'night');
    document.documentElement.classList.toggle('light', theme === 'day');
    if (document.body) document.body.dataset.theme = theme;
  });

  // 向外层壳上报本页真实内容高度，用于逐层撑高
  const measure = () => {
    const doc = document.documentElement;
    const body = document.body;
    if (!doc || !body) return 0;
    const rect = body.getBoundingClientRect();
    return Math.ceil(
      Math.max(
        body.scrollHeight,
        body.offsetHeight,
        rect.bottom - rect.top,
        doc.offsetHeight
      )
    );
  };
  const report = () => {
    if (window.parent === window) return;
    const height = measure();
    if (height > 0) {
      window.parent.postMessage({ type: 'viewer-content-height', height }, '*');
    }
  };
  if (typeof ResizeObserver !== 'undefined') {
    const observer = new ResizeObserver(report);
    observer.observe(document.documentElement);
    if (document.body) observer.observe(document.body);
  }
  window.addEventListener('load', report);
  window.addEventListener('resize', report);
  document.fonts?.ready?.then(report).catch(() => {});
  report();
})();
</script>
""".strip()


def inject_bridge(source: str) -> str:
    marker = "</body>"
    if marker in source.lower():
        index = source.lower().rfind(marker)
        return source[:index] + PAGE_BRIDGE + "\n" + source[index:]
    return source + "\n" + PAGE_BRIDGE + "\n"


def encoded_pages(output: Path) -> dict[str, str]:
    pages: dict[str, str] = {}
    for path in sorted(ROOT.glob("*.html")):
        if path.resolve() == output.resolve():
            continue
        source = inject_bridge(path.read_text(encoding="utf-8"))
        pages[path.name] = base64.b64encode(source.encode("utf-8")).decode("ascii")
    if "index.html" not in pages:
        raise RuntimeError("缺少站点入口 index.html")
    return pages


def render_bundle(pages: dict[str, str]) -> str:
    page_json = json.dumps(pages, ensure_ascii=True, separators=(",", ":"))
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>控制器学习站：从 PID 到 QP-MPC</title>
<style>
*{{box-sizing:border-box}}
:root{{--bg:#f6f7f9;--surface:#fff;--border:#d9dde3;--text:#25262b;--muted:#6b7280;--accent:#2383e2;--active:rgba(35,131,226,.14)}}
body[data-theme="night"]{{--bg:#0f0f1a;--surface:#1a1a2e;--border:#333360;--text:#d0d0e0;--muted:#8888aa;--accent:#4cc9f0;--active:rgba(76,201,240,.18)}}
html,body{{margin:0;width:100%;min-height:100%;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{min-height:100vh;display:grid;grid-template-rows:48px auto}}
header{{display:flex;align-items:center;gap:8px;padding:0 10px;border-bottom:1px solid var(--border);background:var(--surface)}}
button{{height:32px;border:1px solid var(--border);border-radius:7px;background:transparent;color:var(--text);padding:0 10px;cursor:pointer}}
button:hover,button.active{{border-color:var(--accent);background:var(--active);color:var(--accent)}}
#page-title{{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:13px;color:var(--muted)}}
.spacer{{flex:1}}
.theme-switch{{display:flex;gap:2px;padding:2px;border:1px solid var(--border);border-radius:18px}}
.theme-switch button{{height:26px;border:0;border-radius:14px;padding:0 9px;font-size:12px}}
#viewer{{display:block;width:100%;height:100%;border:0;background:var(--surface)}}
@media(max-width:520px){{#page-title{{display:none}}header{{gap:5px;padding:0 6px}}button{{padding:0 8px}}}}
</style>
</head>
<body data-theme="day">
<main>
  <header>
    <button type="button" id="home">主页</button>
    <button type="button" id="back" aria-label="返回上一页">返回</button>
    <span id="page-title">index.html</span>
    <span class="spacer"></span>
    <div class="theme-switch" role="group" aria-label="配色切换">
      <button type="button" data-theme-option="day" class="active">日间</button>
      <button type="button" data-theme-option="night">夜间</button>
    </div>
  </header>
  <iframe id="viewer" title="控制器互动页面" allowfullscreen></iframe>
</main>
<script>
const PAGES={page_json};
const THEME_KEY='controllersTheme';
const viewer=document.getElementById('viewer');
const pageTitle=document.getElementById('page-title');
let currentPage='index.html';
let currentTheme='day';

function decodePage(encoded){{
  const bytes=Uint8Array.from(atob(encoded),char=>char.charCodeAt(0));
  return new TextDecoder().decode(bytes);
}}

function normalizePage(value){{
  const clean=String(value||'').split('#',1)[0].split('?',1)[0].replace(/^\.\//,'');
  try{{return decodeURIComponent(clean)}}catch(error){{return clean}}
}}

function sendTheme(){{
  viewer.contentWindow?.postMessage({{type:'notionnext-theme',theme:currentTheme==='night'?'dark':'light'}},'*');
}}

let viewerHeight=0;
function reportHeight(){{
  if(window.parent===window)return;
  const header=document.querySelector('header');
  const headerHeight=header?header.getBoundingClientRect().height:48;
  const total=Math.ceil(headerHeight+viewerHeight);
  if(total>0)window.parent.postMessage({{type:'quartz-embed-height',height:total}},'*');
}}
function setViewerHeight(height){{
  if(!(height>0))return;
  viewerHeight=height;
  viewer.style.height=height+'px';
  reportHeight();
}}

function setTheme(theme,{{persist=true,notify=false}}={{}}){{
  currentTheme=theme==='night'||theme==='dark'?'night':'day';
  document.body.dataset.theme=currentTheme;
  document.querySelectorAll('[data-theme-option]').forEach(button=>{{
    button.classList.toggle('active',button.dataset.themeOption===currentTheme);
  }});
  if(persist){{try{{localStorage.setItem(THEME_KEY,currentTheme)}}catch(error){{}}}}
  sendTheme();
  if(notify&&window.parent!==window){{
    window.parent.postMessage({{type:'controller-theme-change',theme:currentTheme==='night'?'dark':'light'}},'*');
  }}
}}

function navigate(page,{{push=true}}={{}}){{
  const next=normalizePage(page);
  if(!PAGES[next])return false;
  currentPage=next;
  pageTitle.textContent=next;
  viewerHeight=0;
  viewer.srcdoc=decodePage(PAGES[next]);
  if(push)history.pushState({{page:next}},'',`#${{encodeURIComponent(next)}}`);
  return true;
}}

viewer.addEventListener('load',sendTheme);
document.getElementById('home').addEventListener('click',()=>navigate('index.html'));
document.getElementById('back').addEventListener('click',()=>history.back());
document.querySelectorAll('[data-theme-option]').forEach(button=>{{
  button.addEventListener('click',()=>setTheme(button.dataset.themeOption,{{notify:true}}));
}});

window.addEventListener('message',event=>{{
  if(event.source===viewer.contentWindow&&event.data?.type==='viewer-content-height'){{
    setViewerHeight(event.data.height);
    return;
  }}
  if(event.source!==viewer.contentWindow&&event.source!==window.parent)return;
  if(event.data?.type==='controller-navigate')navigate(event.data.page);
  if(event.data?.type==='controller-theme-change')setTheme(event.data.theme,{{notify:true}});
  if(event.data?.type==='notionnext-theme')setTheme(event.data.theme,{{persist:true}});
}});

window.addEventListener('popstate',event=>navigate(event.state?.page||normalizePage(location.hash.slice(1))||'index.html',{{push:false}}));
window.addEventListener('storage',event=>{{if(event.key===THEME_KEY&&event.newValue)setTheme(event.newValue,{{persist:false}})}});

try{{currentTheme=localStorage.getItem(THEME_KEY)||'day'}}catch(error){{currentTheme='day'}}
setTheme(currentTheme,{{persist:false}});
const initial=normalizePage(location.hash.slice(1))||'index.html';
history.replaceState({{page:PAGES[initial]?initial:'index.html'}},'',location.href);
navigate(PAGES[initial]?initial:'index.html',{{push:false}});
</script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    pages = encoded_pages(output)
    output.write_text(render_bundle(pages), encoding="utf-8")
    print(json.dumps({"output": str(output), "pages": len(pages), "bytes": output.stat().st_size}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
