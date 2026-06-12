export type ShippingStatus =
  | "PENDING"
  | "PREPARING"
  | "SHIPPING"
  | "DELIVERED"
  | "FAILED"
  | "CANCELLED";

export type ShippingProvider = "INTERNAL" | "GHN" | "GHTK" | "VIETTEL_POST" | "OTHER";

export type Shipment = {
  id: number;
  user_id: number;
  order_id: number;
  status: ShippingStatus;
  provider: ShippingProvider;
  tracking_code: string | null;
  shipping_fee: string;
  receiver_name: string;
  receiver_phone: string;
  house_number: string;
  ward: string;
  province: string;
  note: string | null;
  estimated_delivery_date: string | null;
  delivered_at: string | null;
  created_at: string;
  updated_at: string;
};

