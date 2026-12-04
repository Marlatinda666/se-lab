# -*- coding: utf-8 -*-
"""补三处：插图、远程证据、参考文献（标题复用现有章节标题的格式）。"""
import copy
import os
import shutil

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.text.paragraph import Paragraph

HERE = r"D:\软件工程\lab1\lab3"
DOCX = os.path.join(HERE, "实验报告.docx")
BACKUP = os.path.join(HERE, "实验报告-修改前备份.docx")
IMAGE = os.path.join(HERE, "evidence", "cli-live.png")

shutil.copyfile(BACKUP, DOCX)   # 每次从干净备份重做，避免叠加
doc = Document(DOCX)


def find_paragraph(prefix):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    return None


def set_cn(run, name="宋体", size=10.5, color=None, latin=None):
    run.font.name = latin or name
    run.font.size = Pt(size)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if color:
        run.font.color.rgb = RGBColor(*color)


# ---------- 插图 ----------
anchor = find_paragraph("命令分发抽成了 RunCommand")
pic_par = doc.add_paragraph()
pic_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
pic_par.paragraph_format.space_before = Pt(6)
pic_par.paragraph_format.space_after = Pt(2)
pic_par.add_run().add_picture(IMAGE, width=Cm(15.0))

cap_par = doc.add_paragraph()
cap_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap_par.paragraph_format.space_after = Pt(10)
set_cn(cap_par.add_run("图 1　终端中运行 --script 与交互模式（截图存于 evidence/cli-live.png）"),
       size=9, color=(0x66, 0x66, 0x66))
anchor._p.addnext(cap_par._p)
anchor._p.addnext(pic_par._p)

# ---------- 远程证据 ----------
repo_par = find_paragraph("仓库是 https://github.com")
for run in repo_par.runs:
    if "初版10cc227" in run.text:
        run.text = run.text.replace("初版10cc227", "初版 10cc227")

remote_par = doc.add_paragraph()
remote_par.paragraph_format.first_line_indent = Pt(21)
set_cn(remote_par.add_run(
    "以上提交都已推送到 origin/master。在本机执行 git ls-remote --tags origin，"
    "能看到 refs/tags/lab3-code 指向 10cc227，与本地标签一致，说明远程仓库的最新状态就是报告里的这些提交。"))
repo_par._p.addnext(remote_par._p)

# ---------- 参考文献：复用第五章标题的段落格式 ----------
template_par = find_paragraph("五、版本管理与不足")
new_p = copy.deepcopy(template_par._p)
holder = Paragraph(new_p, template_par._parent)
for run in list(holder.runs):
    run._element.getparent().remove(run._element)
holder.add_run("参考文献")

last = doc.paragraphs[-1]
last._p.addnext(new_p)

REFS = [
    "[1] Google. Google C++ Style Guide[EB/OL]. "
    "https://google.github.io/styleguide/cppguide.html",
    "[2] cpplint. cpplint: a C++ style checker[EB/OL]. "
    "https://github.com/cpplint/cpplint",
    "[3] Kitware. CMake Documentation[EB/OL]. "
    "https://cmake.org/cmake/help/latest/",
    "[4] Microsoft. Compiler warnings that are off by default (/W4)[EB/OL]. "
    "https://learn.microsoft.com/cpp/build/reference/compiler-option-warning-level",
]
prev = new_p
for text in REFS:
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Pt(21)
    par.paragraph_format.first_line_indent = Pt(-21)
    par.paragraph_format.space_after = Pt(3)
    set_cn(par.add_run(text), size=9.5, latin="Times New Roman")
    prev.addnext(par._p)
    prev = par._p

doc.save(DOCX)
print("已保存（插图 / 远程证据 / 参考文献）")
