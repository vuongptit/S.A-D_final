import { apiClient } from "../../lib/axios";
import type { PaymentTransaction, VNPayReturnResult } from "./types";

export async function createVNPayPayment(orderId: number) {
  const response = await apiClient.post<PaymentTransaction>(
    "/api/payments/vnpay/create",
    { order_id: orderId },
  );
  return response.data;
}

export async function getPayments(params?: {
  order_id?: number | string;
  status?: string;
}) {
  const response = await apiClient.get<PaymentTransaction[]>("/api/payments", {
    params,
  });
  return response.data;
}

export async function handleVNPayReturn(search: string) {
  const response = await apiClient.get<VNPayReturnResult>(
    `/api/payments/vnpay/return${search}`,
  );
  return response.data;
}

