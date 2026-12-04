# -*- coding: utf-8 -*-
"""把统计接口接到 CLI 的 stats 命令，并记录内置卖家 id。"""
import io

P = r"D:\软件工程\lab1\lab3\code\src\main.cpp"
src = io.open(P, encoding="utf-8").read()

pairs = [
    ("""  ReservationService reservations;
  QueryService query;
""",
     """  ReservationService reservations;
  QueryService query;
  Id seed_seller_id{0};  // 内置演示商品的卖家，统计时使用
"""),
    ("""  auto boot = app->users.BootstrapAdmin("admin@nju.edu.cn", "admin123", "超级管理员");""",
     """  app->seed_seller_id = seller.value.id;
  auto boot = app->users.BootstrapAdmin("admin@nju.edu.cn", "admin123", "超级管理员");"""),
    ("""  } else if (cmd == "stats") {
    std::cout << "  商品总数：" << app->ctx.db.AllProducts().size() << "\\n";
    std::cout << "  预约成功率：" << RateText(app->query.ReservationSuccessRate())
              << "\\n";
    std::cout << "  日志条数：" << app->log.Count() << "\\n";
""",
     """  } else if (cmd == "stats") {
    std::cout << "  商品总数：" << app->ctx.db.AllProducts().size() << "\\n";
    for (const auto& entry : app->query.CountByCategory()) {
      std::cout << "    分类 " << entry.first << "：" << entry.second << " 件\\n";
    }
    for (const auto& entry : app->query.CountByStatus()) {
      std::cout << "    状态 " << trade::ToString(entry.first) << "：" << entry.second
                << " 件\\n";
    }
    std::cout << "  预约成功率：" << RateText(app->query.ReservationSuccessRate())
              << "\\n";
    std::cout << "  卖家预约次数："
              << app->query.ReservationCountOf(app->seed_seller_id) << "\\n";
    std::cout << "  日志条数：" << app->log.Count() << "（写入失败 "
              << app->log.failure_count() << "）\\n";
"""),
]

for old, new in pairs:
    if old not in src:
        print("未命中:", old.splitlines()[0][:60])
    src = src.replace(old, new, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("main.cpp 已更新")
