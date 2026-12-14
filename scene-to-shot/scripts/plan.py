"""Frame accounting, shared resource checks and single-currency cost estimates."""

import argparse
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def label(x):
    require(isinstance(x, str) and x.strip(), "缺少非空名称")
    return x.strip()


def number(x, money=False):
    require(
        type(x) in (str, int)
        and re.fullmatch(
            r"[0-9]{1,10}(?:\.[0-9]{1,2})?"
            if money
            else r"[0-9]{1,8}(?:\.[0-9]{1,4})?",
            str(x),
        ),
        "费用或数量格式错误，小数请以字符串传入",
    )
    return Decimal(x)


def integer(x, minimum=1):
    require(type(x) is int and x >= minimum, "帧数或分钟数不合法")
    return x


def cents(x):
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def unique(row, seen):
    key = label(row["id"])
    require(key not in seen, "编号重复")
    seen.add(key)
    return key


def check(data):
    require(isinstance(data, dict), "计划须为 JSON 对象")
    for k in ["schedule", "shots", "costs"]:
        require(
            isinstance(data[k], list)
            and data[k]
            and all(isinstance(x, dict) for x in data[k]),
            "三张表均须包含记录",
        )
    rate = data["fps"]
    require(
        type(rate) in (str, int)
        and re.fullmatch(r"[0-9]{1,8}(/[0-9]{1,8})?", str(rate)),
        "帧率须为整数或分数",
    )
    require(not any(int(x) == 0 for x in str(rate).split("/")), "帧率须为正数")
    fps = Fraction(rate)
    target = integer(data["target_frames"])
    currency = label(data["currency"])
    require(re.fullmatch("[A-Z]{3}", currency), "币种代码须为三个大写字母")
    errors, timeline, bookings = [], [], {}
    setups, seen = set(), set()
    for part in data["schedule"]:
        sid = unique(part, setups)
        start, end = integer(part["start"], 0), integer(part["end"])
        require(start < end, "时间段必须为正")
        names = part["resources"]
        require(isinstance(names, list) and names, "每个时段要有资源")
        names = [label(n) for n in names]
        require(len(names) == len(set(names)), "同一时段资源重复")
        for name in names:
            slots = bookings.setdefault(name, [])
            for left, right, other in slots:
                if start < right and left < end:
                    errors.append(f"资源冲突 {name} / {other} 与 {sid}")
            slots.append((start, end, sid))
    frame = 0
    for shot in data["shots"]:
        key = unique(shot, seen)
        sid = label(shot["setup"])
        if sid not in setups:
            errors.append(f"镜头 {key} 找不到拍摄段 {sid}")
        end = frame + integer(shot["frames"])
        timeline.append({"id": key, "setup": sid, "start": frame, "end": end})
        frame = end
    if frame != target:
        errors.append(f"成片与目标相差 {frame - target:+d} 帧")
    subtotal = Decimal(0)
    items = []
    for cost in data["costs"]:
        qty = number(cost["qty"])
        require(qty > 0, "数量必须大于零")
        amount = cents(qty * number(cost["rate"], True))
        items.append({"item": label(cost["item"]), "amount": str(amount)})
        subtotal += amount
    reserve = cents(subtotal * number(data["reserve_pct"]) / 100)
    total = subtotal + reserve
    cap = number(data["cap"], True)
    if total > cap:
        errors.append(f"超出预算 {total - cap:.2f} {currency}")
    return {
        "timeline": timeline,
        "frames": frame,
        "seconds": round(float(frame / fps), 6),
        "currency": currency,
        "items": items,
        "subtotal": str(subtotal),
        "reserve": str(reserve),
        "total": str(total),
        "remaining": f"{cap - total:.2f}",
        "issues": errors,
    }


def main():
    ap = argparse.ArgumentParser(description="核算镜头、通告资源及单币种费用")
    ap.add_argument("plan", type=Path)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        with args.plan.open(encoding="utf-8-sig") as f:
            result = check(json.load(f, parse_float=str))
    except (OSError, UnicodeError, json.JSONDecodeError, TypeError, RecursionError):
        ap.error("无法读取有效的 UTF-8 JSON 计划")
    except KeyError as e:
        ap.error(f"缺少字段 {e}")
    except ValueError as e:
        ap.error(str(e))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for row in result["timeline"]:
            print("{id}\t[{start}, {end})\t拍摄段 {setup}".format(**row))
        print(
            "{frames} 帧 / {seconds} 秒\n{currency} 小计 {subtotal} ＋ 预备金 {reserve} = {total}，余额 {remaining}".format(
                **result
            )
        )
        print("\n".join(result["issues"]) or "未发现数字或已登记资源冲突")
    return int(bool(result["issues"]))


if __name__ == "__main__":
    sys.exit(main())
