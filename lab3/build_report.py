# -*- coding: utf-8 -*-
"""生成实验三报告：在实验报告-模板.docx 的五章结构上补全正文（精简口语版）。

表格沿用模板中的实测数据；表格宽度改为显式 tblGrid + tblW，
避免不同渲染器（Word / LibreOffice）按等分列宽重排。
"""
import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "实验报告.docx")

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


def add_inline(par, text):
    """写入正文；反引号包裹的片段按行内代码（Consolas）排版。"""
    for i, seg in enumerate(text.split("`")):
        if not seg:
            continue
        if i % 2 == 1:
            run = par.add_run(seg)
            set_cn(run, name="Consolas", size=9.5)
            for t in run._element.iter(qn("w:t")):
                t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        else:
            set_cn(par.add_run(seg), size=10.5)


def body(text, lead=None, keep_next=False):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    par.paragraph_format.first_line_indent = Cm(0.74)
    par.paragraph_format.space_after = Pt(5)
    par.paragraph_format.keep_with_next = keep_next
    if lead:
        set_cn(par.add_run(lead), name="黑体", size=10.5)
    add_inline(par, text)
    return par


def caption(text):
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Pt(10)
    par.paragraph_format.space_after = Pt(8)
    set_cn(par.add_run(text), size=8.5, color=(0x66, 0x66, 0x66))
    return par


def table(headers, rows, widths, font_size=9):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False

    twips = [int(round(w / 2.54 * 1440)) for w in widths]
    tblPr = t._tbl.tblPr
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    tblW.set(qn("w:type"), "dxa")
    tblW.set(qn("w:w"), str(sum(twips)))
    for col, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), twips):
        col.set(qn("w:w"), str(w))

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
    for r in t.rows:
        for i, w in enumerate(widths):
            r.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return t


def mono(lines, cap=None):
    par = doc.add_paragraph()
    par.paragraph_format.left_indent = Pt(10)
    par.paragraph_format.space_after = Pt(6)
    par.paragraph_format.line_spacing = 1.1
    par.paragraph_format.keep_together = True
    par.paragraph_format.keep_with_next = True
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
    if cap:
        caption(cap)


# ------------------------------------------------------------------ 标题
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

# ------------------------------------------------------------------ 一
h("一、实现概述", 1)
body("这个实验把实验二的设计写成了能跑的程序：C++17，VS 2022 的 MSVC 19.43，CMake 4.0.0。"
     "选 C++ 的理由很实在——实验二类图里画的是类、状态图里画的是状态，直接落成 class 和 enum 就行，"
     "不用换个说法再翻一遍；实验四还要做静态分析和缺陷统计，C++ 的强类型加上 cpplint、编译器的 /W4，"
     "正好当检查工具用。")
body("界面做的是命令行，没有图形界面。任务书没强制要求，更主要的原因是实验四要写自动化测试："
     "命令行可以用管道喂命令、按文本比对输出，比 GUI 好驱动。程序有三个入口：交互模式一条条读命令，"
     "`--demo` 跑一段内置的完整流程，`--script <文件>` 按文件逐行回显执行。")
body("代码分三块。`model.hpp` 放六个实体、五个枚举和一个内存数据库 `Database`，只负责存取，"
     "不写业务；`services.hpp` 声明五类服务（用户、商品、预约、查询统计、日志），它们只依赖 "
     "`Database` 和 `Clock` 两个接口，不碰界面，也没有全局变量；`main.cpp` 只管解析命令、打印结果。"
     "这样分最直接的好处是测试好写：装配一个 `Database`、塞一个 `FakeClock`，不用启动程序就能把商品"
     "做到“已发布、已预约”的状态。")
body("商品状态机单独放在 `state_machine.cpp`。八种状态、十四条转换全部写在一张 constexpr 表里，"
     "业务代码只调 `ProductService::Transit` 做转换；转换不合法时，错误信息里带上起始状态和目标状态。"
     "以后加状态只改这张表，不用在几个服务里到处找 if。")
body("和实验二类图有一处不一样：`ProductImage` 的“序号”字段删掉了，上传顺序和封面直接用 vector 的"
     "顺序表示，少一个要同步维护的字段。")

table(
    ["模块", "代码位置", "职责"],
    [
        ["领域模型", "core.hpp / model.hpp", "六个实体、五个枚举、内存数据库"],
        ["状态机", "state_machine.cpp", "八状态、14 条合法转换"],
        ["服务层", "user / product / reservation / query / log_service.cpp", "五类业务服务"],
        ["入口", "main.cpp", "交互模式、--demo、--script"],
        ["测试", "tests/", "28 个用例 + 极简框架"],
    ],
    widths=[2.4, 7.2, 6.4],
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
    widths=[3.4, 12.6],
)

body("状态机就一张 14 项的转换表，`CanTransit`、`AllowedTargets`、`IsTerminal` 都从表里推。CLI 的 "
     "`state` 命令把表原样打出来，跑一下程序就能和实验二的状态图对照；测试里还固定了已发布 3 条、"
     "已预约 4 条、已成交 0 条出边，表改错了用例会报。",
     lead="① 状态机表驱动。")
body("`ReservationService::Create()` 先查幂等：同一幂等键 24 小时内重复提交，直接返回第一次的预约；"
     "再查商品有没有有效预约，最后才查商品状态和版本号。这个顺序我一开始写反了——商品已经被预约后，"
     "正常的重试被当成“商品不可预约”拒掉，三个预约用例一起失败。",
     lead="② 幂等判断放在状态判断之前。")
body("商品每次改状态或改信息，`version` 就加 1。改价、预约都要带 `expected_version`，对不上就返回"
     "“商品状态已变化，请刷新后重试”，不写库。",
     lead="③ 版本号。")
body("`Clock` 是个接口，正式运行用 `SystemClock`，测试用 `FakeClock`。48 小时自动完成在测试里就是"
     "推进 47 小时看结果是 0、再推进 2 小时看结果是 1，不用真等两天。",
     lead="④ 时钟。")

# ------------------------------------------------------------------ 二
h("二、规模与构建运行", 1)
table(
    ["分类", "文件数", "总行数", "有效代码行"],
    [
        ["include", "4", "530", "364"],
        ["src", "8", "1632", "1421"],
        ["tests", "7", "664", "510"],
        ["合计", "19", "2826", "2295"],
    ],
    widths=[5.6, 3.0, 3.7, 3.7],
)
body("总行数算空行和注释，有效代码行不算。19 个文件共 2826 行、有效 2295 行，超过 1500 行的要求。"
     "其中 src 的 1421 行是主体，测试 510 行、28 个用例，平均一个用例不到 20 行。")

mono([
    "cmake -S . -B build -G \"Visual Studio 17 2022\" -A x64",
    "cmake --build build --config Release",
    ".\\build\\Release\\trade_tests.exe",
    ".\\build\\Release\\trade_cli.exe --demo",
], "构建与运行命令（PowerShell，工作目录 lab3/code）")

body("构建用 VS 2022 生成器、Release 配置：核心库 7 个源文件、入口 1 个、测试 5 个，一共 13 个翻译"
     "单元。开着 /W4 编译，没有警告，三个目标都链接成功。编译器是 MSVC 19.43.34810.0（14.43 工具集，"
     "Windows SDK 10.0.22621）。")

mono([
    "  1>Checking Build System",
    "   Building Custom Rule .../CMakeLists.txt",
    "   core.cpp",
    "   state_machine.cpp",
    "   log_service.cpp",
    "   user_service.cpp",
    "   product_service.cpp",
    "   reservation_service.cpp",
    "   query_service.cpp",
    "   trade_core.vcxproj -> ...\\Release\\trade_core.lib",
    "   main.cpp",
    "   trade_cli.vcxproj -> ...\\Release\\trade_cli.exe",
    "   test_main.cpp",
    "   test_state_machine.cpp",
    "   test_user.cpp",
    "   test_product.cpp",
    "   test_reservation.cpp",
    "   trade_tests.vcxproj -> ...\\Release\\trade_tests.exe",
], "evidence/build.log 节选（每条是实际输出行，路径中间部分省略）")

body("`--demo` 一共 18 个动作，12 个成功，另外 6 个是故意做的“应拒绝”操作，打印 [失败] 是预期结果"
     "——比如第二个人抢已经被预约的商品，返回 CONFLICT；没传图片就提交审核，返回 INVALID_ARGUMENT。")

mono([
    "3) 并发预约：唯一有效预约 + 幂等 + 旧版本",
    "  [OK]   买家 A 发起预约",
    "  [OK]   买家 A 重复提交（同一幂等键）",
    "    两次返回的预约 id：16 / 16（应相同）",
    "  [失败] 买家 B 抢同一商品（应失败）  (CONFLICT) 商品已被预约",
    "",
    "5) 48 小时自动完成（用可推进的时钟验证）",
    "  [OK]   卖家请求完成",
    "    推进 47 小时，自动完成数量：0（应为 0）",
    "    再推进 2 小时，自动完成数量：1（应为 1）",
    "    商品状态：已成交",
], "evidence/demo-run.txt 节选（两段，中间省略）")

body("命令分发抽成了 `RunCommand`，交互模式、`--demo`、`--script` 三种入口共用一套，不会出现某个"
     "入口行为不一样。用 `--script` 跑 `demo_commands.txt` 的输出在 evidence/script-run.txt，"
     "里面的 `stats` 在没有预约时把成功率显示成“—（暂无预约）”，不是 -1%。完整截图在 "
     "evidence/cli-live.png。")

# ------------------------------------------------------------------ 三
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
    widths=[2.6, 2.2, 11.2],
)
body("28 个用例全部通过。测试框架是 `tests/harness.hpp` 里自己写的：`TEST_CASE` 把用例注册到一张表，"
     "`CHECK` / `CHECK_EQ` 记下失败位置，跑完输出“共 28 个用例，失败 0 个”。没引 gtest，因为用到的"
     "就这三件事。")
body("第一个人预约成功后商品变已预约，第二个人拿着新版本号来抢也拿到 `kConflict`，预约记录只有 1 条。"
     "这里的“并发”是单进程里两次顺序调用模拟的，真多线程留给实验四。",
     lead="Reservation_OnlyOneActivePerProduct（REQ-010）：")
body("同一个幂等键提交两次，返回同一个预约 id，记录数还是 1；推进 24 小时加 1 秒后这个键失效，"
     "再提交就被唯一预约的规则挡下。",
     lead="Reservation_IdempotentWithinWindow（REQ-019）：")
body("推进 47 小时自动完成数是 0、预约还是已确认；再推进 2 小时变成 1，商品转已成交。",
     lead="Reservation_AutoCompleteAfter48Hours（REQ-013）：")

table(
    ["cpplint 问题类别", "数量", "处理方式"],
    [
        ["header_guard", "12", "保护宏改为路径式"],
        ["include_what_you_use", "16", "补齐缺失的标准库头"],
        ["include_order", "13", "自身头 → 系统头 → 项目头"],
        ["include_subdir", "6", "测试头改 tests/ 写法"],
    ],
    widths=[5.0, 2.2, 8.8],
)
body("首轮 47 个告警，按上表四类改完是 0。中间返工了两次：脚本批量补 include 时，把新加的 `<string>`、"
     "`<vector>` 插到了项目头后面，反而多出 13 个 include_order，只能整体重排一遍；测试头改成 "
     "`tests/harness.hpp` 的写法后，CMake 得把项目根加进 include 路径，不然编译直接找不到文件。"
     "自动脚本只管“缺什么”，管不了“放哪”。")

# ------------------------------------------------------------------ 四
h("四、AI 辅助实现", 1)
body("AI 做的事：四个头文件的接口和枚举、五类服务的实现、CLI 的三种模式、28 个用例、CMake 配置，"
     "还有 cpplint 的整改脚本。")
body("做法是分四段生成：先出接口和枚举，确认命名跟需求编号对得上；再实现服务；然后生成测试；最后写 "
     "`main.cpp` 和构建配置。每段完了先编译、跑一遍已有测试，出问题就停在这一段。一次性全要过来，"
     "一个接口理解错会连带十来个调用点一起错，很难判断从哪开始查。另外，提示里带上需求编号比笼统"
     "说一句管用，比如“实现 REQ-010 的唯一有效预约”就比“实现预约功能”产出得准。")
body("检查分几层：编译（/W4 没警告才继续）、跑测试、cpplint、自己跑 `--demo` 和 `--script`，"
     "另外会读一遍 diff，重点看初始化的先后顺序、引用和返回类型、判断的先后这些工具看不出来的地方。"
     "实际抓到四类问题：", keep_next=True)

table(
    ["缺陷", "发现手段", "修法"],
    [
        ["预约幂等判断排在状态判断之后（重复提交被误判）", "单元测试", "幂等和唯一预约检查一起前移"],
        ["App 成员初始化顺序错（users 用到还没构造的 log）", "读代码", "重排成员声明顺序"],
        ["测试框架返回 const 引用却被赋值", "编译器", "改为返回非 const 引用"],
        ["无预约时成功率显示 -1%", "手工运行", "新增 RateText()，-1 显示为“—”"],
    ],
    widths=[6.4, 2.6, 7.0],
)
body("第一个最典型。改完顺序后三个预约用例一起挂，一开始以为测试写错了，后来逐行读 `Create()` 才发现"
     "幂等判断排在“商品是否已发布”后面：重复提交的时候商品已经是“已预约”，请求先被状态检查拦掉，"
     "根本走不到幂等分支。修的时候把唯一有效预约的检查也一起往前挪了，不然第二次提交还是会先撞上"
     "“商品已被预约”。")
body("四个缺陷也分别只有一种手段能发现：第一个靠测试，第二个靠读代码，第三个编译器直接报，第四个要"
     "真跑起来才看得见。四个都补不上别人的位置。")

# ------------------------------------------------------------------ 五
h("五、版本管理与不足", 1)
table(
    ["提交", "内容"],
    [
        ["8108656", "清理死代码与重复逻辑（-4 处死代码、-3 处重复），统计接口接入 CLI"],
        ["55f2ac7", "新增 --script 脚本演示模式，交互与脚本共用命令分发；同步行数统计"],
        ["809656f", "素材包补充第四处缺陷（运行期发现的显示问题）"],
        ["8b62ef9", "修复空分母时成功率显示为 -1% 的问题"],
        ["8d33d09", "报告模板、素材包、打包脚本与构建证据"],
        ["10cc227（tag: lab3-code）", "初版实现：领域模型、五类服务、CLI、28 个单元测试"],
    ],
    widths=[5.6, 10.4],
)
body("仓库是 https://github.com/Marlatinda666/se-lab，分支 `master`，`lab3-code` 这个标签打在初版"
     "`10cc227` 上。基本上一次提交对应一个能验证的改动：先提交能编译、能测的初版并打标签，再修显示"
     "问题、补脚本模式、清理死代码，每次提交后测试都重跑一遍。")
body("清理用的是自己写的 `tools/scan_dead_code.py`，扫三类：匿名命名空间里的函数有没有人调、头文件里"
     "的方法有没有调用者、结构体字段是不是只写不读。扫完删了 4 处死代码（比如 `IsOwner()`、"
     "`AppContext::log`），把 `Cancel`、`Reject`、`Complete` 三处一样的收尾合并成 "
     "`ApplyProductStatus()`，又把 `CountByCategory`、`ReservationCountOf`、`HasRole`、`failure_count` "
     "这四个写了却没人用的接口接进了 `stats`。`HasRole` 接到 `IsAdmin` 的时候发现被锁定的管理员还能"
     "审核，顺手修了。行数从 2821 变成 2826，还多了 5 行——删的都是零碎，接统计接口反而写得多。")
body("不足有三条，都和后面的实验有关。", keep_next=True)
body("一是数据放在内存里，进程一退就没了，REQ-022 要求的备份和恢复完全没做。下一步把 `Database` "
     "抽成接口，先接 SQLite 试试持久化，再换 MySQL，顺便补迁移和备份脚本。")
body("二是并发只在单进程里用“先查后写”模拟，没有真的多线程和行锁。唯一预约、幂等、版本号这三条规则"
     "在单线程下成立，多线程同时进 `Create()` 会不会双写没测过；REQ-017、REQ-023 的响应时间（1 万"
     "商品、20 并发）也没压测。这块正好留给实验四：用多线程客户端同时打 `Create()` 和 `Approve()`，"
     "看能不能突破唯一约束，再决定加行锁还是靠数据库的唯一索引。")
body("三是展示层没有单元测试，`main.cpp` 的输出只能靠手工跑着看，第 4 个缺陷就是这么漏过去的。"
     "把 `RateText`、`PrintProduct` 这类纯格式化的函数抽出来做文本比对，比等人眼在终端里发现靠谱。")

doc.core_properties.author = "王龙翔"
doc.core_properties.last_modified_by = "王龙翔"
doc.core_properties.title = "实验三　软件实现与构建：校园二手交易系统（C++17）"
doc.core_properties.comments = ""

doc.save(OUT)
print("saved:", OUT)
