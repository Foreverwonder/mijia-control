#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读打印一台米家设备所有可读属性的当前值（不改任何状态）。

用法:
    python ac_status.py --did <DEVICE_DID> --spec-type <SPEC_TYPE>
    # spec_type 来自 `mijiaAPI -l` 输出里的 spec_type 字段

依赖: pip install "mijiaAPI[mcp]"
认证: 第一次先跑 `mijiaAPI login` 扫码（凭证默认 ~/.config/mijia-api/auth.json）
"""
import argparse
import sys
import time

from mijiaAPI import mijiaAPI, get_device_info


def main():
    ap = argparse.ArgumentParser(description="Read-only dump of a Mijia device's readable properties")
    ap.add_argument("--did", required=True, help="device did (from `mijiaAPI -l`)")
    ap.add_argument("--spec-type", required=True, help="device spec_type (from `mijiaAPI -l`)")
    ap.add_argument("--auth-path", default=None, help="auth.json path (default ~/.config/mijia-api/auth.json)")
    ap.add_argument("--batch", type=int, default=12, help="properties per request (serial, keep it small)")
    args = ap.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    spec = get_device_info(args.spec_type)
    api = mijiaAPI(auth_data_path=args.auth_path)
    props = [p for p in spec.get("properties", []) if "r" in (p.get("rw") or "") and p.get("method")]

    ok = bad = 0
    for i in range(0, len(props), args.batch):
        chunk = props[i:i + args.batch]
        reqs = [{"did": args.did, "siid": p["method"]["siid"], "piid": p["method"]["piid"]} for p in chunk]
        try:
            res = api.get_devices_prop(reqs)
        except Exception as e:  # noqa: BLE001
            print(f"batch error: {e!r}")
            continue
        if isinstance(res, dict):
            res = [res]
        by_key = {(r.get("siid"), r.get("piid")): r for r in res}
        for p in chunk:
            r = by_key.get((p["method"]["siid"], p["method"]["piid"]), {})
            code = r.get("code")
            if code in (0, None):
                ok += 1
                val = repr(r.get("value"))
            else:
                bad += 1
                val = f"!error {code}"
            desc = (p.get("description") or "").replace("\n", " ")[:40]
            print(f"{p['name']:34s} = {val:24s} {desc}")
        time.sleep(0.25)
    print(f"\nreadable: {len(props)}  ok: {ok}  error: {bad}")


if __name__ == "__main__":
    main()
