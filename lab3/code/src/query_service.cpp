// Copyright 2026 王龙翔. All rights reserved.
// 查询与统计服务（REQ-009、REQ-015）。

#include <algorithm>
#include <cctype>
#include <map>
#include <string>
#include <vector>
#include "trade/services.hpp"


namespace trade {

namespace {

std::string ToLower(std::string text) {
  std::transform(text.begin(), text.end(), text.begin(),
                 [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
  return text;
}

bool Contains(const std::string& haystack, const std::string& needle) {
  if (needle.empty()) {
    return true;
  }
  return ToLower(haystack).find(ToLower(needle)) != std::string::npos;
}

}  // namespace

std::vector<Product> QueryService::Search(const Filter& filter) const {
  std::vector<Product> out;
  for (const auto& product : db_->AllProducts()) {
    if (filter.only_published && !product.IsPubliclyVisible()) {
      continue;
    }
    if (!filter.category.empty() && product.category != filter.category) {
      continue;
    }
    if (filter.min_price_cents >= 0 &&
        product.price_cents < filter.min_price_cents) {
      continue;
    }
    if (filter.max_price_cents >= 0 &&
        product.price_cents > filter.max_price_cents) {
      continue;
    }
    const bool hit = Contains(product.title, filter.keyword) ||
                     Contains(product.description, filter.keyword);
    if (!hit) {
      continue;
    }
    out.push_back(product);
  }
  // 按发布时间倒序；时间相同则按 id 倒序，保证结果稳定。
  std::sort(out.begin(), out.end(), [](const Product& a, const Product& b) {
    if (a.created_at != b.created_at) {
      return a.created_at > b.created_at;
    }
    return a.id > b.id;
  });
  return out;
}

std::map<ProductStatus, int> QueryService::CountByStatus() const {
  std::map<ProductStatus, int> counts;
  for (const auto& product : db_->AllProducts()) {
    ++counts[product.status];
  }
  return counts;
}

std::map<std::string, int> QueryService::CountByCategory() const {
  std::map<std::string, int> counts;
  for (const auto& product : db_->AllProducts()) {
    const bool ever_public =
        product.status == ProductStatus::kPublished ||
        product.status == ProductStatus::kReserved ||
        product.status == ProductStatus::kSold ||
        product.status == ProductStatus::kOffline;
    if (ever_public && !product.category.empty()) {
      ++counts[product.category];
    }
  }
  return counts;
}

double QueryService::ReservationSuccessRate() const {
  int total = 0;
  int completed = 0;
  for (const auto& reservation : db_->AllReservations()) {
    ++total;
    if (reservation.status == ReservationStatus::kCompleted) {
      ++completed;
    }
  }
  if (total == 0) {
    return -1.0;  // 分母为 0，展示层显示为“—”
  }
  return static_cast<double>(completed) / static_cast<double>(total) * 100.0;
}

int QueryService::ReservationCountOf(Id seller_id) const {
  int count = 0;
  for (const auto& product : db_->ProductsBySeller(seller_id)) {
    count += static_cast<int>(db_->ReservationsByProduct(product.id).size());
  }
  return count;
}

}  // namespace trade
