import { useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Ban, CheckCircle2, ChevronRight, PackageCheck } from "lucide-react";
import { toast } from "react-toastify";
import { Button } from "../../components/ui/Button";
import { formatCurrencyVND } from "../../lib/format";
import {
  cancelOrder,
  getOrders,
  updateOrderStatus,
} from "../orders/api";
import type { Order, OrderStatus } from "../orders/types";
import {
  formatOrderDate,
  orderStatusLabels,
  parseCheckoutNote,
  paymentMethodLabels,
  statusStyles,
} from "../orders/helpers";

const statusFilters: Array<OrderStatus | ""> = [
  "",
  "PENDING",
  "CONFIRMED",
  "PROCESSING",
  "COMPLETED",
  "CANCELLED",
];

const nextStatusMap: Partial<Record<OrderStatus, Exclude<OrderStatus, "CANCELLED">>> = {
  PENDING: "CONFIRMED",
  CONFIRMED: "PROCESSING",
  PROCESSING: "COMPLETED",
};

export function AdminOrdersPage() {
  const queryClient = useQueryClient();
  const [statusFilter, setStatusFilter] = useState<OrderStatus | "">("");

  const ordersQuery = useQuery({
    queryKey: ["admin-orders", statusFilter],
    queryFn: () =>
      getOrders(statusFilter ? { status: statusFilter } : undefined),
  });

  const orders = ordersQuery.data ?? [];

  const totals = useMemo(() => {
    return orders.reduce(
      (acc, order) => {
        acc.revenue += Number(order.total_amount || 0);
        acc.items += order.total_items;
        return acc;
      },
      { revenue: 0, items: 0 },
    );
  }, [orders]);

  const statusMutation = useMutation({
    mutationFn: ({ id, status }: { id: number; status: Exclude<OrderStatus, "CANCELLED"> }) =>
      updateOrderStatus(id, status),
    onSuccess: () => {
      toast.success("Đã cập nhật trạng thái đơn hàng");
      invalidateOrders();
    },
    onError: (error: any) => {
      toast.error(error?.response?.data?.detail || "Không thể cập nhật đơn hàng");
    },
  });

  const cancelMutation = useMutation({
    mutationFn: cancelOrder,
    onSuccess: () => {
      toast.success("Đã hủy đơn hàng");
      invalidateOrders();
    },
    onError: (error: any) => {
      toast.error(error?.response?.data?.detail || "Không thể hủy đơn hàng");
    },
  });

  const invalidateOrders = () => {
    queryClient.invalidateQueries({ queryKey: ["admin-orders"] });
    queryClient.invalidateQueries({ queryKey: ["admin-orders-summary"] });
    queryClient.invalidateQueries({ queryKey: ["orders"] });
  };

  const handleAdvanceStatus = (order: Order) => {
    const nextStatus = nextStatusMap[order.status];
    if (!nextStatus) return;
    statusMutation.mutate({ id: order.id, status: nextStatus });
  };

  const handleCancel = (order: Order) => {
    if (!window.confirm(`Hủy đơn hàng #${order.id}?`)) {
      return;
    }
    cancelMutation.mutate(order.id);
  };

  return (
    <section className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm font-semibold text-neutral-600">
            Vận hành đơn hàng
          </p>
          <h1 className="mt-1 text-2xl font-bold text-secondary">
            Đơn hàng
          </h1>
        </div>
        <div className="grid grid-cols-2 gap-3 sm:flex">
          <SummaryPill label="Tổng đơn" value={String(orders.length)} />
          <SummaryPill label="Sản phẩm" value={String(totals.items)} />
          <SummaryPill label="Doanh thu" value={formatCurrencyVND(totals.revenue)} />
        </div>
      </div>

      <div className="flex gap-2 overflow-x-auto rounded-lg border border-neutral-200 bg-white p-2 shadow-card">
        {statusFilters.map((status) => (
          <button
            key={status || "ALL"}
            type="button"
            onClick={() => setStatusFilter(status)}
            className={`min-w-max rounded-lg px-4 py-2 text-sm font-bold transition ${
              statusFilter === status
                ? "bg-secondary text-white"
                : "text-neutral-700 hover:bg-neutral-100"
            }`}
          >
            {status ? orderStatusLabels[status] : "Tất cả"}
          </button>
        ))}
      </div>

      <div className="overflow-hidden rounded-lg border border-neutral-200 bg-white shadow-card">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[980px] text-left text-sm">
            <thead className="bg-neutral-50 text-xs font-bold uppercase text-neutral-600">
              <tr>
                <th className="px-4 py-3">Đơn hàng</th>
                <th className="px-4 py-3">Khách hàng</th>
                <th className="px-4 py-3">Giao hàng</th>
                <th className="px-4 py-3">Thanh toán</th>
                <th className="px-4 py-3">Tổng tiền</th>
                <th className="px-4 py-3">Trạng thái</th>
                <th className="px-4 py-3 text-right">Thao tác</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-neutral-200">
              {ordersQuery.isLoading ? (
                <tr>
                  <td colSpan={7} className="px-4 py-8 text-center text-neutral-600">
                    Đang tải đơn hàng...
                  </td>
                </tr>
              ) : orders.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-4 py-8 text-center text-neutral-600">
                    Chưa có đơn hàng phù hợp.
                  </td>
                </tr>
              ) : (
                orders.map((order) => {
                  const note = parseCheckoutNote(order.note);
                  const address = note?.address;
                  const nextStatus = nextStatusMap[order.status];
                  const canCancel =
                    order.status !== "COMPLETED" && order.status !== "CANCELLED";

                  return (
                    <tr key={order.id} className="align-top">
                      <td className="px-4 py-4">
                        <p className="font-bold text-secondary">
                          #{order.id}
                        </p>
                        <p className="mt-1 text-xs text-neutral-600">
                          {formatOrderDate(order.created_at)}
                        </p>
                        <p className="mt-1 text-xs text-neutral-600">
                          {order.total_items} sản phẩm
                        </p>
                      </td>
                      <td className="px-4 py-4 text-neutral-700">
                        User #{order.user_id}
                      </td>
                      <td className="px-4 py-4">
                        {address ? (
                          <div>
                            <p className="font-semibold text-secondary">
                              {address.receiver_name}
                            </p>
                            <p className="mt-1 text-xs text-neutral-600">
                              {address.phone}
                            </p>
                            <p className="mt-1 max-w-xs text-xs leading-5 text-neutral-600">
                              {address.house_number}, {address.district},{" "}
                              {address.province}
                            </p>
                          </div>
                        ) : (
                          <span className="text-neutral-500">Chưa có</span>
                        )}
                      </td>
                      <td className="px-4 py-4">
                        {note?.payment_method
                          ? paymentMethodLabels[note.payment_method]
                          : "Chưa có"}
                      </td>
                      <td className="px-4 py-4 font-bold text-secondary">
                        {formatCurrencyVND(order.total_amount)}
                      </td>
                      <td className="px-4 py-4">
                        <span
                          className={`rounded px-2.5 py-1 text-xs font-bold ${statusStyles[order.status]}`}
                        >
                          {orderStatusLabels[order.status]}
                        </span>
                      </td>
                      <td className="px-4 py-4">
                        <div className="flex justify-end gap-2">
                          {nextStatus ? (
                            <Button
                              type="button"
                              variant="ghost"
                              onClick={() => handleAdvanceStatus(order)}
                              disabled={statusMutation.isPending}
                              className="h-9 min-h-0 border border-neutral-200 px-3"
                            >
                              {nextStatus === "COMPLETED" ? (
                                <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
                              ) : (
                                <ChevronRight className="h-4 w-4" aria-hidden="true" />
                              )}
                              {orderStatusLabels[nextStatus]}
                            </Button>
                          ) : null}
                          {canCancel ? (
                            <Button
                              type="button"
                              variant="ghost"
                              onClick={() => handleCancel(order)}
                              disabled={cancelMutation.isPending}
                              className="h-9 min-h-0 border border-danger/20 px-3 text-danger hover:bg-danger/10"
                            >
                              <Ban className="h-4 w-4" aria-hidden="true" />
                              Hủy
                            </Button>
                          ) : null}
                        </div>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}

type SummaryPillProps = {
  label: string;
  value: string;
};

function SummaryPill({ label, value }: SummaryPillProps) {
  return (
    <div className="rounded-lg border border-neutral-200 bg-white px-4 py-3 shadow-sm">
      <div className="flex items-center gap-2">
        <PackageCheck className="h-4 w-4 text-neutral-500" aria-hidden="true" />
        <span className="text-xs font-semibold text-neutral-600">{label}</span>
      </div>
      <p className="mt-1 text-sm font-bold text-secondary">{value}</p>
    </div>
  );
}
