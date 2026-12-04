# -*- coding: utf-8 -*-
"""生成实验三报告模板：章节骨架 + 已填好的数据表，正文留空由本人撰写。"""
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "实验报告-模板.docx")

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.4)
sec.left_margin = sec.right_margin = Cm(2.6)

normal = doc.styles["Normal"]
normal.font.name = "宋体"
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(4)


def set_cn(run, name="宋体", size=10.5, bold=False, color=None, italic=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if color:
        run.font.color.rgb = RGBColor(*color)


for lvl, size in ((1, 15), (2, 12.5)):
    st = doc.styles[f"Heading {lvl}"]
    st.font.name = "黑体"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
    st.paragraph_format.space_before = Pt(12 if lvl == 1 else 8)
    st.paragraph_format.space_after = Pt(6)


def h(text, level=1):
    return doc.add_heading(text, level=level)


def prompt(text):
    """灰色斜体的写作提示，成文后请删除。"""
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Pt(21)
    par.paragraph_format.space_after = Pt(6)
    set_cn(par.add_run("【待写】" + text), size=10, color=(0x88, 0x88, 0x88), italic=True)
    return par


def blank(lines=3):
    for _ in range(lines):
        par = doc.add_paragraph()
        par.paragraph_format.first_line_indent = Pt(21)


def table(headers, rows, widths=None, font_size=9):
    if doc.paragraphs:
        doc.paragraphs[-1].paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, name in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        par = cell.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_after = Pt(2)
        set_cn(par.add_run(name), name="黑体", size=font_size, bold=True)
    trPr = t.rows[0]._tr.get_or_add_trPr()
    flag = OxmlElement("w:tblHeader")
    flag.set(qn("w:val"), "true")
    trPr.append(flag)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            par = cells[i].paragraphs[0]
            par.paragraph_format.space_after = Pt(2)
            set_cn(par.add_run(str(val)), size=font_size)
    for r in t.rows:
        r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    for r in t.rows[:-1]:
        for cell in r.cells:
            for par in cell.paragraphs:
                par.paragraph_format.keep_with_next = True
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


# ---------------------------------------------------------------- 封面
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.paragraph_format.space_before = Pt(10)
title.paragraph_format.space_after = Pt(4)
set_cn(title.add_run("实验三　软件实现与构建"), name="黑体", size=22, bold=True)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub.paragraph_format.space_after = Pt(18)
set_cn(sub.add_run("校园二手交易系统（C++17 实现）"), name="黑体", size=14)

info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
info.paragraph_format.space_after = Pt(20)
set_cn(info.add_run("姓名：王龙翔　　学号：241220124　　课程：软件工程2026秋　　日期：2026-12-04"), size=10)

note = doc.add_paragraph()
note.paragraph_format.space_after = Pt(12)
set_cn(note.add_run("使用说明：灰色【待写】提示为写作提纲，成文后请删除；表格中的数据均已实测，可直接保留。"),
       size=9.5, color=(0x88, 0x88, 0x88), italic=True)

# ---------------------------------------------------------------- 1
h("一、项目与实验目标", 1)
prompt("说明本项目承接实验一的二手交易系统需求与实验二的设计；说明本次实现的语言选型（C++17）、"
       "构建工具（CMake + MSVC）与总体目标；说明图形界面不作强制要求，故选择命令行界面。")
blank(4)

# ---------------------------------------------------------------- 2
h("二、从 UML 到代码", 1)
h("2.1 模块划分", 2)
prompt("对照实验二的组件图，说明六类服务与两个基础设施抽象的划分理由；说明为什么把状态机单独成文件。")
blank(3)

h("2.2 UML 与代码的对应关系", 2)
table(
    ["实验二 UML", "代码落点", "说明"],
    [
        ["类图", "include/trade/model.hpp", "六个实体 + 五个枚举"],
        ["状态图", "src/state_machine.cpp", "14 条转换集中在一张 constexpr 表"],
        ["组件图", "include/trade/services.hpp", "六类服务，依赖注入 Database 与 Clock"],
        ["时序图", "src/reservation_service.cpp: Create()", "幂等 → 唯一预约 → 版本校验 → 状态联动"],
        ["用例图", "src/main.cpp + 各服务方法", "每个用例对应一个服务方法"],
    ],
    widths=[3.2, 6.6, 6.0],
)

h("2.3 关键实现", 2)
prompt("挑 2–3 个点展开，建议：① 状态机用表驱动而非 switch；② 唯一有效预约与 24 小时幂等如何实现，"
       "以及顺序为什么不能颠倒；③ 乐观锁版本号如何拦截旧页面操作；④ 时钟抽象如何让 48 小时自动完成可测。")
blank(6)

# ---------------------------------------------------------------- 3
h("三、代码规模与构建运行", 1)
h("3.1 规模", 2)
table(
    ["分类", "文件数", "总行数", "有效代码行"],
    [
        ["include（头文件）", "4", "529", "364"],
        ["src（实现）", "8", "1554", "1353"],
        ["tests（用例）", "5", "547", "418"],
        ["tests（夹具）", "2", "114", "89"],
        ["合计", "19", "2744", "2224"],
    ],
    widths=[5.0, 2.6, 3.0, 3.4],
)
prompt("说明 >1500 行的要求已达到（有效 2224 行）；说明统计口径（不含注释行）。")
blank(2)

h("3.2 构建与运行", 2)
prompt("贴出 cmake 配置与构建命令、编译器版本、构建成功的关键输出；说明可执行文件位置。")
blank(4)

h("3.3 测试结果", 2)
prompt("说明 28 个单元测试的分组与覆盖点，贴出最后的汇总行（共 28 个用例，失败 0 个）。"
       "建议列出 3–4 个最有价值的用例及它验证的业务规则。")
blank(4)

# ---------------------------------------------------------------- 4
h("四、代码风格检查与整改", 1)
prompt("说明使用 cpplint（Google C++ Style）检查，命令与参数；说明首轮 47 个告警、整改后 0 告警。")
blank(3)
table(
    ["问题类别", "数量", "处理方式"],
    [
        ["build/header_guard", "12", "保护宏改为路径式 LAB3_CODE_INCLUDE_TRADE_CORE_HPP_"],
        ["build/include_what_you_use", "16", "补齐 <string> <vector> <map> <utility> 等直接依赖"],
        ["build/include_order", "13", "自身头 → C++ 系统头 → 其他项目头"],
        ["build/include_subdir", "6", "测试头改为 tests/harness.hpp 写法，CMake 增设 include 路径"],
    ],
    widths=[4.6, 2.0, 9.2],
)
prompt("补充：整改过程中遇到的具体问题，例如自动补 include 反而破坏了顺序，如何二次修正。")
blank(3)

# ---------------------------------------------------------------- 5
h("五、AI 辅助实现过程", 1)
prompt("按任务书要求写：让大模型做了什么、生成内容是否符合预期、不符合时怎么处理。"
       "建议用素材包里第 7 节的三处真实错误作为案例，说明“生成 → 测试 → 修正”的闭环。")
blank(6)

# ---------------------------------------------------------------- 6
h("六、Git 管理", 1)
prompt("说明本地仓库与远程仓库（GitHub）、分支与标签策略；贴出 git log 关键提交。")
blank(3)
table(
    ["提交", "标签", "内容"],
    [
        ["10cc227", "lab3-code", "实验三：C++ 实现（领域模型/六类服务/CLI/28 个单元测试）"],
        ["5eb29ef", "lab2-final", "实验二定稿"],
        ["437da0b", "lab2-ai-draft", "实验二 AI 初稿"],
    ],
    widths=[2.8, 3.4, 9.6],
)

# ---------------------------------------------------------------- 7
h("七、不足与改进", 1)
prompt("如实写：当前为内存数据库、无持久化；并发仅在单进程内用查询保证，未加真正的行锁；"
       "未做 Web 层与图形界面；统计口径仍需细化。")
blank(3)

doc.save(OUT)
print("saved:", OUT)
