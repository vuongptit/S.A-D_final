import { apiClient } from "../../lib/axios";
import type {
  CategoryBrief,
  ProductDetail,
  ProductImage,
  ProductListItem,
  RelatedProduct,
} from "./types";

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export async function getProducts(params?: {
  page?: number;
  keyword?: string;
  category?: number;
  page_size?: number;
  include_inactive?: boolean;
  type?: string;
}) {
  const response = await apiClient.get<PaginatedResponse<ProductListItem>>("/api/products", { params });
  return response.data;
}

export async function getProductDetail(id: string) {
  const response = await apiClient.get<ProductDetail>(`/api/products/${id}`);
  return response.data;
}

export type Category = CategoryBrief & {
  is_active: boolean;
  created_at: string;
  updated_at: string;
};

export type ProductType = "BOOK" | "ELECTRONICS" | "FASHION";

export type ProductDetailPayload =
  | {
      author: string;
      publisher: string;
      isbn: string;
    }
  | {
      brand: string;
      warranty: number;
    }
  | {
      size: string;
      color: string;
    };

export type CreateProductPayload = {
  name: string;
  price: string;
  stock: number;
  category: number;
  product_type: ProductType;
  description?: string | null;
  is_active: boolean;
  detail: ProductDetailPayload;
  images?: Array<Pick<ProductImage, "image_url" | "alt_text" | "is_primary" | "sort_order">>;
};

export type UpdateProductPayload = {
  name?: string;
  price?: string;
  stock?: number;
  category?: number;
  description?: string | null;
  is_active?: boolean;
  detail?: Partial<ProductDetailPayload>;
  images?: Array<Pick<ProductImage, "image_url" | "alt_text" | "is_primary" | "sort_order">>;
};

export async function getCategories(params?: { include_inactive?: boolean }) {
  const response = await apiClient.get<Category[]>("/api/products/categories", {
    params,
  });
  return response.data;
}

export async function createCategory(payload: { name: string; is_active: boolean }) {
  const response = await apiClient.post<Category>("/api/products/categories", payload);
  return response.data;
}

export async function createProduct(payload: CreateProductPayload) {
  const response = await apiClient.post<ProductDetail>("/api/products", payload);
  return response.data;
}

export async function updateProduct(id: number, payload: UpdateProductPayload) {
  const response = await apiClient.patch<ProductDetail>(`/api/products/${id}`, payload);
  return response.data;
}

export async function deleteProduct(id: number) {
  await apiClient.delete(`/api/products/${id}`);
}

type RecommendationItem = {
  product_id: string;
  name: string;
  category: string;
  price: number;
  stock?: number;
  image_url?: string | null;
  reason?: string;
};

type RecommendationResponse = {
  recommendations: RecommendationItem[];
};

export async function getRelatedProducts(params: {
  product: ProductDetail;
  userId?: number;
  limit?: number;
}) {
  const limit = params.limit ?? 4;
  const related: RelatedProduct[] = [];

  if (params.userId) {
    try {
      const response = await apiClient.get<RecommendationResponse>("/api/recommendations/hybrid", {
        params: {
          user_id: params.userId,
          current_product_id: params.product.id,
          query: [
            params.product.name,
            params.product.category.name,
            params.product.product_type,
            params.product.description ?? "",
          ].join(" "),
          limit: limit + 8,
        },
      });
      related.push(
        ...response.data.recommendations
          .filter((item) => Number(item.product_id) !== params.product.id)
          .map((item) => ({
            id: Number(item.product_id),
            name: item.name,
            price: item.price,
            stock: item.stock,
            category: item.category,
            image_url: item.image_url,
            reason: item.reason,
          })),
      );
    } catch {
      // Product-service fallback below keeps the detail page useful if AI is unavailable.
    }
  }

  if (related.length < limit) {
    const fallback = await getProducts({ category: params.product.category.id });
    related.push(
      ...fallback.results
        .filter((item) => item.id !== params.product.id)
        .map((item) => ({
          id: item.id,
          name: item.name,
          price: item.price,
          stock: item.stock,
          category: item.category,
          primary_image: item.primary_image,
          reason: "Same category fallback",
        })),
    );
  }

  const seen = new Set<number>();
  return related.filter((item) => {
    if (seen.has(item.id)) return false;
    seen.add(item.id);
    return true;
  }).slice(0, limit);
}
