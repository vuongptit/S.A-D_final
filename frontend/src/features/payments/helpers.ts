import type { PaymentStatus } from "./types";

export const paymentStatusLabels: Record<PaymentStatus, string> = {
  PENDING: "Chờ thanh toán",
  SUCCESS: "Đã thanh toán",
  FAILED: "Thanh toán thất bại",
  CANCELLED: "Đã hủy",
};

export const paymentStatusStyles: Record<PaymentStatus, string> = {
  PENDING: "bg-warning/10 text-warning",
  SUCCESS: "bg-success/10 text-success",
  FAILED: "bg-danger/10 text-danger",
  CANCELLED: "bg-neutral-100 text-neutral-600",
};
