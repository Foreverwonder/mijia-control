#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""小米空调夜间自动控温脚本（每小时跑一次 + 早上自动关机）。

用途:
    WorkBuddy automation（或 Windows 任务计划）每整点调用一次，按室温与时间调整空调，
    到 --until 时间自动关机。幂等：状态已对就不写；发现空调被手动关掉则不重开。

策略（示例日期，<ac.model.demo> 制热实测）:
    - 室温 < 20.0℃ → 设定 --target+1（兜底，别把人冻醒）
    - 其余一律 --target（默认 22℃，可用参数改；示例设定 24℃）
      （00:35 起去掉「>22.5℃→21℃」：传感器分钟级抖动 22.5→24.1→23.1，
       按瞬时值降档会让设定乱跳、体感忽冷忽热）
    - 全程制热 mode=5、1 档风、ECO 开、睡眠开、上下摆风关
    - >= --until（默认 08:30）或 --shutdown → 关电源 on-2=false

用法:
    python night_control.py --did <DID> --spec-type <SPEC_TYPE> [--target 22]
    python night_control.py ... --shutdown     # 立即关机（早上 8:30 的定时任务用）
    python night_control.py ... --dry-run      # 只打印不写
    python night_control.py ... --until 08:30  # 到点自动关机（默认 08:30）
    python night_control.py ... --log <file>   # 追加日志到文件

依赖: pip install "mijiaAPI[mcp]"
认证: 先跑 `mijiaAPI login` 扫码（凭证默认 ~/.config/mijia-api/auth.json）
"""
import argparse
import sys
import time
from datetime import datetime

from mijiaAPI import mijiaAPI, get_device_info

READ_PROPS = [
    "on-2", "mode", "target-temperature", "fan-level", "eco", "sleep-mode",
    "vertical-swing", "temperature", "relative-humidity", "outdoor-temp",
]

MODE_HEAT = 5
FAN_LOW = 1

# 夜间策略参数
ROOM_COLD = 20.0      # 低于此温度 → --target + 1（兜底）
TARGET_NORMAL = 22    # --target 默认值（不按瞬时高温降档，传感器抖动大）


def make_logger(log_path):
    def log(msg):
        line = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
        print(line)
        if log_path:
            try:
                with open(log_path, "a", encoding="utf-8") as f:
                    f.write(line + "\n")
            except Exception as e:  # noqa: BLE001
                print(f"(写日志失败: {e})")
    return log


def same_value(cur, want):
    """宽松比较：bool/数字/字符串混用也能判断是否一致。"""
    if isinstance(want, bool):
        return bool(cur) == want
    try:
        return float(cur) == float(want)
    except (TypeError, ValueError):
        return cur == want


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    ap = argparse.ArgumentParser(description="Xiaomi AC night auto-control")
    ap.add_argument("--did", required=True, help="device did (from `mijiaAPI -l`)")
    ap.add_argument("--spec-type", required=True, help="device spec_type (from `mijiaAPI -l`)")
    ap.add_argument("--auth-path", default=None, help="auth.json path (default ~/.config/mijia-api/auth.json)")
    ap.add_argument("--until", default="08:30", help="auto shutdown time HH:MM, default 08:30")
    ap.add_argument("--target", type=float, default=TARGET_NORMAL,
                    help=f"normal heating target °C (default {TARGET_NORMAL}); 室温<{ROOM_COLD}℃ 时临时 +1")
    ap.add_argument("--shutdown", action="store_true", help="shutdown now (on-2=false)")
    ap.add_argument("--dry-run", action="store_true", help="print actions without writing")
    ap.add_argument("--log", default=None, help="append log lines to this file")
    args = ap.parse_args()

    log = make_logger(args.log)
    spec = get_device_info(args.spec_type)
    methods = {p["name"]: p["method"] for p in spec.get("properties", []) if p.get("method")}
    missing = [n for n in READ_PROPS if n not in methods]
    if missing:
        log(f"ERROR: spec 里找不到属性方法: {missing}")
        return 2

    api = mijiaAPI(auth_data_path=args.auth_path)

    def read(names):
        reqs = [{"did": args.did, "siid": methods[n]["siid"], "piid": methods[n]["piid"]} for n in names]
        res = api.get_devices_prop(reqs)
        if isinstance(res, dict):
            res = [res]
        out = {}
        for n, item in zip(names, res):
            if isinstance(item, dict) and item.get("code", 0) == 0:
                out[n] = item.get("value")
        return out

    def write(name, value):
        r = api.set_devices_prop({
            "did": args.did,
            "siid": methods[name]["siid"],
            "piid": methods[name]["piid"],
            "value": value,
        })
        if isinstance(r, dict) and r.get("code", 0) not in (0, None):
            raise RuntimeError(f"写 {name}={value} 失败: {r}")
        time.sleep(0.3)

    st = read(READ_PROPS)
    if "on-2" not in st or "temperature" not in st:
        log(f"ERROR: 读状态失败: {st}")
        return 2

    now = datetime.now()
    hh, mm = (int(x) for x in args.until.split(":"))
    shutdown_at = now.replace(hour=hh, minute=mm, second=0, microsecond=0)

    on = bool(st.get("on-2"))
    stamp = (f"{now:%H:%M} 室温{st.get('temperature')}℃ 湿度{st.get('relative-humidity')}% "
             f"室外{st.get('outdoor-temp')}℃ 设定{st.get('target-temperature')}℃ "
             f"{st.get('fan-level')}档 ECO={'开' if st.get('eco') else '关'} "
             f"睡眠={'开' if st.get('sleep-mode') else '关'}")

    # 1) 到点关机
    if args.shutdown or now >= shutdown_at:
        if not on:
            log(f"{stamp} | 到点关机：本来就关着，不动")
            return 0
        if args.dry_run:
            log(f"{stamp} | [dry] 到点关机 on-2=false")
            return 0
        write("on-2", False)
        time.sleep(0.3)
        back = read(["on-2"]).get("on-2")
        ok = not bool(back)
        log(f"{stamp} | 到点关机 → on-2=false，读回 {back} {'OK' if ok else 'FAIL'}")
        return 0 if ok else 1

    # 2) 已被手动关掉 → 尊重，不重开
    if not on:
        log(f"{stamp} | 空调已关（可能手动关的），不重开")
        return 0

    # 3) 算目标
    room = st.get("temperature")
    target = args.target
    if isinstance(room, (int, float)) and room < ROOM_COLD:
        target = args.target + 1
    if float(target).is_integer():
        target = int(target)

    want = {
        "mode": MODE_HEAT,
        "target-temperature": target,
        "fan-level": FAN_LOW,
        "eco": True,
        "sleep-mode": True,
        "vertical-swing": False,
    }
    changes = {}
    for k, v in want.items():
        if not same_value(st.get(k), v):
            changes[k] = v

    if not changes:
        log(f"{stamp} | 动作: 保持不动")
        return 0

    if args.dry_run:
        log(f"{stamp} | [dry] 将改: {changes}")
        return 0

    done = []
    for k, v in changes.items():
        try:
            write(k, v)
        except Exception as e:  # noqa: BLE001
            log(f"{stamp} | 写 {k}={v} 失败: {e}")
            return 1
        done.append(f"{k} {st.get(k)}→{v}")

    time.sleep(0.5)
    after = read(list(want.keys()))
    bad = [k for k, v in want.items() if k not in after or not same_value(after[k], v)]
    tail = "读回全部一致 OK" if not bad else f"读回不一致 FAIL {bad}"
    log(f"{stamp} | 动作: {'; '.join(done)} | {tail}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
