# -*- coding: utf-8 -*-
"""生成精简版实验三报告模板：五章，只保留任务书要求的内容。"""
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.environ.get("LAB3_TPL", "实验报告-模板.docx"))

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.3)
sec.left_margin = sec.right_margin = Cm(2.5)

normal = doc.styles["Normal"]
normal.font.name = "宋体"
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
normal.paragraph_format.line_spacing = 1.3
normal.paragraph_format.space_after = Pt(4)


def set_cn(run, name="宋体", size=10.5, bold=False, color=None, italic=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if color:
        run.font.color.rgb = RGBColor(*color)


for lvl, size in ((1, 14), (2, 11.5)):
    st = doc.styles[f"Heading {lvl}"]
    st.font.name = "黑体"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
    st.paragraph_format.space_before = Pt(8 if lvl == 1 else 4)
    st.paragraph_format.space_after = Pt(4)


def h(text, level=1):
    return doc.add_heading(text, level=level)


def prompt(text):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(4)
    set_cn(par.add_run("【待写】" + text), size=9.5, color=(0x99, 0x99, 0x99), italic=True)
    return par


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
        par.paragraph_format.space_after = Pt(1)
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
            par.paragraph_format.space_after = Pt(1)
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
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return t


def mono(lines, caption=None):
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Pt(10)
    par.paragraph_format.space_after = Pt(6)
    par.paragraph_format.line_spacing = 1.1
    pPr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), "F5F6F8")
    pPr.append(shd)
    for i, line in enumerate(lines):
        run = par.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(8.5)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
        for t in run._element.iter(qn("w:t")):
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        if i < len(lines) - 1:
            run.add_break()
    if caption:
        cap = doc.add_paragraph()
        cap.paragraph_format.left_indent = Pt(10)
        cap.paragraph_format.space_after = Pt(8)
        set_cn(cap.add_run(caption), size=8.5, color=(0x66, 0x66, 0x66))


# ---------------------------------------------------------------- 标题
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.paragraph_format.space_before = Pt(4)
title.paragraph_format.space_after = Pt(2)
set_cn(title.add_run("实验三　软件实现与构建"), name="黑体", size=20, bold=True)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
sub.paragraph_format.space_after = Pt(6)
set_cn(sub.add_run("校园二手交易系统（C++17）"), name="黑体", size=12)

info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
info.paragraph_format.space_after = Pt(10)
set_cn(info.add_run("王龙翔　241220124　软件工程2026秋　2026-12-04"), size=9.5)

note = doc.add_paragraph()
note.paragraph_format.space_after = Pt(6)
set_cn(note.add_run("说明：灰色【待写】为提示，成文后删除；表格数据均为实测，可直接保留。"),
       size=8.5, color=(0x99, 0x99, 0x99), italic=True)

# ---------------------------------------------------------------- 一
h("一、实现概述", 1)
prompt("一段话说清：用什么语言、为什么选它；有无图形界面及原因。")
prompt("一段话说清：从 UML 到代码是怎么落的——模块怎么分、状态机怎么表达。")

table(
    ["模块", "代码位置", "职责"],
    [
        ["领域模型", "core.hpp / model.hpp", "六个实体、五个枚举、内存数据库"],
        ["状态机", "state_machine.cpp", "八状态、14 条合法转换"],
        ["服务层", "user / product / reservation / query / log_service.cpp", "五类业务服务"],
        ["入口", "main.cpp", "交互模式、--demo、--script"],
        ["测试", "tests/", "28 个用例 + 极简框架"],
    ],
    widths=[2.4, 8.0, 5.2],
)

table(
    ["实验二 UML", "代码落点"],
    [
        ["类图", "include/trade/model.hpp"],
        ["状态图", "src/state_machine.cpp（14 条转换的 constexpr 表）"],
        ["组件图", "include/trade/services.hpp（注入 Database 与 Clock）"],
        ["时序图", "src/reservation_service.cpp: Create()"],
        ["用例图", "src/main.cpp 的命令 + 各服务方法"],
    ],
    widths=[3.6, 12.0],
)

# ---------------------------------------------------------------- 二
h("二、规模与构建运行", 1)
table(
    ["分类", "文件数", "总行数", "有效代码行"],
    [
        ["include", "4", "530", "364"],
        ["src", "8", "1632", "1421"],
        ["tests", "7", "664", "510"],
        ["合计", "19", "2826", "2295"],
    ],
    widths=[4.0, 2.6, 3.0, 3.4],
)
prompt("一句说明统计口径（是否含空行与注释）；一句说明是否达到 1500 行要求。")

mono([
    "cmake -S . -B build -G \"Visual Studio 17 2022\" -A x64",
    "cmake --build build --config Release",
    ".\\build\\Release\\trade_tests.exe",
    ".\\build\\Release\\trade_cli.exe --demo",
], "构建与运行命令")

prompt("贴 build.log 的关键几行（各源文件编译 + 链接成功），并说明编译器版本。")
prompt("贴运行结果：--demo 输出节选，或插入终端窗口截图（evidence/cli-live.png）。")

# ---------------------------------------------------------------- 三
h("三、测试与代码质量", 1)
table(
    ["模块", "用例数", "覆盖点"],
    [
        ["状态机", "4", "合法/非法转换、终态、须重新审核"],
        ["用户", "6", "注册登录、重复账号、锁定、管理员引导"],
        ["商品", "8", "发布流程、驳回原因、越权、版本号、图片规则、下架限制"],
        ["预约", "10", "唯一预约、幂等、旧版本、确认完成、48 小时自动完成"],
        ["合计", "28", "全部通过"],
    ],
    widths=[2.4, 2.2, 11.0],
)
prompt("挑 2–3 条最有价值的用例，说明它验证了实验一哪条需求。")

table(
    ["cpplint 问题类别", "数量", "处理方式"],
    [
        ["header_guard", "12", "保护宏改为路径式"],
        ["include_what_you_use", "16", "补齐缺失的标准库头"],
        ["include_order", "13", "自身头 → 系统头 → 项目头"],
        ["include_subdir", "6", "测试头改 tests/ 写法"],
    ],
    widths=[4.6, 2.0, 9.0],
)
prompt("一句总结：首轮 47 个告警整改为 0。")

# ---------------------------------------------------------------- 四
h("四、AI 辅助实现", 1)
prompt("说清：让 AI 做了什么、你怎么检查生成的代码、哪一次不符合预期、你如何修正。")

table(
    ["缺陷", "发现手段", "修法"],
    [
        ["幂等判断顺序错（重复提交被误判）", "单元测试", "幂等前置到状态判断之前"],
        ["App 成员初始化顺序错", "读代码", "重排成员声明"],
        ["测试框架返回 const 引用却被赋值", "编译器", "改为非 const 引用"],
        ["无预约时成功率显示 -1%", "手工运行", "新增格式化函数，-1 显示为 —"],
    ],
    widths=[7.0, 2.6, 6.0],
)
prompt("两句话的结论：四类缺陷需要四种手段，说明测试与运行各自不可替代。")

# ---------------------------------------------------------------- 五
h("五、版本管理与不足", 1)
table(
    ["提交", "内容"],
    [
        ["10cc227（tag: lab3-code）", "初版实现：领域模型、五类服务、CLI、28 个测试"],
        ["8b62ef9", "修复显示 -1% 的问题"],
        ["8108656", "清理死代码与重复逻辑"],
        ["28be933", "重构报告素材与证据"],
    ],
    widths=[5.4, 10.2],
)
prompt("一句说明远程仓库地址与分支。")
prompt("三条不足，建议从：内存存储无持久化 / 无真正并发锁 / 无图形界面 中选，并结合实验四的测试计划。")

doc.save(OUT)
print("saved:", OUT)
