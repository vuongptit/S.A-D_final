export const productTypeLabels: Record<string, string> = {
  BOOK: "Sách",
  ELECTRONICS: "Điện tử",
  FASHION: "Thời trang",
};

export const productDetailLabels: Record<string, string> = {
  author: "Tác giả",
  publisher: "Nhà xuất bản",
  isbn: "ISBN",
  brand: "Thương hiệu",
  warranty: "Bảo hành",
  size: "Kích cỡ",
  color: "Màu sắc",
};

export function getProductTypeLabel(type: string | null | undefined) {
  if (!type) {
    return "Sản phẩm";
  }

  return productTypeLabels[type] ?? "Sản phẩm";
}

export function getProductDetailLabel(key: string) {
  return productDetailLabels[key] ?? key;
}
