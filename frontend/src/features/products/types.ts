export type CategoryBrief = {
  id: number;
  name: string;
};

export type ProductImage = {
  id: number;
  image_url: string;
  alt_text?: string | null;
  is_primary?: boolean;
  sort_order?: number;
};

export type ProductListItem = {
  id: number;
  name: string;
  price: string;
  stock: number;
  product_type: string;
  category: CategoryBrief;
  primary_image?: ProductImage | null;
  is_active: boolean;
};

export type ProductDetail = {
  id: number;
  name: string;
  price: string;
  stock: number;
  product_type: string;
  description?: string | null;
  category: CategoryBrief;
  images: ProductImage[];
  primary_image?: ProductImage | null;
  detail?: Record<string, string | number> | null;
  is_active: boolean;
};

export type RelatedProduct = {
  id: number;
  name: string;
  price: string | number;
  stock?: number;
  category: string | CategoryBrief;
  image_url?: string | null;
  primary_image?: ProductImage | null;
  reason?: string;
};
