import { useNavigate } from "react-router-dom";
import { Eye, ImageOff, ShoppingCart } from "lucide-react";
import type { ProductListItem } from "../types";
import { Button, LinkButton } from "../../../components/ui/Button";
import { formatCurrencyVND } from "../../../lib/format";
import { useAuthStore } from "../../auth/store";
import { getProductTypeLabel } from "../helpers";

type ProductCardProps = {
  product: ProductListItem;
  onAddToCart: (productId: number) => void;
};

export function ProductCard({ product, onAddToCart }: ProductCardProps) {
  const navigate = useNavigate();
  const { accessToken } = useAuthStore();
  const primaryImage = product.primary_image?.image_url;
  const soldOut = product.stock <= 0 || !product.is_active;

  const handleAdd = () => {
    if (!accessToken) {
      navigate("/login", { state: { from: "/products" } });
      return;
    }
    onAddToCart(product.id);
  };

  return (
    <article className="group flex h-full flex-col overflow-hidden rounded-lg border border-neutral-200 bg-white shadow-card transition hover:-translate-y-0.5 hover:border-neutral-300 hover:shadow-soft">
      <LinkButton
        to={`/products/${product.id}`}
        variant="ghost"
        className="block h-auto min-h-0 rounded-none p-0 text-left hover:bg-transparent"
      >
        <div className="relative aspect-[4/3] overflow-hidden bg-neutral-100">
          {primaryImage ? (
            <img
              src={primaryImage}
              alt={product.primary_image?.alt_text ?? product.name}
              className="h-full w-full object-cover transition duration-300 group-hover:scale-105"
            />
          ) : (
            <div className="flex h-full flex-col items-center justify-center gap-2 text-neutral-500">
              <ImageOff className="h-8 w-8" aria-hidden="true" />
              <span className="text-xs">Chưa có ảnh</span>
            </div>
          )}
          <span className="absolute left-3 top-3 rounded bg-white/95 px-2.5 py-1 text-xs font-semibold text-secondary shadow-sm">
            {getProductTypeLabel(product.product_type)}
          </span>
          {soldOut ? (
            <span className="absolute right-3 top-3 rounded bg-danger px-2.5 py-1 text-xs font-semibold text-white shadow-sm">
              Hết hàng
            </span>
          ) : null}
        </div>
      </LinkButton>

      <div className="flex flex-1 flex-col p-4">
        <p className="text-xs font-semibold uppercase text-neutral-500">
          {product.category.name}
        </p>
        <h3 className="mt-2 line-clamp-2 min-h-12 text-base font-semibold leading-6 text-secondary">
          {product.name}
        </h3>
        <div className="mt-3 flex items-end justify-between gap-3">
          <p className="text-lg font-bold text-secondary">
            {formatCurrencyVND(product.price)}
          </p>
          <p className="text-xs font-medium text-neutral-600">
            Còn {product.stock}
          </p>
        </div>

        <div className="mt-4 grid grid-cols-[0.85fr_1fr] gap-2">
          <LinkButton
            to={`/products/${product.id}`}
            variant="ghost"
            className="border border-neutral-200"
          >
            <Eye className="h-4 w-4" aria-hidden="true" />
            Xem
          </LinkButton>
          <Button onClick={handleAdd} disabled={soldOut}>
            <ShoppingCart className="h-4 w-4" aria-hidden="true" />
            Thêm
          </Button>
        </div>
      </div>
    </article>
  );
}
