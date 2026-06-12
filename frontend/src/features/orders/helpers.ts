import type { CheckoutNote, OrderStatus, PaymentMethod } from "./types";

export const paymentMethodLabels: Record<PaymentMethod, string> = {
  COD: "Thanh toán khi nhận hàng",
  VNPAY: "VNPay",
};

export const orderStatusLabels: Record<OrderStatus, string> = {
  PENDING: "Chờ xác nhận",
  CONFIRMED: "Đã xác nhận",
  PROCESSING: "Đang xử lý",
  COMPLETED: "Hoàn tất",
  CANCELLED: "Đã hủy",
};

export const statusStyles: Record<OrderStatus, string> = {
  PENDING: "bg-warning/10 text-warning",
  CONFIRMED: "bg-primary/30 text-secondary",
  PROCESSING: "bg-neutral-100 text-secondary",
  COMPLETED: "bg-success/10 text-success",
  CANCELLED: "bg-danger/10 text-danger",
};

export function parseCheckoutNote(note: string | null): CheckoutNote | null {
  if (!note) {
    return null;
  }

  try {
    const parsed = JSON.parse(note) as CheckoutNote;
    if (parsed && typeof parsed === "object") {
      return parsed;
    }
  } catch {
    return { customer_note: note };
  }

  return null;
}

export function formatOrderDate(value: string) {
  return new Intl.DateTimeFormat("vi-VN", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}
