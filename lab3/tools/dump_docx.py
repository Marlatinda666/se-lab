# -*- coding: utf-8 -*-
"""导出 docx 的正文与表格，便于逐段审阅。"""
import os
import sys

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph


def iter_block_items(parent):
    from docx.oxml.ns import qn
    body = parent.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, parent)
        elif child.tag == qn("w:tbl"):
            yield Table(child, parent)


def main(path):
    doc = Document(path)
    out = []
    index = 0
    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            text = block.text.strip()
            if not text:
                continue
            style = block.style.name if block.style is not None else ""
            index += 1
            out.append(f"[{index:03d}][{style}] {text}")
        else:
            index += 1
            out.append(f"[{index:03d}][TABLE] {len(block.rows)} 行 x {len(block.columns)} 列")
            for row in block.rows:
                cells = [c.text.strip().replace("\n", " ") for c in row.cells]
                out.append("      | " + " | ".join(cells))
    print("\n".join(out))
    print(f"\n=== 统计：段落 {sum(1 for x in out if not x.strip().startswith('      |'))} 条 ===")


if __name__ == "__main__":
    main(sys.argv[1])
