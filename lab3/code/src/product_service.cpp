// Copyright 2026 王龙翔. All rights reserved.
// 商品管理服务：草稿、提交审核、审核、修改、下架、违规处理（REQ-003 ~ REQ-008、REQ-024）。

#include <sstream>
#include <string>
#include "trade/services.hpp"
#include "trade/state_machine.hpp"


namespace trade {

namespace {

bool IsOwner(const Database& db, Id product_id, Id user_id) {
  const Product* product = db.FindProduct(product_id);
  return product != nullptr && product->seller_id == user_id;
}

bool IsAdmin(const Database& db, Id user_id) {
  const User* user = db.FindUser(user_id);
  return user != nullptr && user->role == Role::kAdmin;
}

// 必填字段检查，返回缺失字段名；为空表示通过。
std::string MissingFields(const Product& product) {
  std::string missing;
  auto add = [&missing](const char* name) {
    if (!missing.empty()) {
      missing += "、";
    }
    missing += name;
  };
  if (product.title.empty()) add("标题");
  if (product.description.empty()) add("描述");
  if (product.price_cents <= 0) add("价格");
  if (product.category.empty()) add("分类");
  if (product.images.empty()) add("图片");
  return missing;
}

}  // namespace

Status ProductService::Transit(Product* product, ProductStatus target,
                               const std::string& action, Id operator_id) {
  if (product == nullptr) {
    return Fail(ErrorCode::kNotFound, "商品不存在");
  }
  if (!ProductStateMachine::CanTransit(product->status, target)) {
    std::ostringstream os;
    os << "不允许的状态转换：" << ToString(product->status) << " -> "
       << ToString(target);
    return Fail(ErrorCode::kStateViolation, os.str());
  }
  const std::string from = ToString(product->status);
  product->status = target;
  ++product->version;
  product->updated_at = clock_->NowSeconds();
  log_->Append(operator_id, "product", product->id, action, from,
               ToString(target));
  return Ok();
}

Result<Product> ProductService::CreateDraft(Id seller_id,
                                            const std::string& title,
                                            const std::string& description,
                                            std::int64_t price_cents,
                                            const std::string& category) {
  const User* seller = db_->FindUser(seller_id);
  if (seller == nullptr) {
    return Result<Product>::Failure(ErrorCode::kNotFound, "用户不存在");
  }
  if (seller->role == Role::kAdmin) {
    return Result<Product>::Failure(ErrorCode::kForbidden, "管理员不能发布商品");
  }
  if (price_cents < 0) {
    return Result<Product>::Failure(ErrorCode::kInvalidArgument,
                                    "价格不能为负");
  }

  Product product;
  product.id = db_->NextId();
  product.seller_id = seller_id;
  product.title = title;
  product.description = description;
  product.price_cents = price_cents;
  product.category = category;
  product.status = ProductStatus::kDraft;
  product.created_at = clock_->NowSeconds();
  product.updated_at = product.created_at;
  db_->AddProduct(product);
  log_->Append(seller_id, "product", product.id, "创建草稿", "无", "草稿");
  return Result<Product>::Success(product);
}

Status ProductService::AddImage(Id operator_id, Id product_id,
                                const std::string& url, std::int64_t size_bytes,
                                const std::string& format) {
  Product* product = db_->FindProduct(product_id);
  if (product == nullptr) {
    return Fail(ErrorCode::kNotFound, "商品不存在");
  }
  if (product->seller_id != operator_id) {
    return Fail(ErrorCode::kForbidden, "只能为自己的商品上传图片");
  }
  if (static_cast<int>(product->images.size()) >= kMaxImagesPerProduct) {
    return Fail(ErrorCode::kConflict, "最多 9 张图片");
  }
  if (size_bytes <= 0 || size_bytes > kMaxImageBytes) {
    return Fail(ErrorCode::kInvalidArgument, "单张图片不能超过 5MB");
  }
  if (format != "jpg" && format != "png") {
    return Fail(ErrorCode::kInvalidArgument, "仅支持 jpg / png");
  }

  ProductImage image;
  image.id = db_->NextId();
  image.product_id = product_id;
  image.sequence = static_cast<int>(product->images.size());
  image.url = url;
  image.size_bytes = size_bytes;
  image.format = format;
  product->images.push_back(image);
  return Ok();
}

Status ProductService::SubmitForReview(Id operator_id, Id product_id) {
  Product* product = db_->FindProduct(product_id);
  if (product == nullptr) {
    return Fail(ErrorCode::kNotFound, "商品不存在");
  }
  if (product->seller_id != operator_id) {
    return Fail(ErrorCode::kForbidden, "只能提交自己的商品");
  }
  if (product->status == ProductStatus::kPendingReview) {
    return Fail(ErrorCode::kConflict, "已处于待审核，请勿重复提交");
  }
  const std::string missing = MissingFields(*product);
  if (!missing.empty()) {
    return Fail(ErrorCode::kInvalidArgument, "必填项缺失：" + missing);
  }
  return Transit(product, ProductStatus::kPendingReview, "提交审核", operator_id);
}

Result<Product> ProductService::Approve(Id admin_id, Id product_id) {
  if (!IsAdmin(*db_, admin_id)) {
    return Result<Product>::Failure(ErrorCode::kForbidden, "仅管理员可审核");
  }
  Product* product = db_->FindProduct(product_id);
  if (product == nullptr) {
    return Result<Product>::Failure(ErrorCode::kNotFound, "商品不存在");
  }
  if (product->status != ProductStatus::kPendingReview) {
    return Result<Product>::Failure(ErrorCode::kConflict, "该商品已被处理");
  }

  AuditRecord record;
  record.id = db_->NextId();
  record.product_id = product_id;
  record.admin_id = admin_id;
  record.result = AuditResult::kApproved;
  record.created_at = clock_->NowSeconds();
  db_->AddAuditRecord(record);

  Status status = Transit(product, ProductStatus::kPublished, "审核通过", admin_id);
  if (!status.ok) {
    return Result<Product>::Failure(status.code, status.message);
  }
  return Result<Product>::Success(*product);
}

Result<Product> ProductService::Reject(Id admin_id, Id product_id,
                                       const std::string& reason) {
  if (!IsAdmin(*db_, admin_id)) {
    return Result<Product>::Failure(ErrorCode::kForbidden, "仅管理员可审核");
  }
  if (reason.empty()) {
    return Result<Product>::Failure(ErrorCode::kInvalidArgument,
                                    "驳回必须填写原因");
  }
  Product* product = db_->FindProduct(product_id);
  if (product == nullptr) {
    return Result<Product>::Failure(ErrorCode::kNotFound, "商品不存在");
  }
  if (product->status != ProductStatus::kPendingReview) {
    return Result<Product>::Failure(ErrorCode::kConflict, "该商品已被处理");
  }

  AuditRecord record;
  record.id = db_->NextId();
  record.product_id = product_id;
  record.admin_id = admin_id;
  record.result = AuditResult::kRejected;
  record.reason = reason;
  record.created_at = clock_->NowSeconds();
  db_->AddAuditRecord(record);

  product->reject_reason = reason;
  Status status = Transit(product, ProductStatus::kRejected, "审核驳回", admin_id);
  if (!status.ok) {
    return Result<Product>::Failure(status.code, status.message);
  }
  return Result<Product>::Success(*product);
}

Result<Product> ProductService::Modify(Id operator_id, Id product_id,
                                       const std::string& title,
                                       const std::string& description,
                                       std::int64_t price_cents,
                                       int expected_version) {
  Product* product = db_->FindProduct(product_id);
  if (product == nullptr) {
    return Result<Product>::Failure(ErrorCode::kNotFound, "商品不存在");
  }
  if (product->seller_id != operator_id) {
    return Result<Product>::Failure(ErrorCode::kForbidden, "只能修改自己的商品");
  }
  if (product->status != ProductStatus::kPublished &&
      product->status != ProductStatus::kReserved) {
    return Result<Product>::Failure(ErrorCode::kStateViolation,
                                    "当前状态不允许修改，请确认商品已发布");
  }
  // 旧页面提交：版本号不一致直接拒绝（REQ-020）。
  if (expected_version != product->version) {
    return Result<Product>::Failure(
        ErrorCode::kStaleVersion, "商品状态已变化，请刷新后重试");
  }
  // 预约中禁止改价（REQ-006）。
  if (product->status == ProductStatus::kReserved &&
      price_cents != product->price_cents) {
    return Result<Product>::Failure(ErrorCode::kConflict,
                                    "存在有效预约时不允许改价，请先取消预约");
  }
  if (price_cents < 0) {
    return Result<Product>::Failure(ErrorCode::kInvalidArgument,
                                    "价格不能为负");
  }

  if (!title.empty()) {
    product->title = title;
  }
  if (!description.empty()) {
    product->description = description;
  }
  product->price_cents = price_cents;
  ++product->version;
  product->updated_at = clock_->NowSeconds();
  log_->Append(operator_id, "product", product_id, "修改信息", "已发布", "已发布");
  return Result<Product>::Success(*product);
}

Result<Product> ProductService::TakeOffline(Id operator_id, Id product_id,
                                            const std::string& reason) {
  Product* product = db_->FindProduct(product_id);
  if (product == nullptr) {
    return Result<Product>::Failure(ErrorCode::kNotFound, "商品不存在");
  }
  if (product->seller_id != operator_id) {
    return Result<Product>::Failure(ErrorCode::kForbidden, "只能下架自己的商品");
  }
  if (product->status == ProductStatus::kReserved) {
    return Result<Product>::Failure(
        ErrorCode::kStateViolation, "存在有效预约，请先取消预约再下架");
  }
  if (product->status != ProductStatus::kPublished) {
    return Result<Product>::Failure(ErrorCode::kStateViolation,
                                    "只有已发布的商品可以下架");
  }
  Status status = Transit(product, ProductStatus::kOffline, "卖家下架",
                          operator_id);
  if (!status.ok) {
    return Result<Product>::Failure(status.code, status.message);
  }
  if (!reason.empty()) {
    log_->Append(operator_id, "product", product_id, "下架原因：" + reason,
                 "已发布", "已下架");
  }
  return Result<Product>::Success(*product);
}

Result<Product> ProductService::ViolationOffline(Id admin_id, Id product_id,
                                                 const std::string& reason) {
  if (!IsAdmin(*db_, admin_id)) {
    return Result<Product>::Failure(ErrorCode::kForbidden, "仅管理员可处理违规");
  }
  if (reason.empty()) {
    return Result<Product>::Failure(ErrorCode::kInvalidArgument,
                                    "违规处理必须填写原因");
  }
  Product* product = db_->FindProduct(product_id);
  if (product == nullptr) {
    return Result<Product>::Failure(ErrorCode::kNotFound, "商品不存在");
  }
  if (product->status != ProductStatus::kPublished &&
      product->status != ProductStatus::kReserved) {
    return Result<Product>::Failure(ErrorCode::kStateViolation,
                                    "只有已发布或已预约的商品可违规下架");
  }

  // 已预约时联动取消预约，并记录取消原因。
  if (product->status == ProductStatus::kReserved) {
    const Reservation* active = db_->ActiveReservationOf(product_id);
    if (active != nullptr) {
      Reservation* mutable_active = db_->FindReservation(active->id);
      mutable_active->status = ReservationStatus::kCancelled;
      mutable_active->cancel_reason = "商品违规下架";
      log_->Append(admin_id, "reservation", mutable_active->id, "联动取消",
                   "已确认", "已取消");
    }
  }

  Status status =
      Transit(product, ProductStatus::kViolationOffline, "违规下架", admin_id);
  if (!status.ok) {
    return Result<Product>::Failure(status.code, status.message);
  }
  product->reject_reason = reason;
  return Result<Product>::Success(*product);
}

Status ProductService::ApplyReservationStatus(Id product_id,
                                              ProductStatus target,
                                              const std::string& action,
                                              Id operator_id) {
  Product* product = db_->FindProduct(product_id);
  return Transit(product, target, action, operator_id);
}

const Product* ProductService::Get(Id product_id) const {
  return db_->FindProduct(product_id);
}

}  // namespace trade
