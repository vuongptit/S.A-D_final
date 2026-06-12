import { apiClient } from "../../lib/axios";
import type { Shipment } from "./types";

export async function getShipments(params?: {
  order_id?: number | string;
  status?: string;
}) {
  const response = await apiClient.get<Shipment[]>("/api/shipping/shipments", {
    params,
  });
  return response.data;
}

