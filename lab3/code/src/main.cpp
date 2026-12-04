// Copyright 2026 王龙翔. All rights reserved.
// 命令行入口：支持交互菜单与 --demo 演示脚本。
// 图形界面不作强制要求，本实现选择 CLI，便于后续实验做自动化测试。

#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>

#include "trade/services.hpp"
#include "trade/state_machine.hpp"

namespace {

using trade::AppContext;
using trade::Clock;
using trade::ErrorCode;
using trade::FakeClock;
using trade::Id;
using trade::Product;
using trade::ProductStatus;
using trade::QueryService;
using trade::Reservation;
using trade::ReservationService;
using trade::Result;
using trade::Role;
using trade::UserService;

// 依赖装配。成员顺序即初始化顺序：ctx → log → users → products → reservations。
struct App {
  AppContext ctx;
  trade::LogService log;
  UserService users;
  trade::ProductService products;
  ReservationService reservations;
  QueryService query;
  Id seed_seller_id{0};  // 内置演示商品的卖家，统计时使用

  explicit App(const Clock* custom_clock = nullptr)
      : ctx(custom_clock),
        log(&ctx.db, ctx.clock),
        users(&ctx.db, ctx.clock, &log),
        products(&ctx.db, ctx.clock, &log),
        reservations(&ctx.db, ctx.clock, &log, &products),
        query(&ctx.db) {}
};

std::string Money(std::int64_t cents) {
  std::ostringstream os;
  os << std::fixed << std::setprecision(2) << static_cast<double>(cents) / 100.0;
  return "¥" + os.str();
}

void PrintResult(const std::string& label, bool ok, ErrorCode code,
                 const std::string& message) {
  std::cout << (ok ? "  [OK]   " : "  [失败] ") << label;
  if (!ok) {
    std::cout << "  (" << trade::ToString(code) << ") " << message;
  }
  std::cout << "\n";
}

// 成功率：分母为 0 时返回 -1，展示为“—”，避免出现 -1% 这种误导性数值。
std::string RateText(double value) {
  if (value < 0) {
    return "—（暂无预约）";
  }
  std::ostringstream os;
  os << std::fixed << std::setprecision(1) << value << "%";
  return os.str();
}

void PrintProduct(const Product& p) {
  std::cout << "    #" << p.id << " " << p.title << "  " << Money(p.price_cents)
            << "  [" << trade::ToString(p.status) << "]  版本 v" << p.version
            << "\n";
}

int RunDemo() {
  std::cout << "=== 校园二手交易系统 · 演示脚本 ===\n\n";
  FakeClock clock;
  App app(&clock);

  std::cout << "1) 注册与权限\n";
  auto seller = app.users.Register("13800000001", "pass1234", "李同学", Role::kSeller);
  auto buyer = app.users.Register("buyer@nju.edu.cn", "pass1234", "王同学", Role::kBuyer);
  PrintResult("卖家注册", seller.ok, seller.code, seller.message);
  PrintResult("买家注册", buyer.ok, buyer.code, buyer.message);

  auto self_admin = app.users.Register("bad@nju.edu.cn", "pass1234", "自称管理员", Role::kAdmin);
  PrintResult("自助注册管理员（应拒绝）", self_admin.ok, self_admin.code,
              self_admin.message);

  auto admin = app.users.CreateAdmin(seller.value.id, "ops@nju.edu.cn", "admin123", "审核员");
  PrintResult("卖家创建管理员（应拒绝）", admin.ok, admin.code, admin.message);

  auto boot = app.users.BootstrapAdmin("admin@nju.edu.cn", "admin123", "超级管理员");
  PrintResult("首次部署创建超管", boot.ok, boot.code, boot.message);
  const Id admin_id = boot.value.id;

  auto admin2 = app.users.CreateAdmin(admin_id, "ops@nju.edu.cn", "admin123", "审核员");
  PrintResult("超管新增审核员", admin2.ok, admin2.code, admin2.message);
  const Id auditor_id = admin2.value.id;

  const Id seller_id = seller.value.id;
  const Id buyer_id = buyer.value.id;

  std::cout << "\n2) 发布商品并走审核流程\n";
  auto product = app.products.CreateDraft(seller_id, "罗技 MX Master 3S 鼠标",
                                          "九成新，附原装接收器", 39900, "数码外设");
  PrintResult("创建草稿", product.ok, product.code, product.message);
  const Id product_id = product.value.id;

  auto early = app.products.SubmitForReview(seller_id, product_id);
  PrintResult("无图片直接提交（应提示缺字段）", early.ok, early.code, early.message);

  app.products.AddImage(seller_id, product_id, "img/cover.jpg", 820000, "jpg");
  app.products.AddImage(seller_id, product_id, "img/back.png", 640000, "png");
  auto bad_img = app.products.AddImage(seller_id, product_id, "img/a.gif", 1000, "gif");
  PrintResult("上传 gif（应拒绝）", bad_img.ok, bad_img.code, bad_img.message);

  auto submitted = app.products.SubmitForReview(seller_id, product_id);
  PrintResult("提交审核", submitted.ok, submitted.code, submitted.message);

  auto not_admin = app.products.Approve(buyer_id, product_id);
  PrintResult("买家尝试审核（应拒绝）", not_admin.ok, not_admin.code, not_admin.message);

  auto approved = app.products.Approve(auditor_id, product_id);
  PrintResult("管理员审核通过", approved.ok, approved.code, approved.message);
  PrintProduct(approved.value);

  std::cout << "\n3) 并发预约：唯一有效预约 + 幂等 + 旧版本\n";
  const int version = approved.value.version;
  auto r1 = app.reservations.Create(buyer_id, product_id, "138****6621", "图书馆三层",
                                    version, "req-A");
  PrintResult("买家 A 发起预约", r1.ok, r1.code, r1.message);

  auto r1_again = app.reservations.Create(buyer_id, product_id, "138****6621",
                                          "图书馆三层", version, "req-A");
  PrintResult("买家 A 重复提交（同一幂等键）", r1_again.ok, r1_again.code,
              r1_again.message);
  std::cout << "    两次返回的预约 id：" << r1.value.id << " / " << r1_again.value.id
            << "（应相同）\n";

  auto other = app.users.Register("buyer2@nju.edu.cn", "pass1234", "陈同学", Role::kBuyer);
  auto r2 = app.reservations.Create(other.value.id, product_id, "139****1234", "三号门",
                                    version, "req-B");
  PrintResult("买家 B 抢同一商品（应失败）", r2.ok, r2.code, r2.message);

  std::cout << "\n4) 确认与成交\n";
  auto confirmed = app.reservations.Confirm(seller_id, r1.value.id);
  PrintResult("卖家确认", confirmed.ok, confirmed.code, confirmed.message);
  auto done = app.reservations.Complete(buyer_id, r1.value.id);
  PrintResult("买家确认完成", done.ok, done.code, done.message);
  std::cout << "    商品最终状态：" << trade::ToString(app.products.Get(product_id)->status)
            << "\n";

  std::cout << "\n5) 48 小时自动完成（用可推进的时钟验证）\n";
  auto p2 = app.products.CreateDraft(seller_id, "《算法导论》第三版", "仅翻过前两章",
                                     4500, "教材书籍");
  app.products.AddImage(seller_id, p2.value.id, "img/book.jpg", 300000, "jpg");
  app.products.SubmitForReview(seller_id, p2.value.id);
  app.products.Approve(auditor_id, p2.value.id);
  const int v2 = app.products.Get(p2.value.id)->version;
  auto r3 = app.reservations.Create(buyer_id, p2.value.id, "138****6621", "自提", v2,
                                    "req-D");
  app.reservations.Confirm(seller_id, r3.value.id);
  auto requested = app.reservations.RequestComplete(seller_id, r3.value.id);
  PrintResult("卖家请求完成", requested.ok, requested.code, requested.message);

  clock.Advance(47 * 3600);
  std::cout << "    推进 47 小时，自动完成数量：" << app.reservations.AutoCompleteTick()
            << "（应为 0）\n";
  clock.Advance(2 * 3600);
  std::cout << "    再推进 2 小时，自动完成数量：" << app.reservations.AutoCompleteTick()
            << "（应为 1）\n";
  std::cout << "    商品状态：" << trade::ToString(app.products.Get(p2.value.id)->status)
            << "\n";

  std::cout << "\n6) 状态机与统计\n";
  std::cout << trade::ProductStateMachine::DescribeTable();
  for (const auto& entry : app.query.CountByStatus()) {
    std::cout << "    " << trade::ToString(entry.first) << " : " << entry.second
              << "\n";
  }
  std::cout << "    预约成功率：" << RateText(app.query.ReservationSuccessRate())
            << "\n";
  std::cout << "    操作日志条数：" << app.log.Count() << "\n";
  return 0;
}

void PrintMenu() {
  std::cout << "\n可用命令：\n"
            << "  list              浏览已发布商品\n"
            << "  search <关键词>   按关键词搜索\n"
            << "  detail <id>       查看商品详情\n"
            << "  state             打印状态机转换表\n"
            << "  stats             查看统计\n"
            << "  log               查看操作日志\n"
            << "  quit              退出\n";
}


// 交互命令分发：交互模式与脚本模式共用，避免两套实现走偏。
bool RunCommand(App* app, const std::string& line) {
  std::istringstream is(line);
  std::string cmd;
  is >> cmd;
  if (cmd.empty()) {
    return true;
  }
  if (cmd == "quit") {
    return false;
  } else if (cmd == "list") {
    QueryService::Filter filter;
    for (const auto& p : app->query.Search(filter)) {
      PrintProduct(p);
    }
  } else if (cmd == "search") {
    std::string keyword;
    is >> keyword;
    QueryService::Filter filter;
    filter.keyword = keyword;
    const auto hits = app->query.Search(filter);
    std::cout << "  命中 " << hits.size() << " 条\n";
    for (const auto& p : hits) {
      PrintProduct(p);
    }
  } else if (cmd == "detail") {
    Id id = 0;
    is >> id;
    const Product* p = app->products.Get(id);
    if (p == nullptr) {
      std::cout << "  商品不存在\n";
    } else {
      PrintProduct(*p);
      std::cout << "    " << p->description << "\n";
      const Reservation* r = app->ctx.db.ActiveReservationOf(id);
      std::cout << "    当前有效预约：" << (r == nullptr ? "无" : "有") << "\n";
    }
  } else if (cmd == "state") {
    std::cout << trade::ProductStateMachine::DescribeTable();
  } else if (cmd == "stats") {
    std::cout << "  商品总数：" << app->ctx.db.AllProducts().size() << "\n";
    for (const auto& entry : app->query.CountByCategory()) {
      std::cout << "    分类 " << entry.first << "：" << entry.second << " 件\n";
    }
    for (const auto& entry : app->query.CountByStatus()) {
      std::cout << "    状态 " << trade::ToString(entry.first) << "：" << entry.second
                << " 件\n";
    }
    std::cout << "  预约成功率：" << RateText(app->query.ReservationSuccessRate())
              << "\n";
    std::cout << "  卖家预约次数："
              << app->query.ReservationCountOf(app->seed_seller_id) << "\n";
    std::cout << "  日志条数：" << app->log.Count() << "（写入失败 "
              << app->log.failure_count() << "）\n";
  } else if (cmd == "log") {
    for (const auto& entry : app->log.Query(0)) {
      std::cout << "  #" << entry.id << " " << entry.action << "  "
                << entry.from_status << " -> " << entry.to_status << "\n";
    }
  } else {
    PrintMenu();
  }
  return true;
}

// 造一个可直接演示的初始状态。原地填充而非按值返回：
// App 内含服务对象，服务持有指向 App 成员的指针，按值返回会让这些指针悬空。
void SeedApp(App* app) {
  auto seller = app->users.Register("13800000001", "pass1234", "李同学", Role::kSeller);
  auto seed = app->products.CreateDraft(seller.value.id, "罗技 MX Master 3S 鼠标",
                                       "九成新，附原装接收器", 39900, "数码外设");
  app->products.AddImage(seller.value.id, seed.value.id, "img/cover.jpg", 820000, "jpg");
  app->products.SubmitForReview(seller.value.id, seed.value.id);
  app->seed_seller_id = seller.value.id;
  app->seed_seller_id = seller.value.id;
  auto boot = app->users.BootstrapAdmin("admin@nju.edu.cn", "admin123", "超级管理员");
  app->products.Approve(boot.value.id, seed.value.id);
}

int RunInteractive() {
  App app;
  SeedApp(&app);
  std::cout << "校园二手交易系统（CLI）已就绪，内置 1 个演示商品。\n";
  PrintMenu();

  std::string line;
  while (std::getline(std::cin, line)) {
    if (!line.empty() && line.back() == '\r') {
      line.pop_back();
    }
    if (!RunCommand(&app, line)) {
      break;
    }
  }
  return 0;
}

// 脚本模式：逐行回显命令再执行，适合在窗口里完整演示一次会话。
int RunScript(const std::string& path) {
  std::ifstream input(path);
  if (!input) {
    std::cout << "无法打开脚本文件：" << path << "\n";
    return 1;
  }
  App app;
  SeedApp(&app);
  std::cout << "校园二手交易系统（CLI）· 脚本模式：" << path << "\n";
  std::string line;
  while (std::getline(input, line)) {
    if (!line.empty() && line.back() == '\r') {
      line.pop_back();
    }
    if (line.empty()) {
      continue;
    }
    std::cout << "\n> " << line << "\n";
    if (!RunCommand(&app, line)) {
      break;
    }
    std::cout.flush();
  }
  return 0;
}

}  // namespace

int main(int argc, char** argv) {
  std::string mode = argc > 1 ? argv[1] : "";
  if (mode == "--demo") {
    return RunDemo();
  }
  if (mode == "--script" && argc > 2) {
    return RunScript(argv[2]);
  }
  return RunInteractive();
}
