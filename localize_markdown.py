#!/usr/bin/env python3
"""Translate Markdown prose line-by-line without changing its document structure."""
from __future__ import annotations

import argparse, json, re, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
CJK = re.compile(r"[\u4e00-\u9fff]")
EN = re.compile(r"[A-Za-z]")
TOKEN = re.compile(r"`[^`]*`|\$[^$\n]+\$|https?://[^\s)]+")
PREFIX = re.compile(r"^(\s{0,3}#{1,6}\s+|\s*(?:[-*+]\s+|\d+\.\s+|>\s+))")
TABLE_DIVIDER = re.compile(r"^\s*\|?(?:\s*:?-{3,}:?\s*\|)+\s*$")

# These are control-engineering terms for which a literal general-purpose
# translation is misleading (for example, ``plant`` becomes a factory).
GLOSSARY = {
    "integral action": "积分作用",
    "integrator": "积分器",
    "control effort": "控制量",
    "actuator saturation": "执行器饱和",
    "saturation": "饱和",
    "integrator windup": "积分饱和",
    "anti-windup": "抗积分饱和",
    "windup": "积分饱和",
    "winds up": "发生积分饱和",
    "wound-up": "已发生积分饱和的",
    "unwind": "释放积分累积",
    "unwinding": "释放积分累积",
    "plant": "被控对象",
    "observer": "观测器",
    "nominal": "标称",
    "steady-state": "稳态",
    "receding horizon": "滚动时域",
    "closed-loop": "闭环",
    "open-loop": "开环",
    "state feedback": "状态反馈",
    "feedforward": "前馈",
}
GLOSSARY_RE = re.compile("|".join(re.escape(k) for k in sorted(GLOSSARY, key=len, reverse=True)), re.I)

def protect(text: str):
    items=[]
    def put_glossary(m):
        items.append(GLOSSARY[m.group(0).lower()])
        return f"ZZTOKEN{len(items)-1}ZZ"
    text = GLOSSARY_RE.sub(put_glossary, text)
    def put(m): items.append(m.group(0)); return f"ZZTOKEN{len(items)-1}ZZ"
    return TOKEN.sub(put, text), items

def restore(text: str, items: list[str]):
    for i, item in enumerate(items): text=text.replace(f"ZZTOKEN{i}ZZ",item)
    return text

def translate(text: str) -> str:
    q=urlencode({"client":"gtx","sl":"en","tl":"zh-CN","dt":"t","q":text})
    for attempt in range(3):
        try:
            with urlopen(f"https://translate.googleapis.com/translate_a/single?{q}",timeout=30) as r:
                return "".join(x[0] for x in json.loads(r.read().decode())[0])
        except Exception:
            if attempt == 2: raise
            time.sleep(attempt+1)

def prose(text: str) -> str:
    safe,items=protect(text)
    return restore(translate(safe),items)

def localize_line(line: str) -> str:
    """Translate only natural language on one Markdown line.

    Keeping line boundaries is deliberate: Markdown lists, tables, paragraph breaks,
    and code fences are document structure, not text for a translator to rearrange.
    """
    ending = "\n" if line.endswith("\n") else ""
    body = line[:-1] if ending else line
    if not body.strip() or CJK.search(body) or not EN.search(body) or TABLE_DIVIDER.match(body):
        return line
    prefix = PREFIX.match(body)
    if prefix:
        return prefix.group(0) + prose(body[prefix.end():]) + ending
    # Translate table cells individually so pipes remain Markdown syntax.
    if "|" in body:
        return "|".join(prose(part) if EN.search(part) else part for part in body.split("|")) + ending
    return prose(body) + ending

def localize(source: str) -> str:
    out=[]; jobs=[]; fence=False; display=False
    for line in source.splitlines(keepends=True):
        plain=line.strip()
        if plain.startswith("```"):
            out.append(line); fence=not fence; continue
        if not fence and plain.startswith("$$"):
            out.append(line)
            if plain.count("$$")%2: display=not display
            continue
        if fence or display:
            out.append(line)
        else:
            jobs.append((len(out), line))
            out.append(None)
    # Translation requests are independent after tokens are protected.  A small
    # pool keeps a long chapter practical while preserving the original order.
    with ThreadPoolExecutor(max_workers=6) as pool:
        for (idx, _), translated in zip(jobs, pool.map(lambda job: localize_line(job[1]), jobs)):
            out[idx] = translated
    return "".join(out)

def main():
    p=argparse.ArgumentParser(); p.add_argument("files",nargs="+",type=Path); p.add_argument("--write",action="store_true"); a=p.parse_args()
    for path in a.files:
        old=path.read_text(encoding="utf-8"); new=localize(old)
        print(json.dumps({"file":path.name,"changed":new!=old},ensure_ascii=False))
        if a.write and new!=old: path.write_text(new,encoding="utf-8")
if __name__=="__main__": main()
