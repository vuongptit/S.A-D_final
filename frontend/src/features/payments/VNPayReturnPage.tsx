import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useLocation } from "react-router-dom";
import { CheckCircle2, Loader2, ReceiptText, XCircle } from "lucide-react";
import { handleVNPayReturn } from "./api";
import { paymentStatusLabels, paymentStatusStyles } from "./helpers";
import { LinkButton } from "../../components/ui/Button";

export function VNPayReturnPage() {
  const location = useLocation();
  const queryClient = useQueryClient();

  const returnQuery = useQuery({
    queryKey: ["vnpay-return", location.search],
    queryFn: async () => {
      const result = await handleVNPayReturn(location.search);
      if (result.order_id) {
        queryClient.invalidateQueries({ queryKey: ["orders"] });
        queryClient.invalidateQueries({
          queryKey: ["order", String(result.order_id)],
        });
        queryClient.invalidateQueries({
          queryKey: ["payments", result.order_id],
        });
        queryClient.invalidateQueries({
          queryKey: ["shipments", result.order_id],
        });
      }
      return result;
    },
    enabled: location.search.length > 0,
    retry: false,
  });

  if (!location.search) {
    return (
      <section className="rounded-lg border border-neutral-200 bg-white p-8 text-center shadow-card">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-lg bg-warning/10 text-warning">
          <ReceiptText className="h-6 w-6" aria-hidden="true" />
        </div>
        <h1 className="mt-4 text-xl font-bold text-secondary">
          Thiếu phản hồi thanh toán
        </h1>
        <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-neutral-600">
          VNPay chưa trả dữ liệu thanh toán cho yêu cầu này.
        </p>
        <LinkButton to="/orders" className="mt-5">
          Xem đơn hàng
        </LinkButton>
      </section>
    );
  }

  if (returnQuery.isLoading) {
    return (
      <section className="rounded-lg border border-neutral-200 bg-white p-8 text-center shadow-card">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-lg bg-neutral-100 text-secondary">
          <Loader2 className="h-6 w-6 animate-spin" aria-hidden="true" />
        </div>
        <h1 className="mt-4 text-xl font-bold text-secondary">
          Đang xác minh thanh toán
        </h1>
        <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-neutral-600">
          Vui lòng chờ trong khi hệ thống kiểm tra phản hồi từ VNPay.
        </p>
      </section>
    );
  }

  if (returnQuery.isError || !returnQuery.data) {
    return (
      <section className="rounded-lg border border-danger/20 bg-danger/10 p-8 text-center shadow-card">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-lg bg-white text-danger">
          <XCircle className="h-6 w-6" aria-hidden="true" />
        </div>
        <h1 className="mt-4 text-xl font-bold text-secondary">
          Không thể xác minh thanh toán
        </h1>
        <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-neutral-600">
          Vui lòng kiểm tra trạng thái đơn hàng trước khi thử thanh toán lại.
        </p>
        <LinkButton to="/orders" className="mt-5">
          Xem đơn hàng
        </LinkButton>
      </section>
    );
  }

  const result = returnQuery.data;
  const success = result.success;
  const status = result.payment_status;

  return (
    <section className="rounded-lg border border-neutral-200 bg-white p-8 text-center shadow-card">
      <div
        className={`mx-auto flex h-12 w-12 items-center justify-center rounded-lg ${
          success ? "bg-success/10 text-success" : "bg-danger/10 text-danger"
        }`}
      >
        {success ? (
          <CheckCircle2 className="h-6 w-6" aria-hidden="true" />
        ) : (
          <XCircle className="h-6 w-6" aria-hidden="true" />
        )}
      </div>
      <h1 className="mt-4 text-xl font-bold text-secondary">
        {success ? "Thanh toán thành công" : "Thanh toán chưa hoàn tất"}
      </h1>
      <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-neutral-600">
        {success
          ? "Đơn hàng đã được cập nhật sau khi VNPay xác nhận giao dịch."
          : result.message || "Giao dịch chưa hoàn tất thành công."}
      </p>

      {status ? (
        <span
          className={`mx-auto mt-5 inline-flex rounded px-3 py-1 text-xs font-bold ${paymentStatusStyles[status]}`}
        >
          {paymentStatusLabels[status]}
        </span>
      ) : null}

      <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
        {result.order_id ? (
          <LinkButton to={`/orders/${result.order_id}`}>
            Xem chi tiết đơn hàng
          </LinkButton>
        ) : null}
        <Link
          to="/orders"
          className="inline-flex min-h-10 items-center justify-center rounded-lg px-4 py-2 text-sm font-semibold text-secondary hover:bg-neutral-100"
        >
          Tất cả đơn hàng
        </Link>
      </div>
    </section>
  );
}
