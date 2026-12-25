#!/usr/bin/env python3
"""检查 skills/ 下 skill 的结构。只用标准库。

用法：python3 scripts/validate.py [仓库根目录]
有问题时逐条列出并以非零状态退出。
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

MAX_DESCRIPTION = 1024
MAX_LINES = 200


def parse_frontmatter(text):
    """读取顶层的 key: value。支持引号和 > | 多行写法，返回 (字段, 错误)。"""
    lines = text.splitlines()
    if not lines or lines[0].rstrip() != "---":
        return {}, ["SKILL.md 第一行必须是 ---（frontmatter 开头）"]
    end = next((i for i, l in enumerate(lines[1:], 1) if l.rstrip() == "---"), None)
    if end is None:
        return {}, ["frontmatter 没有结尾的 ---"]

    fields, errors, key = {}, [], None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t":
            if key is not None:
                fields[key].append(line.strip())
            continue
        match = re.match(r"([A-Za-z0-9_-]+):(?:\s+(.*))?$", line)
        if not match:
            errors.append(f"frontmatter 有一行看不懂：{line[:60]}")
            key = None
            continue
        key = match.group(1)
        fields[key] = [(match.group(2) or "").strip()]

    result = {}
    for name, parts in fields.items():
        first = parts[0]
        if re.fullmatch(r"[>|][+-]?\d?", first):
            value = " ".join(parts[1:])
        else:
            value = " ".join(p for p in parts if p)
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            elif name in ("name", "description") and re.search(r":\s| #", value):
                errors.append(f"{name} 含有“: ”或“ #”，YAML 会解析错，请加引号")
        result[name] = value.strip()
    return result, errors


def referenced_paths(text):
    """SKILL.md 里的相对链接，以及反引号里的 references/... 路径。"""
    paths = set()
    for target in re.findall(r"\]\(\s*<?([^)>\s]+)", text):
        if re.match(r"[A-Za-z][A-Za-z0-9+.-]*:|//|#", target):
            continue
        paths.add(unquote(re.split(r"[?#]", target)[0]))
    paths.update(re.findall(r"`(?:\./)?(references/[^`\s#]+)", text))
    return sorted(paths)


def check_skill(folder):
    errors = []
    skill_file = folder / "SKILL.md"
    if skill_file.is_file():
        text = skill_file.read_text(encoding="utf-8")
        fields, errors = parse_frontmatter(text)
        name = fields.get("name", "")
        if name != folder.name:
            errors.append(f"name 是“{name}”，应与文件夹名“{folder.name}”一致")
        description = fields.get("description", "")
        if not description:
            errors.append("description 缺失或为空")
        elif len(description) > MAX_DESCRIPTION:
            errors.append(f"description 有 {len(description)} 字符，上限 {MAX_DESCRIPTION}")
        count = len(text.splitlines())
        if count > MAX_LINES:
            errors.append(f"SKILL.md 有 {count} 行，上限 {MAX_LINES}")
        for path in referenced_paths(text):
            if not (folder / path).exists():
                errors.append(f"SKILL.md 提到的 {path} 不存在")
        summary = f"SKILL.md {count} 行，description {len(description)} 字符"
    else:
        errors.append("缺少 SKILL.md")
        summary = ""

    evals = folder / "evals" / "evals.json"
    if not evals.is_file():
        errors.append("缺少 evals/evals.json")
    else:
        try:
            json.loads(evals.read_text(encoding="utf-8"))
        except ValueError as exc:
            errors.append(f"evals/evals.json 解析失败：{exc}")
    return errors, summary


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    skills = root / "skills"
    folders = sorted(p for p in skills.iterdir() if p.is_dir()) if skills.is_dir() else []
    if not folders:
        print(f"失败：{skills} 下没有任何 skill", file=sys.stderr)
        return 1

    failed = 0
    for folder in folders:
        errors, summary = check_skill(folder)
        if errors:
            failed += 1
            for error in errors:
                print(f"失败 {folder.name}：{error}", file=sys.stderr)
        else:
            print(f"通过 {folder.name}：{summary}")
    print(f"共 {len(folders)} 个 skill，{failed} 个有问题")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
