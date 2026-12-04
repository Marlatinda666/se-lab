// Copyright 2026 王龙翔. All rights reserved.
// 测试夹具：一次性装配数据库、时钟与各服务，并预置卖家/买家/管理员。

#ifndef LAB3_CODE_TESTS_FIXTURE_HPP_
#define LAB3_CODE_TESTS_FIXTURE_HPP_

#include <string>
#include "tests/harness.hpp"
#include "trade/services.hpp"

struct Fixture {
  trade::FakeClock clock;
  trade::AppContext ctx;
  trade::LogService log;
  trade::UserService users;
  trade::ProductService products;
  trade::ReservationService reservations;
  trade::QueryService query;

  trade::Id seller_id{0};
  trade::Id buyer_id{0};
  trade::Id admin_id{0};

  Fixture() : ctx(&clock), log(&ctx.db, &clock), users(&ctx.db, &clock, &log),
              products(&ctx.db, &clock, &log),
              reservations(&ctx.db, &clock, &log, &products), query(&ctx.db) {
    auto seller = users.Register("13800000001", "pass1234", "卖家",
                                 trade::Role::kSeller);
    auto buyer = users.Register("buyer@nju.edu.cn", "pass1234", "买家",
                                trade::Role::kBuyer);
    auto admin = users.BootstrapAdmin("admin@nju.edu.cn", "admin123", "管理员");
    seller_id = seller.value.id;
    buyer_id = buyer.value.id;
    admin_id = admin.value.id;
  }

  // 造一个已发布的商品，返回商品 id。
  trade::Id MakePublishedProduct(const std::string& title = "测试商品",
                                 std::int64_t price_cents = 10000,
                                 const std::string& category = "数码外设") {
    auto draft = products.CreateDraft(seller_id, title, "描述文本", price_cents,
                                      category);
    products.AddImage(seller_id, draft.value.id, "img/a.jpg", 100000, "jpg");
    products.SubmitForReview(seller_id, draft.value.id);
    auto approved = products.Approve(admin_id, draft.value.id);
    return approved.value.id;
  }
};

#endif  // LAB3_CODE_TESTS_FIXTURE_HPP_
