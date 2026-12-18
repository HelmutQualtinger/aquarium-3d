#!/usr/bin/env python3
"""Wrap each assets/*.glb as a classic script (assets/<name>.js) holding base64 so index.html loads from file://."""
import base64
from pathlib import Path

root = Path(__file__).resolve().parent.parent / "assets"
for glb in sorted(root.glob("*.glb")):
    b64 = base64.b64encode(glb.read_bytes()).decode("ascii")
    out = glb.with_name(glb.name + ".js")
    out.write_text(f'(window.__GLB_B64=window.__GLB_B64||{{}})["{glb.name}"]="{b64}";\n', encoding="utf-8")
    print(f"{out.name}: {out.stat().st_size / 1e6:.2f} MB")
