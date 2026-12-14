#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ghép parts -> download/sakura_cmd.py (v5.0.0) + tự kiểm tra."""
import ast
import py_compile
import re
import sys
from pathlib import Path

ROOT = Path("/home/z/my-project")
PARTS = ROOT / "scripts" / "parts"
OUT = ROOT / "download" / "sakura_cmd.py"
ORDER = ["p1_core.py", "p2_i18n_dash.py", "p3_features.py",
         "p5_epic.py", "p4_menus.py"]

def main():
    chunks = []
    for name in ORDER:
        src = (PARTS / name).read_text(encoding="utf-8")
        chunks.append(src.rstrip("\n") + "\n")
    text = "\n".join(chunks)
    OUT.write_text(text, encoding="utf-8")
    print("wrote %s (%d bytes, %d lines)"
          % (OUT, OUT.stat().st_size, text.count("\n") + 1))

    # 1) compile
    py_compile.compile(str(OUT), doraise=True)
    print("py_compile: OK")

    # 2) mọi tr("key") phải tồn tại trong T
    tree = ast.parse(text)
    t_keys = set()
    tr_refs = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            for k in node.keys:
                if isinstance(k, ast.Constant) and isinstance(k.value, str):
                    t_keys.add(k.value)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                and node.func.id == "tr":
            if node.args and isinstance(node.args[0], ast.Constant):
                tr_refs.add(node.args[0].value)
    missing = sorted(k for k in tr_refs if k not in t_keys)
    if missing:
        print("MISSING i18n keys:", missing)
        sys.exit(1)
    print("i18n keys: %d used, all defined" % len(tr_refs))

    # 3) phiên bản khớp
    m = re.search(r'^VERSION\s+=\s+"([^"]+)"', text, re.M)
    assert m and m.group(1) == "5.0.0", "VERSION != 5.0.0"
    print("VERSION: 5.0.0 OK")

    # 4) các chức năng mới có mặt
    for fn in ("auto_optimize", "benchmark", "network_test", "live_monitor",
               "export_report", "build_report", "changelog_view",
               "check_update", "pet_face", "quick_clean", "_auto_plan",
               "_parse_ping", "_ver_cmp", "SakuraSpin", "pet_line"):
        assert re.search(r"^def %s\(|^class %s\b" % (fn, fn), text, re.M), \
            "missing " + fn
    print("epic functions: all present")

if __name__ == "__main__":
    main()
