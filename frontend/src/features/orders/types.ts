export type PaymentMethod = "COD" | "VNPAY";

export type OrderStatus =
  | "PENDING"
  | "CONFIRMED"
  | "PROCESSING"
  | "COMPLETED"
  | "CANCELLED";

export type OrderItem = {
  id: number;
  product_id: number;
  product_name: string;
  product_image: string | null;
  price: string;
  quantity: number;
  subtotal: string;
  created_at: string;
};

export type CheckoutAddressSnapshot = {
  id: number;
  receiver_name: string;
  phone: string;
  house_number: string;
  district: string;
  province: string;
};

export type CheckoutNote = {
  payment_method?: PaymentMethod;
  address?: CheckoutAddressSnapshot;
  customer_note?: string;
};

export type Order = {
  id: number;
  user_id: number;
  status: OrderStatus;
  total_amount: string;
  total_items: number;
  note: string | null;
  items: OrderItem[];
  created_at: string;
  updated_at: string;
};

export type CheckoutRequest = {
  note?: string;
};
