import { apiClient } from "../../lib/axios";
import type { AddToCartRequest, CartResponse } from "./types";

export async function getCart() {
  const response = await apiClient.get<CartResponse>("/api/cart");
  return response.data;
}

export async function addToCart(payload: AddToCartRequest) {
  const response = await apiClient.post<CartResponse>(
    "/api/cart/items",
    payload,
  );
  return response.data;
}

export async function increaseCartItem(id: number) {
  const response = await apiClient.post<CartResponse>(
    `/api/cart/items/${id}/increase`,
  );
  return response.data;
}

export async function decreaseCartItem(id: number) {
  const response = await apiClient.post<CartResponse>(
    `/api/cart/items/${id}/decrease`,
  );
  return response.data;
}

export async function removeCartItem(id: number) {
  const response = await apiClient.delete<CartResponse>(
    `/api/cart/items/${id}`,
  );
  return response.data;
}

export async function clearCart() {
  const response = await apiClient.delete<CartResponse>("/api/cart/items");
  return response.data;
}
