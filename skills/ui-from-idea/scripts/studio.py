"""Create research briefs and render user-authored UI sketches. Python 3.9+, offline."""
import argparse
import base64
import hashlib
import struct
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
                    for _ in range(3)],
        "review": {"mode": "interactive", "phase": "pending", "prompt": "", "critique": "",
                   "motion_source": None, "motion_observation": "", "question": ""},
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
    narrow = isinstance(data.get("review"), dict) and data["review"].get("scope_reason")
    options = items(data, "options", 1 if narrow else 2)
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


def local_asset(root, name, extension):
    require(isinstance(name, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*\." + extension, name),
            f"使用同目录、英文文件名的 {extension} 文件")
    path = root / name
    require(path.is_file() and not path.is_symlink() and path.resolve().parent == root.resolve(),
            f"缺少可用的本地文件 {name}")
    return path


def luminance(hex_code):
    def linear(channel):
        return channel / 12.92 if channel <= .04045 else ((channel + .055) / 1.055) ** 2.4
    rgb = (int(hex_code[i:i+2], 16) / 255 for i in (1, 3, 5))
    return sum(k * linear(v) for k, v in zip((.2126, .7152, .0722), rgb))


def verify_art(data, root):
    seen, scales = set(), set()
    width, height = data["size"]
    for option in data["options"]:
        art = option.get("art")
        words(art, "intent", "type", "layout", "color", "detail", "revision", "screen")
        palette = items(art, "palette", 3)
        require(all(isinstance(c, str) and re.fullmatch(r"#[\da-fA-F]{6}", c) for c in palette),
                "颜色格式为 #RRGGBB，依次为背景、正文、强调色")
        low, high = sorted(luminance(c) for c in palette[:2])
        require((high + .05) / (low + .05) >= 4.5, "声明的正文与纯色背景对比度低于 4.5∶1")
        if art.get("prototype"):
            local_asset(root, art["prototype"], "html")
            require(art["prototype"] != "board.html", "原型不能指回对比板")
        image = local_asset(root, art["screen"], "png").read_bytes()
        require(image.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR") and b"IDAT" in image
                and image.endswith(b"IEND\xaeB\x60\x82"), "截图需为完整 PNG")
        w, h = struct.unpack(">II", image[16:24])
        require(w >= width and h >= height and abs(w * height - h * width) <= max(width, height),
                f"{art['screen']} 尺寸与目标视口不一致")
        scales.add((w, h))
        stamp = hashlib.sha256(image).digest()
        require(stamp not in seen, "不同提案不能重复使用同一张截图")
        seen.add(stamp)
    require(len(scales) == 1, "各案必须使用同尺寸截图")


def review_check(data, root, ready=False):
    """Check the evidence supplied for a proposal. Only a person can authorize implementation."""
    rec = data.get("review")
    words(rec, "mode", "prompt", "critique", "question")
    require(rec["mode"] in ("interactive", "static"), "review.mode 需为 interactive 或 static")
    require(rec.get("phase") in ("pending", "selected", "delegated"), "未知选择阶段")
    if len(data["options"]) < 3:
        words(rec, "scope_reason")
    if data["status"] == "researched":
        def evidence_of(idx):
            require(type(idx) is int and 1 <= idx <= len(data["evidence"]), "缺少案例编号")
            return data["evidence"][idx-1]
        if rec["mode"] == "interactive":
            evidence_of(rec.get("motion_source"))
            words(rec, "motion_observation")
        works = [opt.get("work") for opt in data["options"]]
        for opt, idx in zip(data["options"], works):
            evidence_of(idx)
            require(idx in opt["sources"], "作品须列在本方案依据中")
        require(len({evidence_of(i).get("url") for i in works if evidence_of(i).get("url")}) == len(works), "各案需有不同作品出处")
    used, second = set(), []
    for option in data["options"]:
        art = option["art"]
        words(art, "type_test", "review_result")
        if rec["mode"] == "interactive":
            words(art, "motion", "try", "prototype")
            path = local_asset(root, art["prototype"], "html")
            require(path.stat().st_size and path.name != "board.html", "请提供可体验的本地页面")
            require(path not in used, "每案需独立的体验入口")
            used.add(path)
        if rec.get("mobile_size") is not None:
            phone = items(rec, "mobile_size", 2)
            require(len(phone) == 2 and all(type(v) is int and 100 <= v <= 8192 for v in phone),
                    "请写手机尺寸 [宽,高]")
            words(art, "mobile_screen")
            require(art["mobile_screen"] != art["screen"], "手机和电脑不能使用同一张截图")
            second.append({"art": dict(art, screen=art["mobile_screen"])})
        elif rec["mode"] == "interactive":
            words(rec, "single_device_reason")
    if second:
        verify_art({"size": rec["mobile_size"], "options": second}, root)
    if rec["phase"] == "pending":
        require(not ready, "尚未选择。请先展示样稿，等用户回复后再进入正式制作")
    else:
        words(rec, "reply", "scope")
        if rec["phase"] == "selected":
            ids = items(rec, "chosen")
            require(all(type(i) is int and 1 <= i <= len(data["options"]) for i in ids),
                    "请选择存在的方向")
    return rec


def visual_card(index, option, data):
    art = option["art"]
    a = {k: escape(v) for k, v in art.items() if isinstance(v, str)}
    colors = "".join(f'<span><i style="background:{c}"></i>{c}</span>' for c in art["palette"])
    specs = "".join(f'<dt>{label}</dt><dd>{a[k]}</dd>' for k, label in (
        ("type", "字体与尺度"), ("layout", "版式"), ("color", "用色"),
        ("detail", "状态与细节"), ("revision", "评稿记录")))
    for key, label in (("type_test", "字体试排"), ("motion", "交互与动效"), ("review_result", "评稿结论")):
        if key in a:
            specs += f"<dt>{label}</dt><dd>{a[key]}</dd>"
    phone = a.get("mobile_screen")
    phone_img = phone_link = ""
    if phone:
        local_asset_name = re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*\.png", phone)
        require(local_asset_name, "请使用本地手机截图")
        phone_img = f'<img class="mobile" src="{phone}" alt="手机画面">'
        phone_link = f' · <a class="mobile-original" href="{phone}">手机原图 ↗</a>'
    action_hint = f'<p class="try">{a["try"]}</p>' if a.get("try") else ""
    name = escape(option["name"])
    letters = chr(64 + index) if index <= 26 else f"{index:02}"
    demo = a.get("prototype")
    href = demo or a["screen"]
    action = "试用" if demo else "看原图"
    refs = " ".join(f'<a href="#ref-{n}">↗ {n:02}</a>' for n in option["sources"])
    return (f'<article id="option-{index}"><div class="caption"><span class="index">{letters}</span><h2>{name}</h2>'
            f'<a class="go" href="{href}" aria-label="{action}{name}">{action} ↗</a></div>'
            f'<a class="screen" href="{href}"><img class="desktop" src="{a["screen"]}" alt="{name}实图">{phone_img}'
            f'{sketch(option, data["size"])}</a><div class="meta"><h3>{a["intent"]}</h3>'
            f'<p>{escape(option["flow"])}</p><p>取舍 · {escape(option["cost"])}</p>{action_hint}'
            f'<details><summary>查看设计参数</summary><div class="palette">{colors}</div>'
            f'<dl>{specs}</dl><a href="{a["screen"]}">原图 ↗</a>{phone_link}</details>'
            f'<div class="refs">{refs}</div></div></article>')


def render(data, link=False, root=None, visual=False):
    validate(data)
    use_art = visual or any("art" in o for o in data["options"])
    if use_art:
        verify_art(data, root or Path.cwd())
    template = ASSET.with_name("gallery.html") if use_art else ASSET
    draw = visual_card if use_art else card
    fields = {k: escape(v) for k, v in data.items() if isinstance(v, str)}
    fields.update(
        cards="".join(draw(i, opt, data) for i, opt in enumerate(data["options"], 1)),
        sources="".join(source(i, ref) for i, ref in enumerate(data["evidence"], 1)) or "尚无可核实的来源。",
        mode={"offline": "离线假设", "limited": "部分证据", "researched": "已查阅来源"}[data["status"]],
        choice=escape(data["options"][data["pick"] - 1]["name"]),
        link='<a class="button" href="prototype.html">体验原型 ↗</a>' if link else "",
    )
    info = data.get("review") or {}
    require(isinstance(info, dict), "review 应为对象")
    fields["stage"] = {"pending": "等你选择", "delegated": "已授权自选",
                       "selected": "已选方向"}.get(info.get("phase"), "视觉提案")
    fields["question"] = escape(info.get("question") or "打开真实画面，比较它们的使用方式。")
    phone = info.get("mobile_size")
    if phone:
        require(isinstance(phone, list) and len(phone) == 2 and all(
            type(x) is int and 100 <= x <= 8192 for x in phone), "手机尺寸无效")
    fields["mobile_width"], fields["mobile_height"] = phone or (390, 844)
    fields["decision_label"] = "建议先试"
    if info.get("phase") in ("selected", "delegated"):
        fields["question"] = escape(info.get("scope", ""))
        fields["decision_label"] = "已选方案" if info["phase"] == "selected" else "授权自选"
        if info["phase"] == "selected":
            chosen = items(info, "chosen")
            require(all(type(i) is int and 1 <= i <= len(data["options"]) for i in chosen), "选中编号无效")
            fields["choice"] = " + ".join(escape(data["options"][i-1]["name"]) for i in chosen)
        fields["why"] = fields["question"]
        fields["direction"] = "仅按选择范围制作。发布和对外同步另行核对。"
    fields["phone_button"] = ('<button data-device="mobile" aria-pressed="false">手机</button>'
                              if info.get("mobile_size") else "")
    fields["feedback"] = "".join(
        f'<p><b>{label}</b>　{escape(info[k])}</p>' for k, label in
        (("motion_observation", "参考案例"), ("prompt", "独立提案"), ("critique", "看图评审"))
        if info.get(k))
    return Template(template.read_text(encoding="utf-8")).substitute(fields)


def portable_board(body, data, root):
    """Pack self-contained HTML studies and screenshots. No remote fetches."""
    for opt in data["options"]:
        art = opt["art"]
        for key in ("screen", "mobile_screen", "prototype"):
            name = art.get(key)
            if not name:
                continue
            ext = "html" if key == "prototype" else "png"
            blob = local_asset(root, name, ext).read_bytes()
            mime = "text/html;charset=utf-8" if ext == "html" else "image/png"
            data_url = f"data:{mime};base64," + base64.b64encode(blob).decode("ascii")
            if ext == "png":
                body = body.replace(f'src="{name}"', f'src="{data_url}"')
            body = body.replace(f'href="{name}"', f'href="#viewer" data-file="{name}"')
            body = body.replace("</body>", f'<template id="file-{name}">{data_url}</template>\n</body>')
    return body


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
        cmd.add_argument("--visual", action="store_true", help="要求每个方向有设计规格和实图")
        cmd.add_argument("--review", action="store_true", help="核验提案、试排、动效及评审记录")
        cmd.add_argument("--ready", action="store_true", help="另检查是否已记录用户的明确决定")
        if name == "build":
            cmd.add_argument("--portable", action="store_true", help="嵌入独立 HTML 与截图，可离线传阅")
            cmd.add_argument("--force", action="store_true", help="允许更新同目录的 board.html")
    args = parser.parse_args()
    if args.action == "start":
        require(args.idea.strip(), "请提供一句想法")
        dest = args.out / "brief.json"
        body = json.dumps(draft(args.idea, args.topic), ensure_ascii=False, indent=2)
        args.out.mkdir(parents=True, exist_ok=True)
    else:
        data = json.loads(args.brief.read_text(encoding="utf-8-sig"))
        if args.review or args.ready:
            args.visual = True
            validate(data)
            verify_art(data, args.brief.parent)
            review_check(data, args.brief.parent, args.ready)
        if args.action == "check":
            render(data, root=args.brief.parent, visual=args.visual)
            if args.review or args.ready:
                print("记录阶段", data["review"]["phase"], "· 文件检查不代表批准")
            print("OK", args.brief)
            return
        dest = args.brief.parent / "board.html"
        require(dest.resolve() != args.brief.resolve() and not dest.is_symlink(), "不可覆盖输入或链接")
        body = render(data, (dest.parent / "prototype.html").is_file(), dest.parent, args.visual)
        if args.portable:
            require(args.visual or args.review or args.ready, "单文件模式需要 --visual")
            body = portable_board(body, data, dest.parent)
    with dest.open("w" if getattr(args, "force", False) else "x", encoding="utf-8", newline="\n") as stream:
        stream.write(body.rstrip() + "\n")
    print(dest)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, TypeError) as error:
        sys.exit(f"studio: {error}")
