#!/usr/bin/env python3
"""เทียบ data.json ใหม่กับรอบก่อน โดยไม่นับฟิลด์เวลา — exit 0 = เปลี่ยน (ควร commit), exit 1 = เหมือนเดิม

ใช้:  python3 scripts/data_changed.py <ใหม่> <รอบก่อน>
"""
import json
import sys
from pathlib import Path

TIME_FIELDS = [("generated",), ("virtualRun", "updated"), ("challenges", "asOf")]


def strip(d):
    for path in TIME_FIELDS:
        node = d
        for k in path[:-1]:
            node = node.get(k, {}) if isinstance(node, dict) else {}
        if isinstance(node, dict):
            node.pop(path[-1], None)
    return d


def load(p):
    p = Path(p)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() and p.stat().st_size else {}


if __name__ == "__main__":
    changed = strip(load(sys.argv[1])) != strip(load(sys.argv[2]))
    print("ข้อมูลเปลี่ยน" if changed else "ข้อมูลไม่เปลี่ยน")
    sys.exit(0 if changed else 1)
