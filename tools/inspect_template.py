# -*- coding: utf-8 -*-
"""分析转固单批量录入模板结构"""
import glob
import os
import zipfile

path = glob.glob(os.path.join("reports", "*模板*.xlsx"))[0]
print("file:", path, os.path.getsize(path), "bytes")

with zipfile.ZipFile(path) as z:
    for n in z.namelist():
        print(f"{n}\t{z.getinfo(n).file_size}")
