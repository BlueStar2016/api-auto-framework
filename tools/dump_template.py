# -*- coding: utf-8 -*-
"""输出模板的共享字符串与单元格布局"""
import glob
import os
import re
import zipfile
import xml.etree.ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

path = glob.glob(os.path.join("reports", "*模板*.xlsx"))[0]

with zipfile.ZipFile(path) as z:
    ss = ET.fromstring(z.read("xl/sharedStrings.xml"))
    strings = [
        "".join(t.text or "" for t in si.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"))
        for si in ss.findall("m:si", NS)
    ]
    print("=== sharedStrings (%d) ===" % len(strings))
    for i, s in enumerate(strings):
        print(i, repr(s))

    sh = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    dim = sh.find("m:dimension", NS)
    print("\n=== dimension ===", dim.get("ref") if dim is not None else None)

    print("\n=== rows / cells ===")
    for row in sh.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row"):
        cells = []
        for c in row.findall("m:c", NS):
            ref, t = c.get("r"), c.get("t")
            v = c.find("m:v", NS)
            val = v.text if v is not None else None
            if t == "s" and val is not None:
                val = strings[int(val)]
            cells.append(f"{ref}(t={t})={val!r}")
        print(f"row {row.get('r')}: " + " | ".join(cells))
