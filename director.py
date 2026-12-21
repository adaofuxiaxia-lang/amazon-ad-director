"""Amazon Ad Director: offline JSON brief to Chinese production prompts."""
import argparse
import json
import re
from decimal import Decimal
from pathlib import Path

RULES = {
    "main": "纯白背景，主体完整，保留真实接触影，不添加宣传文字或道具。",
    "detail": "特写与卖点逐项对应，引线落在实拍可见结构上。",
    "a+": "统一边距、字体和光向，合屏时文字与主体避开裁切线。",
    "edit": "只修改指定区域，锁定其余纹理、姿态、构图和光影。",
    "shot": "沿起始姿态推进动作，保持人物与产品连续，明确运镜和停点。",
}


def required(obj, key):
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing or invalid {key}")
    return value


def seconds(value):
    if not re.fullmatch(r"[0-9]+(?:[.][0-9]{1,3})?", str(value)):
        raise ValueError("Expected seconds with up to three decimal places")
    result = Decimal(str(value))
    if not 0 < result <= 86400:
        raise ValueError("Duration out of range")
    return result


def render(brief):
    if not isinstance(brief, dict) or not isinstance(brief.get("items"), list):
        raise ValueError("Expected an object with items")
    style = required(brief, "style")
    seen, output, elapsed = set(), [], Decimal(0)
    for item in brief["items"]:
        if not isinstance(item, dict):
            raise ValueError("Invalid item")
        if item.get("skip") is True:
            continue
        ident = required(item, "id").strip()
        if ident in seen:
            raise ValueError(f"Duplicate id: {ident}")
        seen.add(ident)
        kind = required(item, "kind")
        size = required(item, "size")
        if kind not in RULES or not re.fullmatch(r"[1-9][0-9]*[x×:][1-9][0-9]*", size):
            raise ValueError(f"Check kind and size for {ident}")
        ref = required(item, "reference")
        lock = required(item, "lock")
        scene = required(item, "scene")
        copy = item.get("copy", "")
        if not isinstance(copy, str) or (kind == "main" and copy):
            raise ValueError(f"Check copy for {ident}")
        if kind == "shot":
            end = elapsed + seconds(item.get("seconds"))
            ident += f" [{elapsed}–{end}s]"
            elapsed = end
        elif "seconds" in item:
            raise ValueError("Only shots have seconds")
        words = f"按原文排入「{copy}」。" if copy else "不额外添加文字。"
        output.append(f"{ident}\n{size}，以{ref}为产品依据，保留{lock}。"
                      f"{style}。{scene}。{RULES[kind]}{words}")
    if elapsed or "total_seconds" in brief:
        if elapsed != seconds(brief.get("total_seconds")):
            raise ValueError(f"Shot durations add up to {elapsed}s")
    if not output:
        raise ValueError("No active items")
    return "\n\n".join(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    args = parser.parse_args()
    try:
        print(render(json.loads(args.brief.read_text(encoding="utf-8-sig"))))
    except (ValueError, OSError) as error:
        parser.error(str(error))
