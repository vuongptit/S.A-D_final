import { apiClient } from "../../lib/axios";
import type { CheckoutRequest, Order, OrderStatus } from "./types";

export async function checkout(payload: CheckoutRequest) {
  const response = await apiClient.post<Order>("/api/orders/checkout", payload);
  return response.data;
}

export async function getOrders(params?: { status?: OrderStatus | "" }) {
  const response = await apiClient.get<Order[]>("/api/orders", { params });
  return response.data;
}

export async function getOrder(id: string) {
  const response = await apiClient.get<Order>(`/api/orders/${id}`);
  return response.data;
}

export async function updateOrderStatus(id: number, status: Exclude<OrderStatus, "CANCELLED">) {
  const response = await apiClient.patch<Order>(`/api/orders/${id}/status`, {
    status,
  });
  return response.data;
}

export async function cancelOrder(id: number) {
  const response = await apiClient.post<Order>(`/api/orders/${id}/cancel`);
  return response.data;
}
