#!/usr/bin/env python3
"""为每篇控制理论 Markdown 注入小学生也能读懂的教学入口和面试问答。"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from teaching_profiles import profile_for


ROOT = Path(__file__).resolve().parent
START = "<!-- zero-baseline-teaching:start -->"
END = "<!-- zero-baseline-teaching:end -->"
SKIP = {
    "README.md",
    "README_cn.md",
    "AGENTS.md",
    "CLAUDE.md",
    "diagram_check.md",
    "project_curriculum_plan.md",
}


def render(filename: str) -> str:
    p = profile_for(filename)
    terms = "\n".join(
        f"> [!note]- 小词卡：`{term}`\n> **它是什么意思：**{meaning}。看到它时先读中文意思，不必先背英文。\n"
        for term, meaning in p.terms
    ).rstrip()
    interviews = (
        ("这个知识点解决什么问题？", p.problem),
        ("为什么不用更简单的方法就好？", p.why),
        ("核心公式怎样用普通话解释？", p.formula),
        ("它在什么条件下才靠谱？", p.conditions),
        ("结果不对时，第一步怎样排查？", p.debug),
    )
    qa = "\n\n".join(
        f"### 问题 {index}：{question}\n\n**参考答案：**{answer}"
        for index, (question, answer) in enumerate(interviews, start=1)
    )
    return f"""{START}

> [!summary] 小学生先记这一句话
> {p.summary}

## 先别看公式：把它想成生活里的事情

{p.analogy}

## 用很小的数字先试一次

{p.numbers}

> [!tip] 做题顺序
> 先找“目标是多少”，再找“现在是多少”，算出差多少；然后检查机器最多能做多大动作。不要一上来背字母。

## 公式翻译器：公式其实在说什么

{p.formula}

读公式时按这个顺序：

1. 先读等号左边：这一步到底要算谁？
2. 再读等号右边：用了哪些已知量？
3. 把每个字母换成当前数字和单位。
4. 最后问一句：结果有没有超过电压、电流、速度等真实限制？

{terms}

## 本知识点常见面试问题与答案

面试时先用一句生活语言回答，再补公式和工程限制。不要只背名词。

{qa}

> [!warning] 事实边界
> 本页互动图和计算属于教学仿真，只能说明当前模型与参数下的现象，不能直接证明真实电机或机器人已经稳定运行。

{END}"""


def inject(source: str, filename: str) -> str:
    block = render(filename)
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if pattern.search(source):
        return pattern.sub(block, source, count=1)
    match = re.search(r"^# .+$", source, re.M)
    if not match:
        if filename == "questions.md":
            source = "# 控制理论常见面试问题\n\n" + source
            match = re.search(r"^# .+$", source, re.M)
        else:
            raise ValueError(f"{filename}: 缺少一级标题")
    return source[: match.end()] + "\n\n" + block + source[match.end():]


def content_files() -> list[Path]:
    return [p for p in sorted(ROOT.glob("*.md")) if p.name not in SKIP]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    changed = 0
    for path in content_files():
        old = path.read_text(encoding="utf-8")
        new = inject(old, path.name)
        if new != old:
            changed += 1
            if args.write:
                path.write_text(new, encoding="utf-8")
        print(f"{'更新' if new != old else '已就绪'}: {path.name}")
    print(f"pages={len(content_files())} changed={changed} write={args.write}")
    return 0 if args.write or changed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
