import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ChevronRight, Package, ReceiptText } from "lucide-react";
import { getOrders } from "./api";
import {
  formatOrderDate,
  orderStatusLabels,
  parseCheckoutNote,
  paymentMethodLabels,
  statusStyles,
} from "./helpers";
import { LinkButton } from "../../components/ui/Button";
import { formatCurrencyVND } from "../../lib/format";

export function OrdersListPage() {
  const ordersQuery = useQuery({
    queryKey: ["orders"],
    queryFn: () => getOrders(),
  });

  if (ordersQuery.isLoading) {
    return (
      <div className="h-72 animate-pulse rounded-lg border border-neutral-200 bg-white shadow-card" />
    );
  }

  if (ordersQuery.isError) {
    return (
      <div className="rounded-lg border border-danger/20 bg-danger/10 p-5 text-sm font-medium text-danger">
        Không thể tải danh sách đơn hàng. Vui lòng thử lại.
      </div>
    );
  }

  const orders = ordersQuery.data ?? [];

  return (
    <section className="space-y-6">
      <div className="flex flex-col gap-4 rounded-lg border border-neutral-200 bg-white p-6 shadow-card md:flex-row md:items-center md:justify-between">
        <div>
          <p className="text-sm font-semibold text-neutral-600">
            Lịch sử mua hàng
          </p>
          <h1 className="mt-1 text-2xl font-bold text-secondary">
            Đơn hàng của bạn
          </h1>
        </div>
        <div className="rounded-lg bg-neutral-50 px-4 py-3 text-sm font-bold text-secondary">
          {orders.length} đơn hàng
        </div>
      </div>

      {orders.length === 0 ? (
        <div className="rounded-lg border border-dashed border-neutral-300 bg-white p-8 text-center shadow-card">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-lg bg-primary text-secondary">
            <ReceiptText className="h-6 w-6" aria-hidden="true" />
          </div>
          <h2 className="mt-4 text-lg font-bold text-secondary">
            Chưa có đơn hàng
          </h2>
          <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-neutral-600">
            Các đơn hàng đã đặt sẽ xuất hiện tại đây cùng thông tin thanh toán
            và giao nhận.
          </p>
          <LinkButton to="/products" className="mt-5">
            Mua sắm ngay
          </LinkButton>
        </div>
      ) : (
        <div className="space-y-4">
          {orders.map((order) => {
            const checkoutNote = parseCheckoutNote(order.note);
            return (
              <Link
                key={order.id}
                to={`/orders/${order.id}`}
                className="grid gap-4 rounded-lg border border-neutral-200 bg-white p-5 shadow-card transition hover:-translate-y-0.5 hover:border-secondary/30 hover:shadow-soft md:grid-cols-[1fr_auto]"
              >
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-3">
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-neutral-100 text-secondary">
                      <Package className="h-5 w-5" aria-hidden="true" />
                    </div>
                    <div>
                      <p className="text-sm font-bold text-secondary">
                        Đơn hàng #{order.id}
                      </p>
                      <p className="text-xs text-neutral-600">
                        {formatOrderDate(order.created_at)}
                      </p>
                    </div>
                    <span
                      className={`rounded px-3 py-1 text-xs font-bold ${statusStyles[order.status]}`}
                    >
                      {orderStatusLabels[order.status]}
                    </span>
                  </div>

                  <div className="mt-4 grid gap-2 text-sm text-neutral-600 sm:grid-cols-2">
                    <p>{order.total_items} sản phẩm</p>
                    <p>
                      {checkoutNote?.payment_method
                        ? paymentMethodLabels[checkoutNote.payment_method]
                        : "Chưa có thông tin thanh toán"}
                    </p>
                    <p className="sm:col-span-2">
                      {checkoutNote?.address
                        ? `${checkoutNote.address.house_number}, ${checkoutNote.address.district}, ${checkoutNote.address.province}`
                        : "Chưa có địa chỉ giao hàng"}
                    </p>
                  </div>
                </div>

                <div className="flex items-center justify-between gap-4 md:justify-end">
                  <p className="text-lg font-bold text-secondary">
                    {formatCurrencyVND(order.total_amount)}
                  </p>
                  <ChevronRight className="h-5 w-5 text-neutral-500" />
                </div>
              </Link>
            );
          })}
        </div>
      )}
    </section>
  );
}
