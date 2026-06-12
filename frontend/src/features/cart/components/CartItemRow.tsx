import { ImageOff, Minus, Plus, Trash2 } from "lucide-react";
import type { CartItem } from "../types";
import { Button } from "../../../components/ui/Button";
import { formatCurrencyVND } from "../../../lib/format";

type CartItemRowProps = {
  item: CartItem;
  onIncrease: () => void;
  onDecrease: () => void;
  onRemove: () => void;
};

export function CartItemRow({
  item,
  onIncrease,
  onDecrease,
  onRemove,
}: CartItemRowProps) {
  const unavailable = item.product_unavailable || !item.is_active;

  return (
    <div className="grid gap-4 rounded-lg border border-neutral-200 bg-white p-4 shadow-card sm:grid-cols-[112px_1fr]">
      <div className="flex h-28 w-full items-center justify-center overflow-hidden rounded-lg bg-neutral-100">
        {item.product_image ? (
          <img
            src={item.product_image}
            alt={item.product_name ?? "Sản phẩm"}
            className="h-full w-full object-cover"
          />
        ) : (
          <ImageOff className="h-7 w-7 text-neutral-500" aria-hidden="true" />
        )}
      </div>

      <div className="flex min-w-0 flex-col gap-3">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="min-w-0">
            <p className="line-clamp-2 text-sm font-semibold text-secondary">
              {item.product_name ?? "Sản phẩm không xác định"}
            </p>
            <p className="mt-1 text-xs text-neutral-600">
              Mã sản phẩm: #{item.product_id}
            </p>
          </div>
          <p className="text-sm font-bold text-secondary">
            {formatCurrencyVND(item.price ?? 0)}
          </p>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="inline-flex items-center rounded-lg border border-neutral-200 bg-neutral-50 p-1">
            <Button
              type="button"
              variant="ghost"
              onClick={onDecrease}
              className="h-8 min-h-0 w-8 p-0"
              aria-label="Giảm số lượng"
              title="Giảm số lượng"
            >
              <Minus className="h-4 w-4" aria-hidden="true" />
            </Button>
            <span className="min-w-9 text-center text-sm font-bold text-secondary">
              {item.quantity}
            </span>
            <Button
              type="button"
              variant="ghost"
              onClick={onIncrease}
              className="h-8 min-h-0 w-8 p-0"
              aria-label="Tăng số lượng"
              title="Tăng số lượng"
            >
              <Plus className="h-4 w-4" aria-hidden="true" />
            </Button>
          </div>

          <div className="flex items-center gap-3">
            <p className="text-sm font-semibold text-secondary">
              Tạm tính: {formatCurrencyVND(item.subtotal ?? 0)}
            </p>
            <Button
              type="button"
              variant="ghost"
              onClick={onRemove}
              className="h-9 min-h-0 w-9 p-0 text-danger hover:bg-danger/10"
              aria-label="Xóa sản phẩm"
              title="Xóa sản phẩm"
            >
              <Trash2 className="h-4 w-4" aria-hidden="true" />
            </Button>
          </div>
        </div>

        {unavailable ? (
          <p className="rounded bg-danger/10 px-3 py-2 text-xs font-semibold text-danger">
            Sản phẩm hiện không khả dụng.
          </p>
        ) : null}
      </div>
    </div>
  );
}
