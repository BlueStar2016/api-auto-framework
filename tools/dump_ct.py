# -*- coding: utf-8 -*-
import glob
import os
import zipfile

path = glob.glob(os.path.join("reports", "*模板*.xlsx"))[0]
with zipfile.ZipFile(path) as z:
    for n in ("[Content_Types].xml", "xl/workbook.xml", "xl/_rels/workbook.xml.rels"):
        print("=" * 20, n)
        print(z.read(n).decode("utf-8"))
        print()
    print("=" * 20, "compress types")
    for i in z.infolist():
        print(i.filename, i.compress_type, i.file_size, i.compress_size)
