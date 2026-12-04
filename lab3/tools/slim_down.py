# -*- coding: utf-8 -*-
"""精简 lab3 代码：删除死字段/死函数、合并重复逻辑、把未被调用的统计接口接到 CLI。"""
import io
import sys

BASE = r"D:\软件工程\lab1\lab3\code"


def patch(path, pairs, label):
    full = BASE + "\\" + path.replace("/", "\\")
    src = io.open(full, encoding="utf-8").read()
    for old, new in pairs:
        if old not in src:
            print(f"[跳过] {label}: 未找到片段 -> {old.splitlines()[0][:60]}")
            continue
        src = src.replace(old, new, 1)
    io.open(full, "w", encoding="utf-8", newline="\n").write(src)
    print(f"[完成] {label}")


# ---------- 1. 删除死字段 ----------
patch("include/trade/model.hpp", [
    ("  int sequence{0};\n", ""),
    ("  std::int64_t created_at{0};\n  std::int64_t confirmed_at{0};\n",
     "  std::int64_t created_at{0};\n"),
], "model.hpp 删除 ProductImage.sequence 与 Reservation.confirmed_at")

# ---------- 2. 删除 AppContext 中从未使用的 log 指针 ----------
patch("include/trade/services.hpp", [
    ("  LogService* log{nullptr};\n", ""),
], "services.hpp 删除 AppContext::log")

# ---------- 3. product_service：删除死函数 + 用 HasRole 统一权限判断 ----------
patch("src/product_service.cpp", [
    ("""bool IsOwner(const Database& db, Id product_id, Id user_id) {
  const Product* product = db.FindProduct(product_id);
  return product != nullptr && product->seller_id == user_id;
}

bool IsAdmin(const Database& db, Id user_id) {
  const User* user = db.FindUser(user_id);
  return user != nullptr && user->role == Role::kAdmin;
}""",
     """bool IsAdmin(const Database& db, Id user_id) {
  const User* user = db.FindUser(user_id);
  return user != nullptr && UserService::HasRole(*user, Role::kAdmin);
}"""),
    ("  image.sequence = static_cast<int>(product->images.size());\n", ""),
], "product_service.cpp 删除 IsOwner、改 IsAdmin 用 HasRole")

# ---------- 4. reservation_service：合并三处重复的“联动商品状态”收尾 ----------
patch("src/reservation_service.cpp", [
    ("  reservation->status = ReservationStatus::kConfirmed;\n  reservation->confirmed_at = clock_->NowSeconds();\n",
     "  reservation->status = ReservationStatus::kConfirmed;\n"),
    ("""  Status linked = products_->ApplyReservationStatus(
      reservation->product_id, ProductStatus::kPublished, "释放商品", operator_id);
  if (!linked.ok) {
    return Result<Reservation>::Failure(linked.code, linked.message);
  }
  return Result<Reservation>::Success(*reservation);
}

Result<Reservation> ReservationService::Confirm(Id operator_id,""",
     """  return ApplyProductStatus(reservation, ProductStatus::kPublished, "释放商品",
                            operator_id);
}

Result<Reservation> ReservationService::Confirm(Id operator_id,"""),
    ("""  Status linked = products_->ApplyReservationStatus(
      reservation->product_id, ProductStatus::kPublished, "释放商品", operator_id);
  if (!linked.ok) {
    return Result<Reservation>::Failure(linked.code, linked.message);
  }
  return Result<Reservation>::Success(*reservation);
}

Result<Reservation> ReservationService::Complete(Id operator_id,""",
     """  return ApplyProductStatus(reservation, ProductStatus::kPublished, "释放商品",
                            operator_id);
}

Result<Reservation> ReservationService::Complete(Id operator_id,"""),
    ("""  Status linked = products_->ApplyReservationStatus(
      reservation->product_id, ProductStatus::kSold, "成交", operator_id);
  if (!linked.ok) {
    return Result<Reservation>::Failure(linked.code, linked.message);
  }
  return Result<Reservation>::Success(*reservation);
}""",
     """  return ApplyProductStatus(reservation, ProductStatus::kSold, "成交",
                            operator_id);
}"""),
    ("""const Reservation* ReservationService::Get(Id reservation_id) const {""",
     """// 预约状态变更后联动商品状态，三处收尾逻辑共用，避免三份重复代码。
Result<Reservation> ReservationService::ApplyProductStatus(
    Reservation* reservation, ProductStatus target, const std::string& action,
    Id operator_id) {
  Status linked =
      products_->ApplyReservationStatus(reservation->product_id, target, action,
                                        operator_id);
  if (!linked.ok) {
    return Result<Reservation>::Failure(linked.code, linked.message);
  }
  return Result<Reservation>::Success(*reservation);
}

const Reservation* ReservationService::Get(Id reservation_id) const {"""),
], "reservation_service.cpp 合并三处重复收尾")

# ---------- 5. 声明新私有方法 ----------
patch("include/trade/services.hpp", [
    (""" private:
  Database* db_;
  const Clock* clock_;
  LogService* log_;
  ProductService* products_;
};""",
     """ private:
  Result<Reservation> ApplyProductStatus(Reservation* reservation,
                                         ProductStatus target,
                                         const std::string& action,
                                         Id operator_id);

  Database* db_;
  const Clock* clock_;
  LogService* log_;
  ProductService* products_;
};"""),
], "services.hpp 声明 ApplyProductStatus")

print("补丁执行完毕")
