"""Create research briefs and render user-authored UI sketches. Python 3.9+, offline."""
import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
from string import Template
import sys
from urllib.parse import urlsplit

ASSET = Path(__file__).resolve().parents[1] / "assets" / "board.html"
KINDS = ("实操", "看图", "文档", "用户材料")
ROLES = ("primary", "focus", "support", "nav")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def words(obj, *fields):
    require(isinstance(obj, dict), "应为对象")
    for key in fields:
        value = obj.get(key)
        require(isinstance(value, str) and value.strip(), f"缺少文本字段 {key}")


def items(obj, key, minimum=1):
    seq = obj.get(key)
    require(isinstance(seq, list) and len(seq) >= minimum, f"{key} 至少需要 {minimum} 项")
    return seq


def https(url):
    parsed = urlsplit(url)
    require(parsed.scheme == "https" and parsed.hostname and not parsed.username
            and not re.search(r'[\s\\<>"]', url), "来源需为有效 HTTPS 链接")


def draft(idea, topic):
    cue = topic or idea
    return {
        "idea": idea, "title": "", "job": "", "assumptions": "",
        "queries": [cue + " 操作流程 界面 官方帮助", cue + " mobile desktop screenshots workflow",
                    cue + " adjacent interaction patterns", cue + " design tools release notes " + str(date.today().year)],
        "status": "researched", "limitations": "",
        "evidence": [{"name": "", "kind": "看图", "date": "", "url": "", "observed": "",
                      "adopt": "", "reject": ""}],
        "size": [390, 720],
        "options": [{"name": "", "sources": [], "flow": "", "cost": "", "zones": []}
                    for _ in range(2)],
        "pick": 1, "why": "", "direction": "", "tools": "", "checks": ""
    }


def validate(data):
    words(data, "idea", "title", "job", "assumptions", "status", "limitations", "why",
          "direction", "tools", "checks")
    status = data["status"]
    require(status in ("researched", "limited", "offline"), "核对研究状态")
    evidence = items(data, "evidence", 0 if status == "offline" else 1)
    for ref in evidence:
        words(ref, "name", "kind", "date", "observed", "adopt", "reject")
        require(ref["kind"] in KINDS, "证据类型错误")
        date.fromisoformat(ref["date"])
        if ref["kind"] != "用户材料" or ref.get("url"):
            words(ref, "url")
            https(ref["url"])
    if status == "researched":
        require(len({e.get("url") for e in evidence if e.get("url")}) >= 3
                and any(e["kind"] in KINDS[:2] for e in evidence),
                "研究完成需三个独立链接与直接视觉证据。资料有限时使用 limited 并说明原因")
    size = items(data, "size", 2)
    require(len(size) == 2 and all(type(n) is int and 100 <= n <= 8192 for n in size), "画布尺寸错误")
    options = items(data, "options", 2)
    require(type(data.get("pick")) is int and 1 <= data["pick"] <= len(options), "pick 从 1 开始")
    names, shapes = set(), set()
    for option in options:
        words(option, "name", "flow", "cost")
        require(option["name"] not in names, "方案重名")
        names.add(option["name"])
        refs = items(option, "sources", 1 if status == "researched" else 0)
        require(all(type(i) is int and 1 <= i <= len(evidence) for i in refs), "未知证据编号")
        shape = []
        for zone in items(option, "zones", 2):
            require(isinstance(zone, list) and len(zone) == 6, "分区格式为 [用途, 标注, x, y, 宽, 高]")
            role, label, x, y, w, h = zone
            require(role in ROLES and isinstance(label, str) and label.strip(), "分区标注或用途错误")
            require(all(type(n) is int for n in zone[2:]) and 0 <= x < x+w <= size[0]
                    and 0 <= y < y+h <= size[1], "分区超出画布")
            shape.append((role, x, y, w, h))
        require(any(z[0] == "primary" for z in shape), "请标注主操作")
        signature = tuple(sorted(shape))
        require(signature not in shapes, "分区结构重复，请改变布局与操作路径")
        shapes.add(signature)


def sketch(option, size):
    width, height = size
    out = [f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="{escape(option["name"])}分区示意">']
    for role, label, x, y, w, h in option["zones"]:
        units = sum(0.6 if ord(c) < 128 else 1 for c in label)
        font = min(min(width, height) / 16, h * .48, w * .85 / units)
        out.append(f'<rect class="{role}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{min(10, h/6)}"/>'
                   f'<text x="{x+w/2}" y="{y+h/2}" dy=".35em" font-size="{font:.2f}">{escape(label)}</text>')
    return "".join(out) + "</svg>"


def card(index, option, data):
    refs = " ".join(f'<a href="#ref-{n}">↗ {n:02}</a>' for n in option["sources"])
    badge = "<small>推荐</small>" if data["pick"] == index else ""
    return (f'<article id="option-{index}"><h3><em>{index:02}</em> {escape(option["name"])}{badge}</h3>'
            f'<div class="frame">{sketch(option, data["size"])}</div>'
            f'<p>{escape(option["flow"])}</p><p class="muted">代价 · {escape(option["cost"])}</p>'
            f'<div class="links">{refs}</div></article>')


def source(index, ref):
    name = escape(ref["name"])
    if ref.get("url"):
        name = f'<a href="{escape(ref["url"])}" rel="noreferrer" target="_blank">{name} ↗</a>'
    return (f'<section id="ref-{index}"><div><em>{index:02}</em> {name}<br>'
            f'<small>{ref["kind"]} · {escape(ref["date"])}</small></div>'
            f'<div>{escape(ref["observed"])}</div><div>借鉴 · {escape(ref["adopt"])}'
            f'<br>舍弃 · {escape(ref["reject"])}</div></section>')


def render(data, link=False):
    validate(data)
    fields = {k: escape(v) for k, v in data.items() if isinstance(v, str)}
    fields.update(
        cards="".join(card(i, opt, data) for i, opt in enumerate(data["options"], 1)),
        sources="".join(source(i, ref) for i, ref in enumerate(data["evidence"], 1)) or "尚无可核实的来源。",
        mode={"offline": "离线假设", "limited": "部分证据", "researched": "已查阅来源"}[data["status"]],
        choice=escape(data["options"][data["pick"] - 1]["name"]),
        link='<a class="button" href="prototype.html">体验原型 ↗</a>' if link else "",
    )
    return Template(ASSET.read_text(encoding="utf-8")).substitute(fields)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    start = commands.add_parser("start", help="生成空白研究记录与检索提示")
    start.add_argument("idea")
    start.add_argument("--topic", help="用于搜索的关键动作，中英文均可")
    start.add_argument("--out", required=True, type=Path)
    for name in ("check", "build"):
        cmd = commands.add_parser(name)
        cmd.add_argument("brief", type=Path)
        if name == "build":
            cmd.add_argument("--force", action="store_true", help="允许更新同目录的 board.html")
    args = parser.parse_args()
    if args.action == "start":
        require(args.idea.strip(), "请提供一句想法")
        dest = args.out / "brief.json"
        body = json.dumps(draft(args.idea, args.topic), ensure_ascii=False, indent=2)
        args.out.mkdir(parents=True, exist_ok=True)
    else:
        data = json.loads(args.brief.read_text(encoding="utf-8-sig"))
        if args.action == "check":
            validate(data)
            print("OK", args.brief)
            return
        dest = args.brief.parent / "board.html"
        require(dest.resolve() != args.brief.resolve() and not dest.is_symlink(), "不可覆盖输入或链接")
        body = render(data, (dest.parent / "prototype.html").is_file())
    with dest.open("w" if getattr(args, "force", False) else "x", encoding="utf-8", newline="\n") as stream:
        stream.write(body.rstrip() + "\n")
    print(dest)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, TypeError) as error:
        sys.exit(f"studio: {error}")
