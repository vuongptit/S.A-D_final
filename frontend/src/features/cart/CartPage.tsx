import { useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useNavigate } from "react-router-dom";
import { toast } from "react-toastify";
import {
  CreditCard,
  MapPin,
  PackageCheck,
  ShoppingBag,
  Trash2,
  WalletCards,
} from "lucide-react";
import {
  clearCart,
  decreaseCartItem,
  getCart,
  increaseCartItem,
  removeCartItem,
} from "./api";
import { CartItemRow } from "./components/CartItemRow";
import { Button, LinkButton } from "../../components/ui/Button";
import { formatCurrencyVND } from "../../lib/format";
import { getAddresses } from "../profile/addressApi";
import { checkout } from "../orders/api";
import type { PaymentMethod } from "../orders/types";
import { paymentMethodLabels } from "../orders/helpers";
import { createVNPayPayment } from "../payments/api";

export function CartPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [selectedAddressId, setSelectedAddressId] = useState<number | null>(
    null,
  );
  const [paymentMethod, setPaymentMethod] = useState<PaymentMethod>("COD");
  const [customerNote, setCustomerNote] = useState("");

  const cartQuery = useQuery({ queryKey: ["cart"], queryFn: getCart });
  const addressesQuery = useQuery({
    queryKey: ["addresses"],
    queryFn: getAddresses,
  });

  const updateMutation = useMutation({
    mutationFn: (action: () => Promise<unknown>) => action(),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["cart"] }),
    onError: (error: any) => {
      toast.error(error?.message || "Không thể cập nhật giỏ hàng");
    },
  });

  const addresses = addressesQuery.data ?? [];
  const selectedAddress = useMemo(() => {
    if (addresses.length === 0) {
      return null;
    }

    if (selectedAddressId === null) {
      return addresses.find((address) => address.is_default) ?? addresses[0];
    }

    return (
      addresses.find((address) => address.id === selectedAddressId) ??
      addresses[0]
    );
  }, [addresses, selectedAddressId]);

  const checkoutMutation = useMutation({
    mutationFn: async () => {
      if (!selectedAddress) {
        throw new Error("Vui lòng chọn địa chỉ giao hàng trước khi đặt hàng");
      }

      return checkout({
        note: JSON.stringify({
          payment_method: paymentMethod,
          address: {
            id: selectedAddress.id,
            receiver_name: selectedAddress.receiver_name,
            phone: selectedAddress.phone,
            house_number: selectedAddress.house_number,
            district: selectedAddress.district,
            province: selectedAddress.province,
          },
          customer_note: customerNote.trim() || undefined,
        }),
      });
    },
    onSuccess: (order) => {
      toast.success("Đơn hàng đã được tạo");
      queryClient.invalidateQueries({ queryKey: ["cart"] });
      queryClient.invalidateQueries({ queryKey: ["orders"] });

      if (paymentMethod === "VNPAY") {
        createVNPayPayment(order.id)
          .then((payment) => {
            if (!payment.payment_url) {
              throw new Error("Thiếu đường dẫn thanh toán VNPay");
            }
            window.location.assign(payment.payment_url);
          })
          .catch((error: any) => {
            toast.error(
              error?.message || "Không thể bắt đầu thanh toán VNPay",
            );
            navigate(`/orders/${order.id}`);
          });
        return;
      }

      navigate(`/orders/${order.id}`);
    },
    onError: (error: any) => {
      toast.error(error?.message || "Không thể tạo đơn hàng");
    },
  });

  if (cartQuery.isLoading) {
    return (
      <div className="h-72 animate-pulse rounded-lg border border-neutral-200 bg-white shadow-card" />
    );
  }

  if (cartQuery.isError || !cartQuery.data) {
    return (
      <div className="rounded-lg border border-danger/20 bg-danger/10 p-5 text-sm font-medium text-danger">
        Không thể tải giỏ hàng. Vui lòng thử lại.
      </div>
    );
  }

  const cart = cartQuery.data;
  const canCheckout =
    cart.items.length > 0 &&
    cart.items.every((item) => !item.product_unavailable && item.is_active) &&
    Boolean(selectedAddress);

  return (
    <section className="grid gap-6 lg:grid-cols-[1.3fr_0.7fr]">
      <div className="space-y-4">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <p className="text-sm font-semibold text-neutral-600">
              Quy trình thanh toán
            </p>
            <h1 className="mt-1 text-2xl font-bold text-secondary">
              Giỏ hàng của bạn
            </h1>
          </div>
          <span className="rounded-lg bg-white px-3 py-2 text-sm font-semibold text-neutral-700 shadow-sm">
            {cart.total_items} sản phẩm
          </span>
        </div>

        {cart.items.length === 0 ? (
          <div className="rounded-lg border border-dashed border-neutral-300 bg-white p-8 text-center">
            <ShoppingBag className="mx-auto h-12 w-12 text-neutral-400" />
            <h2 className="mt-3 text-lg font-semibold text-secondary">
              Giỏ hàng đang trống
            </h2>
            <p className="mt-2 text-sm text-neutral-600">
              Chọn thêm sản phẩm để bắt đầu đơn hàng mới.
            </p>
            <LinkButton to="/products" className="mt-5">
              Tiếp tục mua sắm
            </LinkButton>
          </div>
        ) : (
          cart.items.map((item) => (
            <CartItemRow
              key={item.id}
              item={item}
              onIncrease={() =>
                updateMutation.mutate(() => increaseCartItem(item.id))
              }
              onDecrease={() =>
                updateMutation.mutate(() => decreaseCartItem(item.id))
              }
              onRemove={() =>
                updateMutation.mutate(() => removeCartItem(item.id))
              }
            />
          ))
        )}
      </div>

      <aside className="space-y-5 rounded-lg border border-neutral-200 bg-white p-5 shadow-card lg:sticky lg:top-28 lg:self-start">
        <div>
          <h2 className="text-lg font-bold text-secondary">Tóm tắt đơn hàng</h2>
          <p className="mt-1 text-sm text-neutral-600">
            Kiểm tra địa chỉ và phương thức thanh toán.
          </p>
        </div>

        <div className="rounded-lg bg-neutral-50 p-4">
          <div className="flex items-center justify-between text-sm text-neutral-600">
            <span>Số lượng</span>
            <span>{cart.total_items} sản phẩm</span>
          </div>
          <div className="mt-3 flex items-center justify-between border-t border-neutral-200 pt-3">
            <span className="text-sm font-semibold text-secondary">
              Tổng cộng
            </span>
            <span className="text-2xl font-bold text-secondary">
              {formatCurrencyVND(cart.total)}
            </span>
          </div>
        </div>

        <div className="space-y-3 border-t border-neutral-200 pt-5">
          <div className="flex items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <MapPin className="h-4 w-4 text-secondary" />
              <p className="text-sm font-bold text-secondary">
                Địa chỉ giao hàng
              </p>
            </div>
            <Link
              to="/profile"
              className="text-xs font-semibold text-secondary underline-offset-4 hover:underline"
            >
              Quản lý
            </Link>
          </div>

          {addressesQuery.isLoading ? (
            <div className="rounded-lg bg-neutral-50 p-4 text-sm text-neutral-600">
              Đang tải địa chỉ...
            </div>
          ) : addresses.length === 0 ? (
            <div className="rounded-lg bg-warning/10 p-4 text-sm font-medium text-warning">
              Vui lòng thêm địa chỉ trong hồ sơ trước khi đặt hàng.
            </div>
          ) : (
            <div className="space-y-2">
              {addresses.map((address) => {
                const active = selectedAddress?.id === address.id;
                return (
                  <label
                    key={address.id}
                    className={`block cursor-pointer rounded-lg border p-4 transition ${
                      active
                        ? "border-secondary bg-neutral-50"
                        : "border-neutral-200 bg-white hover:bg-neutral-50"
                    }`}
                  >
                    <div className="flex items-start gap-3">
                      <input
                        type="radio"
                        name="address"
                        className="mt-1 accent-secondary"
                        checked={active}
                        onChange={() => setSelectedAddressId(address.id)}
                      />
                      <div className="min-w-0">
                        <p className="text-sm font-bold text-secondary">
                          {address.receiver_name}
                          {address.is_default ? (
                            <span className="ml-2 rounded bg-primary px-2 py-0.5 text-[11px] font-bold text-secondary">
                              Mặc định
                            </span>
                          ) : null}
                        </p>
                        <p className="mt-1 text-xs text-neutral-600">
                          {address.phone}
                        </p>
                        <p className="mt-1 text-sm leading-6 text-neutral-700">
                          {address.house_number}, {address.district},{" "}
                          {address.province}
                        </p>
                      </div>
                    </div>
                  </label>
                );
              })}
            </div>
          )}
        </div>

        <div className="space-y-3 border-t border-neutral-200 pt-5">
          <div className="flex items-center gap-2">
            <CreditCard className="h-4 w-4 text-secondary" />
            <p className="text-sm font-bold text-secondary">
              Phương thức thanh toán
            </p>
          </div>
          <div className="grid grid-cols-2 gap-2">
            {(["COD", "VNPAY"] as PaymentMethod[]).map((method) => {
              const active = paymentMethod === method;
              return (
                <button
                  key={method}
                  type="button"
                  onClick={() => setPaymentMethod(method)}
                  className={`flex items-center justify-center gap-2 rounded-lg border px-3 py-2 text-sm font-bold transition focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-secondary ${
                    active
                      ? "border-secondary bg-secondary text-white"
                      : "border-neutral-200 bg-white text-secondary hover:bg-neutral-50"
                  }`}
                >
                  <WalletCards className="h-4 w-4" aria-hidden="true" />
                  {paymentMethodLabels[method]}
                </button>
              );
            })}
          </div>
        </div>

        <label className="grid gap-2 border-t border-neutral-200 pt-5 text-sm font-bold text-secondary">
          Ghi chú đơn hàng
          <textarea
            rows={3}
            value={customerNote}
            onChange={(event) => setCustomerNote(event.target.value)}
            placeholder="Ví dụ: giao trong giờ hành chính"
            className="resize-none rounded-lg border border-neutral-200 bg-white px-4 py-3 text-sm font-normal text-secondary shadow-sm transition placeholder:text-neutral-500 focus:border-secondary focus:outline-none focus:ring-2 focus:ring-primary/40"
          />
        </label>

        <Button
          onClick={() => checkoutMutation.mutate()}
          disabled={!canCheckout || checkoutMutation.isPending}
          className="w-full"
        >
          <PackageCheck className="h-4 w-4" />
          {checkoutMutation.isPending ? "Đang tạo đơn hàng..." : "Đặt hàng"}
        </Button>

        <Button
          type="button"
          variant="ghost"
          onClick={() => updateMutation.mutate(() => clearCart())}
          disabled={cart.items.length === 0}
          className="w-full border border-neutral-200 text-danger hover:bg-danger/10"
        >
          <Trash2 className="h-4 w-4" aria-hidden="true" />
          Xóa giỏ hàng
        </Button>
      </aside>
    </section>
  );
}
