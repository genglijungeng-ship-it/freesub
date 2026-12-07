#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate FlClash-friendly Clash configs from output/clash.yaml.

Why this exists: the raw clash.yaml contains AnyTLS nodes. Old FlClash /
mihomo cores do not know the `anytls` proxy type and refuse the whole
config, so the app shows zero proxies. The total file therefore drops
AnyTLS nodes (531 of 537 remain); the regional / residential files keep
them so the home-broadband nodes stay usable on cores that do support it.

Outputs (under output/flclash/):
  total.yaml       - all nodes except AnyTLS
  tw.yaml          - all Taiwan nodes (residential AnyTLS + hysteria2)
  hk.yaml          - all Hong Kong nodes (residential AnyTLS + the rest)
  residential.yaml - all residential / home-broadband nodes
Run after main_v2.py in the workflow; safe to re-run (idempotent).
"""
import os
import sys

import yaml

BASEDIR = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(BASEDIR, "output", "flclash")
TOTAL = os.path.join(BASEDIR, "output", "clash.yaml")

HEADER = """port: 7890
socks-port: 7891
allow-lan: true
mode: rule
log-level: info
"""


def write_config(path, proxies):
    names = [p["name"] for p in proxies]
    with open(path, "w", encoding="utf-8") as f:
        f.write(HEADER)
        f.write("proxies:\n")
        f.write(yaml.safe_dump(proxies, allow_unicode=True,
                               default_flow_style=False, sort_keys=False))
        f.write("proxy-groups:\n")
        f.write("- name: PROXIES\n  type: select\n  proxies:\n  - AUTO\n")
        for n in names:
            f.write(f"  - {n}\n")
        f.write("- name: AUTO\n  type: url-test\n"
                "  url: https://www.gstatic.com/generate_204\n"
                "  interval: 300\n  proxies:\n")
        for n in names:
            f.write(f"  - {n}\n")
        f.write("rules:\n- MATCH,PROXIES\n")
    print(f"[+] {path}: {len(proxies)} proxies")


def main():
    with open(TOTAL, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    proxies = data["proxies"]
    os.makedirs(OUTDIR, exist_ok=True)
    write_config(os.path.join(OUTDIR, "total.yaml"),
                 [p for p in proxies if p.get("type") != "anytls"])
    write_config(os.path.join(OUTDIR, "tw.yaml"),
                 [p for p in proxies if "台湾" in p["name"]])
    write_config(os.path.join(OUTDIR, "hk.yaml"),
                 [p for p in proxies if "香港" in p["name"]])
    write_config(os.path.join(OUTDIR, "residential.yaml"),
                 [p for p in proxies if "(家宽)" in p["name"]])


if __name__ == "__main__":
    main()
