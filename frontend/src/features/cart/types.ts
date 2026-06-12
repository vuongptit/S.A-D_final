export type CartItem = {
  id: number;
  product_id: number;
  product_name: string | null;
  product_image: string | null;
  price: string | null;
  stock: number | null;
  is_active: boolean;
  quantity: number;
  subtotal: string | null;
  product_unavailable: boolean;
};

export type CartResponse = {
  id: number;
  user_id: number;
  total: string;
  total_items: number;
  items: CartItem[];
};

export type AddToCartRequest = {
  product_id: number;
  quantity?: number;
};
