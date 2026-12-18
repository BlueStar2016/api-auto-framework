# -*- coding: utf-8 -*-
"""
按指定大小生成「转固单批量录入模板」的体积放大版。

设计原则：
    生成文件的可解析内容与原模板**完全一致**（同一 Sheet、同样 40 行数据、同样的值），
    仅通过新增一个不可压缩的 ZIP 附加部件把文件体积补到目标字节数。
    这样上传测试时唯一的变量就是「文件大小」，不会因为数据本身不合法而干扰结果。

用法：
    python tools/gen_large_xlsx.py                 # 默认生成 20MiB、21MiB
    python tools/gen_large_xlsx.py 20 21           # 指定 MiB
    python tools/gen_large_xlsx.py --bytes 20000000 21000000   # 指定精确字节数
"""

import glob
import io
import os
import sys
import zipfile

CONTENT_TYPES = "[Content_Types].xml"
PAD_NAME = "xl/padding.bin"
PAD_DEFAULT = '<Default Extension="bin" ContentType="application/octet-stream"/>'


def find_template() -> str:
    matches = glob.glob(os.path.join("reports", "*模板*.xlsx"))
    if not matches:
        raise FileNotFoundError("未在 reports/ 下找到模板文件（*模板*.xlsx）")
    return matches[0]


def load_parts(path: str):
    """读取模板全部部件，保持原始顺序与时间戳"""
    with zipfile.ZipFile(path) as z:
        return [(i.filename, i.date_time, z.read(i.filename)) for i in z.infolist()]


def patch_content_types(parts):
    """声明 .bin 扩展名，保证附加大体积部件后仍是合法的 OPC 包"""
    result = []
    for name, date_time, data in parts:
        if name == CONTENT_TYPES:
            xml = data.decode("utf-8")
            if 'Extension="bin"' not in xml:
                pos = xml.find("<Override")
                if pos == -1:
                    xml = xml.replace("</Types>", PAD_DEFAULT + "</Types>")
                else:
                    xml = xml[:pos] + PAD_DEFAULT + xml[pos:]
            data = xml.encode("utf-8")
        result.append((name, date_time, data))
    return result


def build(parts, target_bytes: int, out_path: str, max_rounds: int = 10) -> int:
    """反复微调附加部件长度，直至压缩包总字节数精确等于目标值"""
    pad_len = 0
    for _ in range(max_rounds):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for name, date_time, data in parts:
                z.writestr(zipfile.ZipInfo(name, date_time), data,
                           compress_type=zipfile.ZIP_DEFLATED)
            if pad_len > 0:
                info = zipfile.ZipInfo(PAD_NAME, (2026, 11, 2, 0, 0, 0))
                info.compress_type = zipfile.ZIP_STORED  # 存储不压缩，长度即体积
                z.writestr(info, os.urandom(pad_len))

        blob = buf.getvalue()
        if len(blob) == target_bytes:
            with open(out_path, "wb") as f:
                f.write(blob)
            return len(blob)
        pad_len += target_bytes - len(blob)

    raise RuntimeError(f"无法精确命中目标大小 {target_bytes}，当前 {len(blob)}")


def verify(out_path: str, template_parts) -> None:
    """校验 zip 完整性 + 原有部件内容未被改动"""
    with zipfile.ZipFile(out_path) as z:
        bad = z.testzip()
        if bad:
            raise RuntimeError(f"zip 损坏: {bad}")
        names = set(z.namelist())
        for name, _, data in template_parts:
            if name not in names:
                raise RuntimeError(f"部件丢失: {name}")
            if name != CONTENT_TYPES and z.read(name) != data:
                raise RuntimeError(f"部件内容被改动: {name}")


def main(argv):
    template = find_template()
    parts = patch_content_types(load_parts(template))
    print(f"模板: {template} ({os.path.getsize(template)} bytes)")

    if "--bytes" in argv:
        targets = [int(x) for x in argv[argv.index("--bytes") + 1:]]
        labels = [f"{t} bytes" for t in targets]
    else:
        mib = [float(x) for x in argv if not x.startswith("--")] or [20, 21]
        targets = [int(m * 1024 * 1024) for m in mib]
        labels = [f"{m:g}MiB" for m in mib]

    for target, label in zip(targets, labels):
        tag = label.split()[0].upper().replace("MIB", "MB").replace("BYTES", "B")
        out = os.path.join("reports", f"转固单批量录入模板_{tag}.xlsx")
        size = build(parts, target, out)
        verify(out, parts)
        print(f"  {out} -> {size} bytes ({size / 1024 / 1024:.2f} MiB) OK")


if __name__ == "__main__":
    main(sys.argv[1:])
