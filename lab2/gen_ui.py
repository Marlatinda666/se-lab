# -*- coding: utf-8 -*-
"""生成 8 个界面的 HTML 原型，供 Chrome 渲染成 PNG。"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "UI", "src")
os.makedirs(SRC, exist_ok=True)

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
:root{
  --primary:#2563eb; --primary-dark:#1d4ed8; --primary-soft:#eff4ff;
  --bg:#f5f7fb; --card:#ffffff; --text:#111827; --muted:#6b7280;
  --border:#e5e7eb; --success:#16a34a; --success-soft:#e8f7ee;
  --warn:#d97706; --warn-soft:#fef3e2; --danger:#dc2626; --danger-soft:#fdeceb;
  --info:#0891b2; --info-soft:#e6f6fa;
}
body{
  font-family:"Microsoft YaHei","PingFang SC","Segoe UI",sans-serif;
  background:var(--bg); color:var(--text); width:1440px; height:900px; overflow:hidden;
  -webkit-font-smoothing:antialiased;
}
.titlebar{display:flex;align-items:center;justify-content:space-between;height:56px;
  padding:0 24px;background:#fff;border-bottom:1px solid var(--border);}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;font-size:16px;}
.logo{width:26px;height:26px;border-radius:8px;background:linear-gradient(135deg,#2563eb,#60a5fa);
  color:#fff;display:flex;align-items:center;justify-content:center;font-size:14px;}
.nav{display:flex;gap:26px;font-size:14px;color:var(--muted);}
.nav .on{color:var(--primary);font-weight:600;position:relative;}
.nav .on::after{content:"";position:absolute;left:0;right:0;bottom:-19px;height:2px;background:var(--primary);}
.user{display:flex;align-items:center;gap:10px;font-size:13px;color:var(--muted);}
.avatar{width:30px;height:30px;border-radius:50%;background:#dbeafe;color:#1d4ed8;
  display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:600;}
.shell{display:flex;height:844px;}
.side{width:216px;background:#fff;border-right:1px solid var(--border);padding:18px 12px;}
.side .group{font-size:11px;color:#9ca3af;padding:14px 12px 8px;letter-spacing:.5px;}
.side a{display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:8px;
  font-size:14px;color:#374151;text-decoration:none;margin-bottom:2px;}
.side a.on{background:var(--primary-soft);color:var(--primary);font-weight:600;}
.side .ico{width:18px;text-align:center;opacity:.85;}
.main{flex:1;padding:22px 28px;overflow:hidden;}
h1.page{font-size:20px;font-weight:700;margin-bottom:4px;}
.sub{font-size:13px;color:var(--muted);margin-bottom:18px;}
.card{background:var(--card);border:1px solid var(--border);border-radius:12px;}
.row{display:flex;gap:16px;}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;height:36px;
  padding:0 16px;border-radius:8px;font-size:13px;font-weight:600;border:1px solid transparent;
  background:var(--primary);color:#fff;cursor:pointer;}
.btn.ghost{background:#fff;border-color:var(--border);color:#374151;}
.btn.danger{background:#fff;border-color:#f4c7c3;color:var(--danger);}
.btn.sm{height:30px;padding:0 12px;font-size:12px;border-radius:7px;}
.badge{display:inline-flex;align-items:center;height:22px;padding:0 9px;border-radius:11px;
  font-size:12px;font-weight:600;}
.b-green{background:var(--success-soft);color:var(--success);}
.b-blue{background:var(--primary-soft);color:var(--primary);}
.b-warn{background:var(--warn-soft);color:var(--warn);}
.b-grey{background:#f3f4f6;color:#6b7280;}
.b-red{background:var(--danger-soft);color:var(--danger);}
.b-cyan{background:var(--info-soft);color:var(--info);}
table{width:100%;border-collapse:collapse;font-size:13px;}
th{text-align:left;font-weight:600;color:var(--muted);font-size:12px;padding:12px 14px;
  border-bottom:1px solid var(--border);background:#fafbfd;}
td{padding:13px 14px;border-bottom:1px solid #f1f3f7;color:#374151;}
tr:last-child td{border-bottom:none;}
.field{margin-bottom:14px;}
.label{font-size:13px;color:#374151;margin-bottom:6px;font-weight:600;}
.input{width:100%;height:38px;border:1px solid var(--border);border-radius:8px;padding:0 12px;
  font-size:13px;color:#111827;background:#fff;display:flex;align-items:center;}
.input.ph{color:#9ca3af;}
.hint{font-size:12px;color:#9ca3af;margin-top:6px;}
"""


def page(title, body, extra_css=""):
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<title>{title}</title><style>{CSS}{extra_css}</style></head><body>{body}</body></html>"""


def topbar(active, role="买家"):
    navs = ["首页", "商品", "我的预约", "消息"]
    items = "".join(
        f'<span class="{"on" if n == active else ""}">{n}</span>' for n in navs
    )
    return f"""<div class="titlebar">
  <div class="brand"><div class="logo">二</div>校园二手</div>
  <div class="nav">{items}</div>
  <div class="user"><span>{role}</span><div class="avatar">王</div></div>
</div>"""


def sidebar(active, role="seller"):
    if role == "seller":
        groups = [("常用", [("发布商品", False), ("我的商品", active == "我的商品"),
                            ("预约处理", active == "预约处理")]),
                  ("账户", [("个人资料", False), ("消息通知", False)])]
        icos = {"发布商品": "＋", "我的商品": "▦", "预约处理": "✉", "个人资料": "☺", "消息通知": "◔"}
    else:
        groups = [("运营", [("审核队列", active == "审核队列"), ("违规处理", False),
                            ("统计看板", active == "统计看板")]),
                  ("系统", [("操作日志", False), ("用户管理", False)])]
        icos = {"审核队列": "☑", "违规处理": "⚠", "统计看板": "◧", "操作日志": "≡", "用户管理": "☺"}
    html = '<div class="side">'
    for gname, items in groups:
        html += f'<div class="group">{gname}</div>'
        for name, on in items:
            html += f'<a class="{"on" if on else ""}"><span class="ico">{icos[name]}</span>{name}</a>'
    html += "</div>"
    return html


# ---------------------------------------------------------------- 1 登录
login = page("登录", f"""
<div style="display:flex;height:900px;">
  <div style="flex:1.15;background:linear-gradient(140deg,#1e3a8a,#2563eb 55%,#60a5fa);
       color:#fff;padding:72px 64px;position:relative;overflow:hidden;">
    <div style="display:flex;align-items:center;gap:12px;font-size:19px;font-weight:700;">
      <div style="width:34px;height:34px;border-radius:10px;background:rgba(255,255,255,.18);
           display:flex;align-items:center;justify-content:center;">二</div>校园二手交易
    </div>
    <div style="margin-top:150px;font-size:44px;font-weight:700;line-height:1.35;letter-spacing:1px;">
      让闲置物品<br>在校园里重新流动
    </div>
    <div style="margin-top:22px;font-size:16px;line-height:1.9;color:rgba(255,255,255,.82);max-width:440px;">
      线下当面交易，不涉及支付与物流。发布、审核、预约、成交流程全部留痕可查。
    </div>
    <div style="margin-top:56px;display:flex;gap:44px;font-size:14px;color:rgba(255,255,255,.75);">
      <div><div style="font-size:26px;font-weight:700;color:#fff;">1,024</div>在售商品</div>
      <div><div style="font-size:26px;font-weight:700;color:#fff;">96.3%</div>预约成功率</div>
      <div><div style="font-size:26px;font-weight:700;color:#fff;">0 元</div>平台手续费</div>
    </div>
    <div style="position:absolute;right:-120px;bottom:-120px;width:420px;height:420px;
         border-radius:50%;background:rgba(255,255,255,.06);"></div>
  </div>
  <div style="flex:1;background:#fff;display:flex;align-items:center;justify-content:center;">
    <div style="width:380px;">
      <div style="font-size:26px;font-weight:700;margin-bottom:8px;">欢迎回来</div>
      <div style="font-size:13px;color:#6b7280;margin-bottom:32px;">登录后即可发布商品、管理预约</div>
      <div style="display:flex;gap:28px;border-bottom:1px solid #e5e7eb;margin-bottom:26px;">
        <div style="padding-bottom:12px;font-size:14px;font-weight:600;color:#2563eb;
             border-bottom:2px solid #2563eb;">账号登录</div>
        <div style="padding-bottom:12px;font-size:14px;color:#9ca3af;">注册新账号</div>
      </div>
      <div class="field"><div class="label">手机号 / 邮箱</div>
        <div class="input">2026wang@smail.nju.edu.cn</div></div>
      <div class="field"><div class="label">密码</div>
        <div class="input" style="justify-content:space-between;">
          <span>••••••••••</span><span style="color:#9ca3af;">👁</span></div>
        <div class="hint">连续输错 5 次将锁定账号 10 分钟</div></div>
      <div style="display:flex;justify-content:space-between;align-items:center;margin:20px 0 24px;font-size:13px;">
        <label style="display:flex;gap:7px;align-items:center;color:#374151;">
          <span style="width:15px;height:15px;border-radius:4px;background:#2563eb;color:#fff;
                display:flex;align-items:center;justify-content:center;font-size:10px;">✓</span>
          下次自动登录</label>
        <span style="color:#2563eb;">忘记密码？</span>
      </div>
      <div class="btn" style="width:100%;height:44px;font-size:15px;">登 录</div>
      <div style="text-align:center;margin-top:18px;font-size:12px;color:#9ca3af;">
        管理员账号由超级管理员后台分配，不支持自助注册
      </div>
    </div>
  </div>
</div>""")

# ---------------------------------------------------------------- 2 商品列表
cards = [
    ("罗技 MX Master 3S 鼠标", "九成新，无磕碰，附原装接收器", "¥ 399", "数码外设", "刚刚", "#dbeafe"),
    ("《算法导论》第三版", "仅翻过前两章，无笔记", "¥ 45", "教材书籍", "12 分钟前", "#dcfce7"),
    ("美的 6L 迷你洗衣机", "毕业出，宿舍可用，功能正常", "¥ 260", "生活电器", "1 小时前", "#fef3c7"),
    ("Nintendo Switch OLED", "含两卡带，充电器齐全", "¥ 1,580", "数码外设", "2 小时前", "#fae8ff"),
    ("宿舍折叠书桌 80cm", "自提，需自行搬运", "¥ 35", "家具", "3 小时前", "#e0f2fe"),
    ("AirPods Pro 2 充电盒", "仅充电盒，耳机丢失", "¥ 120", "数码配件", "5 小时前", "#fee2e2"),
    ("Canon EOS 750D 单反套机", "快门 2 万次内，含 18-55 镜头", "¥ 2,100", "数码外设", "昨天", "#e9d5ff"),
    ("小米移动电源 20000mAh", "买多了，全新未拆封", "¥ 55", "数码配件", "昨天", "#ccfbf1"),
]
card_html = ""
for name, desc, price, cat, t, bg in cards:
    card_html += f"""
    <div class="card" style="overflow:hidden;">
      <div style="height:132px;background:{bg};display:flex;align-items:center;justify-content:center;
           color:#94a3b8;font-size:12px;">商品图</div>
      <div style="padding:12px 14px 14px;">
        <div style="font-size:14px;font-weight:600;margin-bottom:6px;">{name}</div>
        <div style="font-size:12px;color:#6b7280;height:32px;line-height:1.5;overflow:hidden;">{desc}</div>
        <div style="display:flex;justify-content:space-between;align-items:center;margin-top:10px;">
          <span style="color:#dc2626;font-size:17px;font-weight:700;">{price}</span>
          <span class="badge b-grey">{t}</span>
        </div>
        <div style="margin-top:10px;font-size:12px;color:#9ca3af;">{cat} · 卖家 李同学</div>
      </div>
    </div>"""

list_page = page("商品列表", topbar("商品") + f"""
<div style="padding:22px 28px;">
  <div style="display:flex;gap:12px;align-items:center;margin-bottom:18px;">
    <div class="input" style="width:420px;color:#9ca3af;">🔍 搜索标题或描述关键词…</div>
    <div class="input" style="width:130px;color:#374151;">全部分类 ▾</div>
    <div class="input" style="width:110px;color:#374151;">状态 ▾</div>
    <div class="input" style="width:190px;color:#374151;">¥ 价格区间 ▾</div>
    <div class="btn" style="margin-left:auto;">筛选</div>
  </div>
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
    <div style="font-size:13px;color:#6b7280;">共 <b style="color:#111827;">128</b> 件商品，按发布时间倒序</div>
    <div style="font-size:13px;color:#9ca3af;">每页 20 条</div>
  </div>
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px;">{card_html}</div>
  <div style="display:flex;justify-content:center;gap:8px;margin-top:18px;font-size:13px;">
    <span style="width:32px;height:32px;border:1px solid #e5e7eb;border-radius:8px;background:#fff;
      display:flex;align-items:center;justify-content:center;color:#9ca3af;">‹</span>
    <span style="width:32px;height:32px;border-radius:8px;background:#2563eb;color:#fff;
      display:flex;align-items:center;justify-content:center;">1</span>
    <span style="width:32px;height:32px;border:1px solid #e5e7eb;border-radius:8px;background:#fff;
      display:flex;align-items:center;justify-content:center;">2</span>
    <span style="width:32px;height:32px;border:1px solid #e5e7eb;border-radius:8px;background:#fff;
      display:flex;align-items:center;justify-content:center;">3</span>
    <span style="width:32px;height:32px;border:1px solid #e5e7eb;border-radius:8px;background:#fff;
      display:flex;align-items:center;justify-content:center;color:#9ca3af;">›</span>
  </div>
</div>""")

# ---------------------------------------------------------------- 3 商品详情
detail = page("商品详情", topbar("商品") + """
<div style="padding:24px 28px;display:flex;gap:24px;">
  <div class="card" style="width:520px;padding:16px;">
    <div style="height:340px;background:#dbeafe;border-radius:8px;display:flex;align-items:center;
         justify-content:center;color:#93c5fd;font-size:14px;">主图</div>
    <div style="display:flex;gap:10px;margin-top:12px;">
      <div style="width:74px;height:74px;background:#eff6ff;border:2px solid #2563eb;border-radius:6px;"></div>
      <div style="width:74px;height:74px;background:#eff6ff;border-radius:6px;"></div>
      <div style="width:74px;height:74px;background:#eff6ff;border-radius:6px;"></div>
      <div style="width:74px;height:74px;background:#eff6ff;border-radius:6px;"></div>
    </div>
  </div>
  <div style="flex:1;">
    <div class="card" style="padding:24px;">
      <div style="display:flex;gap:10px;align-items:center;margin-bottom:10px;">
        <span class="badge b-blue">数码外设</span><span class="badge b-green">已发布</span>
      </div>
      <div style="font-size:24px;font-weight:700;line-height:1.4;">罗技 MX Master 3S 无线鼠标（石墨黑）</div>
      <div style="font-size:30px;color:#dc2626;font-weight:700;margin:14px 0 6px;">¥ 399</div>
      <div style="font-size:12px;color:#9ca3af;margin-bottom:18px;">发布于 2026-11-06 13:20 · 浏览量 86</div>
      <div style="font-size:14px;color:#374151;line-height:1.9;border-top:1px solid #f1f3f7;padding-top:16px;">
        九成新，无磕碰划痕，附原装接收器与 Type-C 线。<br>
        图书馆或三号门当面交易，可现场测试手感。
      </div>
      <div style="display:flex;gap:12px;margin-top:24px;">
        <div class="btn" style="flex:1;height:44px;font-size:15px;">立即预约</div>
        <div class="btn ghost" style="height:44px;">收藏</div>
      </div>
      <div style="margin-top:12px;font-size:12px;color:#d97706;background:#fef3e2;border-radius:8px;padding:10px 12px;">
        该商品同一时间仅允许 1 条有效预约；预约后卖家需确认，线下交付后由你确认完成。
      </div>
    </div>
    <div class="card" style="padding:18px 24px;margin-top:16px;display:flex;align-items:center;gap:14px;">
      <div class="avatar" style="width:44px;height:44px;font-size:15px;">李</div>
      <div style="flex:1;">
        <div style="font-size:15px;font-weight:600;">李同学 <span class="badge b-grey" style="margin-left:6px;">卖家</span></div>
        <div style="font-size:12px;color:#9ca3af;margin-top:4px;">已发布 12 件 · 成交 8 件 · 加入 2024 年</div>
      </div>
      <div class="btn ghost sm">联系卖家</div>
    </div>
  </div>
</div>""")

# ---------------------------------------------------------------- 4 发布商品
publish = page("发布商品", topbar("商品", "卖家") + """<div class="shell">""" + sidebar("发布商品") + """
<div class="main">
  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:18px;">
    <div><div class="page" style="font-size:20px;font-weight:700;">发布商品</div>
      <div class="sub" style="margin:4px 0 0;">填写完成后可先保存为草稿，再提交审核</div></div>
    <div style="display:flex;gap:10px;">
      <div class="btn ghost">保存草稿</div><div class="btn">提交审核</div>
    </div>
  </div>
  <div style="display:flex;gap:16px;">
    <div class="card" style="flex:1;padding:22px;">
      <div class="field"><div class="label">商品标题 <span style="color:#dc2626;">*</span></div>
        <div class="input">罗技 MX Master 3S 无线鼠标（石墨黑）</div></div>
      <div class="field"><div class="label">描述 <span style="color:#dc2626;">*</span></div>
        <div class="input" style="height:96px;align-items:flex-start;padding-top:10px;">九成新，无磕碰划痕，附原装接收器与 Type-C 线。</div></div>
      <div style="display:flex;gap:16px;">
        <div class="field" style="flex:1;"><div class="label">价格 <span style="color:#dc2626;">*</span></div>
          <div class="input">399.00</div></div>
        <div class="field" style="flex:1;"><div class="label">分类 <span style="color:#dc2626;">*</span></div>
          <div class="input" style="justify-content:space-between;">数码外设 <span style="color:#9ca3af;">▾</span></div></div>
      </div>
      <div class="field"><div class="label">商品图片 <span style="color:#dc2626;">*</span></div>
        <div style="display:flex;gap:10px;">
          <div style="width:96px;height:96px;border:1px dashed #cbd5e1;border-radius:10px;background:#fafbfd;
               display:flex;flex-direction:column;align-items:center;justify-content:center;color:#9ca3af;font-size:12px;">
            <div style="font-size:22px;">＋</div>上传</div>
          <div style="width:96px;height:96px;background:#dbeafe;border-radius:10px;"></div>
          <div style="width:96px;height:96px;background:#e0f2fe;border-radius:10px;"></div>
        </div>
        <div class="hint">最多 9 张，单张不超过 5MB，仅支持 jpg / png；首张作为封面</div></div>
    </div>
    <div style="width:300px;">
      <div class="card" style="padding:18px;">
        <div style="font-size:14px;font-weight:600;margin-bottom:12px;">发布须知</div>
        <div style="font-size:12.5px;color:#6b7280;line-height:1.9;">
          · 提交审核后不可编辑，审核通过才对外可见<br>
          · 驳回会标注原因，修改后可再次提交<br>
          · 已有预约时不允许改价，需先取消预约<br>
          · 平台不接入支付与物流，请当面交易
        </div>
      </div>
      <div class="card" style="padding:18px;margin-top:14px;">
        <div style="font-size:14px;font-weight:600;margin-bottom:10px;">审核状态</div>
        <div style="display:flex;align-items:center;gap:8px;font-size:13px;color:#6b7280;">
          <span class="badge b-grey">草稿</span>未提交审核
        </div>
      </div>
    </div>
  </div>
</div></div>""")

# ---------------------------------------------------------------- 5 我的商品
rows = [
    ("罗技 MX Master 3S 鼠标", "数码外设", "¥399", "已发布", "b-green", "2 次预约", "2026-11-06 13:20"),
    ("美的 6L 迷你洗衣机", "生活电器", "¥260", "已预约", "b-blue", "1 条有效预约", "2026-11-05 19:02"),
    ("《算法导论》第三版", "教材书籍", "¥45", "待审核", "b-warn", "—", "2026-11-06 14:10"),
    ("宿舍折叠书桌 80cm", "家具", "¥35", "已驳回", "b-red", "原因：图片模糊", "2026-11-04 10:30"),
    ("Nintendo Switch OLED", "数码外设", "¥1580", "已成交", "b-grey", "成交 2026-10-28", "2026-10-20 09:15"),
]
trs = ""
for n, c, p, st, cls, extra, t in rows:
    trs += f"""<tr><td style="font-weight:600;">{n}</td><td>{c}</td>
    <td style="color:#dc2626;font-weight:600;">{p}</td>
    <td><span class="badge {cls}">{st}</span></td><td style="color:#6b7280;">{extra}</td>
    <td style="color:#9ca3af;">{t}</td>
    <td><span style="color:#2563eb;margin-right:12px;">编辑</span>
        <span style="color:#2563eb;margin-right:12px;">下架</span>
        <span style="color:#9ca3af;">查看</span></td></tr>"""

mine = page("我的商品", topbar("商品", "卖家") + """<div class="shell">""" + sidebar("我的商品") + f"""
<div class="main">
  <div class="page">我的商品</div>
  <div class="sub">草稿、待审核、已发布、已预约、已成交、已下架全覆盖</div>
  <div style="display:flex;gap:10px;margin-bottom:16px;font-size:13px;">
    <span style="padding:6px 14px;border-radius:16px;background:#2563eb;color:#fff;">全部 12</span>
    <span style="padding:6px 14px;border-radius:16px;background:#fff;border:1px solid #e5e7eb;color:#374151;">草稿 1</span>
    <span style="padding:6px 14px;border-radius:16px;background:#fff;border:1px solid #e5e7eb;color:#374151;">待审核 1</span>
    <span style="padding:6px 14px;border-radius:16px;background:#fff;border:1px solid #e5e7eb;color:#374151;">已发布 6</span>
    <span style="padding:6px 14px;border-radius:16px;background:#fff;border:1px solid #e5e7eb;color:#374151;">已预约 2</span>
    <span style="padding:6px 14px;border-radius:16px;background:#fff;border:1px solid #e5e7eb;color:#374151;">已成交 2</span>
  </div>
  <div class="card" style="overflow:hidden;">
    <table><thead><tr><th>商品</th><th>分类</th><th>价格</th><th>状态</th><th>预约情况</th>
      <th>更新时间</th><th>操作</th></tr></thead><tbody>{trs}</tbody></table>
  </div>
</div></div>""")

# ---------------------------------------------------------------- 6 预约处理
resv = [
    ("罗技 MX Master 3S 鼠标", "王同学", "138****6621", "图书馆三层", "待确认", "b-warn", "2026-11-06 14:22"),
    ("AirPods Pro 2 充电盒", "陈同学", "189****3345", "三号门", "已确认", "b-blue", "2026-11-06 11:05"),
    ("美的 6L 迷你洗衣机", "赵同学", "150****9912", "宿舍楼下", "已完成", "b-grey", "2026-11-04 16:40"),
]
rtr = ""
for n, b, tel, addr, st, cls, t in resv:
    ops = ('<span style="color:#2563eb;margin-right:12px;">确认</span>'
           '<span style="color:#dc2626;">拒绝</span>') if st == "待确认" else \
          ('<span style="color:#2563eb;margin-right:12px;">请求完成</span>'
           '<span style="color:#dc2626;">取消</span>') if st == "已确认" else \
          '<span style="color:#9ca3af;">查看</span>'
    rtr += f"""<tr><td style="font-weight:600;">{n}</td><td>{b}</td><td>{tel}</td><td>{addr}</td>
    <td><span class="badge {cls}">{st}</span></td><td style="color:#9ca3af;">{t}</td><td>{ops}</td></tr>"""

resv_page = page("预约处理", topbar("我的预约", "卖家") + """<div class="shell">""" + sidebar("预约处理") + f"""
<div class="main">
  <div class="page">预约处理</div>
  <div class="sub">确认后按约定线下交易；拒绝需填写原因，商品将回到已发布</div>
  <div class="row" style="margin-bottom:16px;">
    <div class="card" style="flex:1;padding:16px 18px;">
      <div style="font-size:12px;color:#6b7280;">待处理预约</div>
      <div style="font-size:24px;font-weight:700;margin-top:6px;">2</div></div>
    <div class="card" style="flex:1;padding:16px 18px;">
      <div style="font-size:12px;color:#6b7280;">本周成交</div>
      <div style="font-size:24px;font-weight:700;margin-top:6px;">5</div></div>
    <div class="card" style="flex:1;padding:16px 18px;">
      <div style="font-size:12px;color:#6b7280;">提示</div>
      <div style="font-size:12.5px;color:#6b7280;margin-top:8px;line-height:1.6;">
        另有 1 笔已确认交易将在 <b style="color:#d97706;">46 小时</b> 后自动完成</div></div>
  </div>
  <div class="card" style="overflow:hidden;">
    <table><thead><tr><th>商品</th><th>预约人</th><th>联系方式</th><th>交付方式</th>
      <th>状态</th><th>发起时间</th><th>操作</th></tr></thead><tbody>{rtr}</tbody></table>
  </div>
</div></div>""")

# ---------------------------------------------------------------- 7 审核队列
audits = [
    ("罗技 MX Master 3S 鼠标", "李同学", "数码外设", "¥399", "待审核", "b-warn", "2026-11-06 14:10"),
    ("二手显示器 24 寸", "周同学", "数码外设", "¥480", "待审核", "b-warn", "2026-11-06 13:52"),
    ("自行车 捷安特 ATX", "孙同学", "交通工具", "¥650", "待审核", "b-warn", "2026-11-06 11:30"),
    ("考研英语真题合集", "吴同学", "教材书籍", "¥30", "已驳回", "b-red", "2026-11-05 20:12"),
]
atr = ""
for n, s, c, p, st, cls, t in audits:
    ops = ('<span style="color:#16a34a;margin-right:12px;font-weight:600;">通过</span>'
           '<span style="color:#dc2626;font-weight:600;">驳回</span>') if st == "待审核" else \
          '<span style="color:#9ca3af;">查看原因</span>'
    atr += f"""<tr><td style="font-weight:600;">{n}</td><td>{s}</td><td>{c}</td>
    <td style="color:#dc2626;font-weight:600;">{p}</td>
    <td><span class="badge {cls}">{st}</span></td><td style="color:#9ca3af;">{t}</td><td>{ops}</td></tr>"""

audit_page = page("审核队列", topbar("首页", "管理员") + """<div class="shell">""" + sidebar("审核队列", "admin") + f"""
<div class="main">
  <div class="page">商品审核队列</div>
  <div class="sub">驳回必须填写原因，审核记录永久保留可追溯</div>
  <div style="display:flex;gap:10px;margin-bottom:16px;">
    <div class="input" style="width:320px;color:#9ca3af;">🔍 按商品标题或卖家搜索</div>
    <div class="input" style="width:140px;color:#374151;">待审核 ▾</div>
    <div class="btn ghost" style="margin-left:auto;">批量通过</div>
  </div>
  <div class="card" style="overflow:hidden;">
    <table><thead><tr><th>商品</th><th>卖家</th><th>分类</th><th>价格</th>
      <th>状态</th><th>提交时间</th><th>操作</th></tr></thead><tbody>{atr}</tbody></table>
  </div>
  <div class="card" style="margin-top:16px;padding:16px 18px;display:flex;gap:12px;align-items:flex-start;">
    <div style="width:26px;height:26px;border-radius:8px;background:#fef3e2;color:#d97706;
         display:flex;align-items:center;justify-content:center;font-size:14px;">!</div>
    <div style="font-size:12.5px;color:#6b7280;line-height:1.8;">
      当前有 <b style="color:#111827;">3</b> 件待审核，最早提交于 13:52。审核通过后商品立即进入搜索；
      驳回需填写具体原因，卖家可在「我的商品」中看到并修改后重新提交。
    </div>
  </div>
</div></div>""")

# ---------------------------------------------------------------- 8 统计看板
bars = [("周一", 42), ("周二", 58), ("周三", 51), ("周四", 76), ("周五", 88), ("周六", 64), ("周日", 47)]
bar_html = ""
for d, v in bars:
    bar_html += f"""<div style="flex:1;display:flex;flex-direction:column;align-items:center;gap:8px;">
      <div style="font-size:11px;color:#9ca3af;">{v}</div>
      <div style="width:34px;height:{v*1.9}px;background:linear-gradient(180deg,#60a5fa,#2563eb);
           border-radius:6px 6px 0 0;"></div>
      <div style="font-size:12px;color:#6b7280;">{d}</div></div>"""

stat_page = page("统计看板", topbar("首页", "管理员") + """<div class="shell">""" + sidebar("统计看板", "admin") + f"""
<div class="main">
  <div class="page">统计看板</div>
  <div class="sub">按自然日 / 自然周汇总，数值与明细一致</div>
  <div class="row" style="margin-bottom:16px;">
    <div class="card" style="flex:1;padding:18px;">
      <div style="font-size:12px;color:#6b7280;">在售商品</div>
      <div style="font-size:28px;font-weight:700;margin-top:6px;">1,024</div>
      <div style="font-size:12px;color:#16a34a;margin-top:4px;">↑ 3.2% 较上周</div></div>
    <div class="card" style="flex:1;padding:18px;">
      <div style="font-size:12px;color:#6b7280;">待审核</div>
      <div style="font-size:28px;font-weight:700;margin-top:6px;">3</div>
      <div style="font-size:12px;color:#9ca3af;margin-top:4px;">最早等待 1.5 小时</div></div>
    <div class="card" style="flex:1;padding:18px;">
      <div style="font-size:12px;color:#6b7280;">本周预约成功率</div>
      <div style="font-size:28px;font-weight:700;margin-top:6px;">96.3%</div>
      <div style="font-size:12px;color:#9ca3af;margin-top:4px;">成交 78 / 有效预约 81</div></div>
    <div class="card" style="flex:1;padding:18px;">
      <div style="font-size:12px;color:#6b7280;">违规处理</div>
      <div style="font-size:28px;font-weight:700;margin-top:6px;">2</div>
      <div style="font-size:12px;color:#9ca3af;margin-top:4px;">本周新增</div></div>
  </div>
  <div style="display:flex;gap:16px;">
    <div class="card" style="flex:1.4;padding:20px;">
      <div style="font-size:14px;font-weight:600;margin-bottom:18px;">近 7 天商品发布量</div>
      <div style="display:flex;align-items:flex-end;gap:10px;height:210px;">{bar_html}</div>
    </div>
    <div class="card" style="flex:1;padding:20px;">
      <div style="font-size:14px;font-weight:600;margin-bottom:16px;">商品状态分布</div>
      <div style="display:flex;justify-content:center;margin:10px 0 16px;">
        <div style="width:150px;height:150px;border-radius:50%;
             background:conic-gradient(#2563eb 0 46%,#16a34a 46% 68%,#d97706 68% 82%,#9ca3af 82% 100%);
             display:flex;align-items:center;justify-content:center;">
          <div style="width:96px;height:96px;background:#fff;border-radius:50%;display:flex;
               flex-direction:column;align-items:center;justify-content:center;">
            <div style="font-size:20px;font-weight:700;">1,024</div>
            <div style="font-size:11px;color:#9ca3af;">总数</div>
          </div></div>
      </div>
      <div style="font-size:12.5px;color:#6b7280;line-height:2;">
        <div><span style="display:inline-block;width:9px;height:9px;border-radius:3px;background:#2563eb;margin-right:8px;"></span>已发布 471</div>
        <div><span style="display:inline-block;width:9px;height:9px;border-radius:3px;background:#16a34a;margin-right:8px;"></span>已预约 225</div>
        <div><span style="display:inline-block;width:9px;height:9px;border-radius:3px;background:#d97706;margin-right:8px;"></span>待审核 143</div>
        <div><span style="display:inline-block;width:9px;height:9px;border-radius:3px;background:#9ca3af;margin-right:8px;"></span>其他 185</div>
      </div>
    </div>
  </div>
</div></div>""")

SCREENS = {
    "01-登录注册": login,
    "02-商品列表": list_page,
    "03-商品详情": detail,
    "04-发布商品": publish,
    "05-我的商品": mine,
    "06-预约处理": resv_page,
    "07-审核队列": audit_page,
    "08-统计看板": stat_page,
}

if __name__ == "__main__":
    for name, html in SCREENS.items():
        p = os.path.join(SRC, name + ".html")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        print("wrote", p)
