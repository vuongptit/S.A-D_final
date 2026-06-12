import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, ImageOff, Package, ShoppingCart, Sparkles } from "lucide-react";
import { toast } from "react-toastify";
import { getProductDetail, getRelatedProducts } from "./api";
import { addToCart } from "../cart/api";
import { formatCurrencyVND } from "../../lib/format";
import { Button, LinkButton } from "../../components/ui/Button";
import { useAuthStore } from "../auth/store";
import type { RelatedProduct } from "./types";
import { getProductDetailLabel, getProductTypeLabel } from "./helpers";

export function ProductDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { accessToken, user } = useAuthStore();
  const queryClient = useQueryClient();

  const productQuery = useQuery({
    queryKey: ["product", id],
    queryFn: () => getProductDetail(id ?? ""),
    enabled: Boolean(id),
  });

  const addMutation = useMutation({
    mutationFn: () => addToCart({ product_id: Number(id), quantity: 1 }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["cart"] });
      toast.success("Đã thêm sản phẩm vào giỏ hàng");
    },
    onError: (error: any) => {
      toast.error(error?.message || "Không thể thêm sản phẩm vào giỏ hàng");
    },
  });

  const relatedQuery = useQuery({
    queryKey: ["related-products", id, user?.id],
    queryFn: () =>
      getRelatedProducts({
        product: productQuery.data!,
        userId: user?.id,
        limit: 4,
      }),
    enabled: Boolean(productQuery.data),
  });

  if (productQuery.isLoading) {
    return (
      <div className="h-96 animate-pulse rounded-lg border border-neutral-200 bg-white shadow-card" />
    );
  }

  if (productQuery.isError || !productQuery.data) {
    return (
      <div className="rounded-lg border border-danger/20 bg-danger/10 p-5 text-sm font-medium text-danger">
        Không tìm thấy sản phẩm.
      </div>
    );
  }

  const product = productQuery.data;
  const images =
    product.images.length > 0
      ? product.images
      : product.primary_image
        ? [product.primary_image]
        : [];
  const soldOut = product.stock <= 0 || !product.is_active;

  const handleAdd = () => {
    if (!accessToken) {
      navigate("/login", { state: { from: `/products/${id}` } });
      return;
    }
    addMutation.mutate();
  };

  return (
    <div className="space-y-8">
      <button
        type="button"
        onClick={() => navigate(-1)}
        className="inline-flex items-center gap-2 rounded-lg px-2 py-1 text-sm font-semibold text-neutral-700 transition hover:bg-neutral-100 hover:text-secondary"
      >
        <ArrowLeft className="h-4 w-4" aria-hidden="true" />
        Quay lại
      </button>

      <section className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
        <div className="rounded-lg border border-neutral-200 bg-white p-4 shadow-card">
          {images.length > 0 ? (
            <div className="grid gap-3 sm:grid-cols-2">
              {images.map((image, index) => (
                <div
                  key={image.id}
                  className={index === 0 ? "sm:col-span-2" : undefined}
                >
                  <img
                    src={image.image_url}
                    alt={image.alt_text ?? product.name}
                    className={`w-full rounded-lg object-cover ${
                      index === 0 ? "h-[420px]" : "h-48"
                    }`}
                  />
                </div>
              ))}
            </div>
          ) : (
            <div className="flex h-[420px] flex-col items-center justify-center rounded-lg bg-neutral-100 text-neutral-500">
              <ImageOff className="h-10 w-10" aria-hidden="true" />
              <span className="mt-2 text-sm">Chưa có ảnh sản phẩm</span>
            </div>
          )}
        </div>

        <div className="rounded-lg border border-neutral-200 bg-white p-6 shadow-card">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded bg-primary px-2.5 py-1 text-xs font-bold text-secondary">
              {getProductTypeLabel(product.product_type)}
            </span>
            <span className="rounded bg-neutral-100 px-2.5 py-1 text-xs font-semibold text-neutral-700">
              {product.category.name}
            </span>
            {soldOut ? (
              <span className="rounded bg-danger px-2.5 py-1 text-xs font-semibold text-white">
                Hết hàng
              </span>
            ) : null}
          </div>

          <h1 className="mt-4 text-3xl font-bold leading-tight text-secondary">
            {product.name}
          </h1>
          <p className="mt-3 text-sm leading-6 text-neutral-600">
            {product.description ?? "Sản phẩm chưa có mô tả chi tiết."}
          </p>

          <div className="mt-6 rounded-lg bg-neutral-50 p-4">
            <p className="text-3xl font-bold text-secondary">
              {formatCurrencyVND(product.price)}
            </p>
            <div className="mt-3 flex items-center gap-2 text-sm font-medium text-neutral-600">
              <Package className="h-4 w-4" aria-hidden="true" />
              Còn {product.stock} sản phẩm trong kho
            </div>
          </div>

          {product.detail ? (
            <div className="mt-6 border-t border-neutral-200 pt-5">
              <h2 className="text-base font-semibold text-secondary">
                Thông tin sản phẩm
              </h2>
              <dl className="mt-3 grid gap-3 text-sm text-neutral-700">
                {Object.entries(product.detail).map(([key, value]) => (
                  <div
                    key={key}
                    className="flex items-center justify-between gap-4 rounded-lg bg-neutral-50 px-4 py-3"
                  >
                    <dt className="text-neutral-600">
                      {getProductDetailLabel(key)}
                    </dt>
                    <dd className="text-right font-semibold text-secondary">
                      {key === "warranty" ? `${value} tháng` : String(value)}
                    </dd>
                  </div>
                ))}
              </dl>
            </div>
          ) : null}

          <Button
            onClick={handleAdd}
            disabled={addMutation.isPending || soldOut}
            className="mt-6 w-full"
          >
            <ShoppingCart className="h-4 w-4" aria-hidden="true" />
            {addMutation.isPending ? "Đang thêm..." : "Thêm vào giỏ hàng"}
          </Button>
        </div>
      </section>

      <section className="space-y-4">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <div className="inline-flex items-center gap-2 rounded bg-white px-3 py-1 text-xs font-semibold text-neutral-700 shadow-sm">
              <Sparkles className="h-4 w-4 text-warning" aria-hidden="true" />
              Gợi ý AI
            </div>
            <h2 className="mt-3 text-2xl font-bold text-secondary">
              Sản phẩm liên quan
            </h2>
          </div>
          <p className="max-w-md text-sm leading-6 text-neutral-600">
            Dựa trên hành vi mua sắm và nhóm sản phẩm tương tự.
          </p>
        </div>

        {relatedQuery.isLoading ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {Array.from({ length: 4 }).map((_, index) => (
              <div
                key={index}
                className="h-72 animate-pulse rounded-lg border border-neutral-200 bg-white"
              />
            ))}
          </div>
        ) : relatedQuery.data && relatedQuery.data.length > 0 ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {relatedQuery.data.map((item) => (
              <RelatedProductCard key={item.id} product={item} />
            ))}
          </div>
        ) : (
          <div className="rounded-lg border border-neutral-200 bg-white p-5 text-sm text-neutral-600">
            Chưa có sản phẩm liên quan.
          </div>
        )}
      </section>
    </div>
  );
}

function RelatedProductCard({ product }: { product: RelatedProduct }) {
  const navigate = useNavigate();
  const image = product.image_url ?? product.primary_image?.image_url;
  const category =
    typeof product.category === "string" ? product.category : product.category.name;

  return (
    <article className="flex h-full flex-col overflow-hidden rounded-lg border border-neutral-200 bg-white shadow-card transition hover:-translate-y-0.5 hover:shadow-soft">
      <button
        type="button"
        onClick={() => navigate(`/products/${product.id}`)}
        className="group flex flex-1 flex-col text-left"
      >
        <div className="flex h-44 items-center justify-center overflow-hidden bg-neutral-100">
          {image ? (
            <img
              src={image}
              alt={product.name}
              className="h-full w-full object-cover transition group-hover:scale-105"
            />
          ) : (
            <span className="text-xs text-neutral-600">Chưa có ảnh</span>
          )}
        </div>
        <div className="flex flex-1 flex-col p-4">
          <p className="text-xs font-semibold uppercase text-neutral-500">
            {category}
          </p>
          <h3 className="mt-2 line-clamp-2 min-h-12 text-sm font-semibold leading-6 text-secondary">
            {product.name}
          </h3>
          <p className="mt-3 text-lg font-bold text-secondary">
            {formatCurrencyVND(product.price)}
          </p>
        </div>
      </button>
      <LinkButton
        to={`/products/${product.id}`}
        variant="ghost"
        className="mx-4 mb-4 border border-neutral-200"
      >
        Xem chi tiết
      </LinkButton>
    </article>
  );
}
