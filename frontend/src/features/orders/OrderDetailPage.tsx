import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  CreditCard,
  Loader2,
  MapPin,
  PackageCheck,
  Truck,
} from "lucide-react";
import { toast } from "react-toastify";
import { getOrder } from "./api";
import {
  formatOrderDate,
  orderStatusLabels,
  parseCheckoutNote,
  paymentMethodLabels,
  statusStyles,
} from "./helpers";
import { formatCurrencyVND } from "../../lib/format";
import { createVNPayPayment, getPayments } from "../payments/api";
import { paymentStatusLabels, paymentStatusStyles } from "../payments/helpers";
import { getShipments } from "../shipping/api";
import { shippingStatusLabels, shippingStatusStyles } from "../shipping/helpers";
import { Button } from "../../components/ui/Button";

export function OrderDetailPage() {
  const { id } = useParams();
  const queryClient = useQueryClient();
  const orderQuery = useQuery({
    queryKey: ["order", id],
    queryFn: () => getOrder(id ?? ""),
    enabled: Boolean(id),
  });
  const paymentsQuery = useQuery({
    queryKey: ["payments", id],
    queryFn: () => getPayments({ order_id: id ?? "" }),
    enabled: Boolean(id),
  });
  const shipmentsQuery = useQuery({
    queryKey: ["shipments", id],
    queryFn: () => getShipments({ order_id: id ?? "" }),
    enabled: Boolean(id),
  });

  const payMutation = useMutation({
    mutationFn: (orderId: number) => createVNPayPayment(orderId),
    onSuccess: (payment) => {
      queryClient.invalidateQueries({ queryKey: ["payments", id] });
      if (!payment.payment_url) {
        toast.error("Thiếu đường dẫn thanh toán VNPay");
        return;
      }
      window.location.assign(payment.payment_url);
    },
    onError: (error: any) => {
      toast.error(error?.message || "Không thể bắt đầu thanh toán VNPay");
    },
  });

  if (orderQuery.isLoading) {
    return (
      <div className="h-72 animate-pulse rounded-lg border border-neutral-200 bg-white shadow-card" />
    );
  }

  if (orderQuery.isError || !orderQuery.data) {
    return (
      <div className="rounded-lg border border-danger/20 bg-danger/10 p-5 text-sm font-medium text-danger">
        Không tìm thấy đơn hàng.
      </div>
    );
  }

  const order = orderQuery.data;
  const checkoutNote = parseCheckoutNote(order.note);
  const address = checkoutNote?.address;
  const latestPayment = paymentsQuery.data?.[0];
  const shipment = shipmentsQuery.data?.[0];
  const canPayWithVNPay =
    checkoutNote?.payment_method === "VNPAY" &&
    order.status === "PENDING" &&
    latestPayment?.status !== "SUCCESS";

  return (
    <section className="space-y-6">
      <Link
        to="/orders"
        className="inline-flex items-center gap-2 rounded-lg px-2 py-1 text-sm font-semibold text-neutral-700 transition hover:bg-neutral-100 hover:text-secondary"
      >
        <ArrowLeft className="h-4 w-4" aria-hidden="true" />
        Quay lại đơn hàng
      </Link>

      <div className="grid gap-6 lg:grid-cols-[1.25fr_0.75fr]">
        <div className="space-y-4">
          <div className="rounded-lg border border-neutral-200 bg-white p-6 shadow-card">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p className="text-sm font-semibold text-neutral-600">
                  Chi tiết đơn hàng
                </p>
                <h1 className="mt-1 text-2xl font-bold text-secondary">
                  Đơn hàng #{order.id}
                </h1>
                <p className="mt-1 text-sm text-neutral-600">
                  Tạo lúc {formatOrderDate(order.created_at)}
                </p>
              </div>
              <span
                className={`rounded px-3 py-1 text-xs font-bold ${statusStyles[order.status]}`}
              >
                {orderStatusLabels[order.status]}
              </span>
            </div>
          </div>

          <div className="space-y-3">
            {order.items.map((item) => (
              <div
                key={item.id}
                className="grid gap-4 rounded-lg border border-neutral-200 bg-white p-4 shadow-card sm:grid-cols-[96px_1fr]"
              >
                <div className="h-24 overflow-hidden rounded-lg bg-neutral-100">
                  {item.product_image ? (
                    <img
                      src={item.product_image}
                      alt={item.product_name}
                      className="h-full w-full object-cover"
                    />
                  ) : null}
                </div>
                <div className="flex flex-col justify-between gap-3">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <p className="text-sm font-bold text-secondary">
                        {item.product_name}
                      </p>
                      <p className="mt-1 text-xs text-neutral-600">
                        Mã sản phẩm: #{item.product_id}
                      </p>
                    </div>
                    <p className="text-sm font-bold text-secondary">
                      {formatCurrencyVND(item.subtotal)}
                    </p>
                  </div>
                  <div className="flex flex-wrap items-center justify-between gap-2 text-sm text-neutral-600">
                    <span>{formatCurrencyVND(item.price)}</span>
                    <span>Số lượng {item.quantity}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <aside className="space-y-5 rounded-lg border border-neutral-200 bg-white p-5 shadow-card lg:sticky lg:top-28 lg:self-start">
          <div className="rounded-lg bg-neutral-50 p-4">
            <p className="text-sm text-neutral-600">Tổng thanh toán</p>
            <p className="mt-1 text-2xl font-bold text-secondary">
              {formatCurrencyVND(order.total_amount)}
            </p>
            <p className="mt-1 text-xs text-neutral-600">
              {order.total_items} sản phẩm
            </p>
          </div>

          <div className="space-y-3 border-t border-neutral-200 pt-5">
            <div className="flex items-center gap-2">
              <MapPin className="h-4 w-4 text-secondary" />
              <p className="text-sm font-bold text-secondary">Giao hàng</p>
            </div>
            {address ? (
              <div className="rounded-lg bg-neutral-50 p-4 text-sm">
                <p className="font-bold text-secondary">
                  {address.receiver_name}
                </p>
                <p className="mt-1 text-neutral-600">{address.phone}</p>
                <p className="mt-2 leading-6 text-neutral-700">
                  {address.house_number}, {address.district},{" "}
                  {address.province}
                </p>
              </div>
            ) : (
              <p className="text-sm text-neutral-600">
                Chưa có địa chỉ giao hàng.
              </p>
            )}
          </div>

          <div className="space-y-3 border-t border-neutral-200 pt-5">
            <div className="flex items-center gap-2">
              <CreditCard className="h-4 w-4 text-secondary" />
              <p className="text-sm font-bold text-secondary">Thanh toán</p>
            </div>
            <div className="rounded-lg bg-neutral-50 p-4 text-sm font-semibold text-secondary">
              {checkoutNote?.payment_method
                ? paymentMethodLabels[checkoutNote.payment_method]
                : "Chưa có thông tin thanh toán"}
            </div>
            {paymentsQuery.isLoading ? (
              <div className="flex items-center gap-2 rounded-lg bg-neutral-50 p-4 text-sm text-neutral-600">
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                Đang tải trạng thái thanh toán
              </div>
            ) : latestPayment ? (
              <div className="rounded-lg bg-neutral-50 p-4 text-sm">
                <div className="flex items-center justify-between gap-3">
                  <span className="font-medium text-neutral-600">
                    Giao dịch #{latestPayment.id}
                  </span>
                  <span
                    className={`rounded px-3 py-1 text-xs font-bold ${paymentStatusStyles[latestPayment.status]}`}
                  >
                    {paymentStatusLabels[latestPayment.status]}
                  </span>
                </div>
                {latestPayment.vnp_transaction_no ? (
                  <p className="mt-2 text-xs text-neutral-600">
                    Mã VNPay: {latestPayment.vnp_transaction_no}
                  </p>
                ) : null}
              </div>
            ) : checkoutNote?.payment_method === "VNPAY" ? (
              <p className="rounded-lg bg-warning/10 p-4 text-sm font-medium text-warning">
                Thanh toán VNPay chưa được bắt đầu.
              </p>
            ) : null}

            {canPayWithVNPay ? (
              <Button
                type="button"
                onClick={() => payMutation.mutate(order.id)}
                disabled={payMutation.isPending}
                className="w-full"
              >
                {payMutation.isPending ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <CreditCard className="h-4 w-4" />
                )}
                Thanh toán VNPay
              </Button>
            ) : null}
          </div>

          <div className="space-y-3 border-t border-neutral-200 pt-5">
            <div className="flex items-center gap-2">
              <Truck className="h-4 w-4 text-secondary" />
              <p className="text-sm font-bold text-secondary">Vận chuyển</p>
            </div>
            {shipmentsQuery.isLoading ? (
              <div className="flex items-center gap-2 rounded-lg bg-neutral-50 p-4 text-sm text-neutral-600">
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                Đang tải vận chuyển
              </div>
            ) : shipment ? (
              <div className="rounded-lg bg-neutral-50 p-4 text-sm">
                <div className="flex items-center justify-between gap-3">
                  <span className="font-medium text-neutral-600">
                    Vận đơn #{shipment.id}
                  </span>
                  <span
                    className={`rounded px-3 py-1 text-xs font-bold ${shippingStatusStyles[shipment.status]}`}
                  >
                    {shippingStatusLabels[shipment.status]}
                  </span>
                </div>
                <p className="mt-2 leading-6 text-neutral-700">
                  {shipment.house_number}, {shipment.ward}, {shipment.province}
                </p>
                {shipment.tracking_code ? (
                  <p className="mt-2 text-xs text-neutral-600">
                    Mã vận đơn: {shipment.tracking_code}
                  </p>
                ) : null}
              </div>
            ) : (
              <p className="rounded-lg bg-neutral-50 p-4 text-sm text-neutral-600">
                Chưa tạo thông tin vận chuyển.
              </p>
            )}
          </div>

          {checkoutNote?.customer_note ? (
            <div className="space-y-3 border-t border-neutral-200 pt-5">
              <div className="flex items-center gap-2">
                <PackageCheck className="h-4 w-4 text-secondary" />
                <p className="text-sm font-bold text-secondary">
                  Ghi chú khách hàng
                </p>
              </div>
              <p className="rounded-lg bg-neutral-50 p-4 text-sm leading-6 text-neutral-700">
                {checkoutNote.customer_note}
              </p>
            </div>
          ) : null}
        </aside>
      </div>
    </section>
  );
}
