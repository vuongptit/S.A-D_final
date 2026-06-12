import type { ShippingStatus } from "./types";

export const shippingStatusLabels: Record<ShippingStatus, string> = {
  PENDING: "Đã tạo vận đơn",
  PREPARING: "Đang chuẩn bị",
  SHIPPING: "Đang giao",
  DELIVERED: "Đã giao",
  FAILED: "Giao thất bại",
  CANCELLED: "Đã hủy",
};

export const shippingStatusStyles: Record<ShippingStatus, string> = {
  PENDING: "bg-warning/10 text-warning",
  PREPARING: "bg-primary/30 text-secondary",
  SHIPPING: "bg-neutral-100 text-secondary",
  DELIVERED: "bg-success/10 text-success",
  FAILED: "bg-danger/10 text-danger",
  CANCELLED: "bg-neutral-100 text-neutral-600",
};
