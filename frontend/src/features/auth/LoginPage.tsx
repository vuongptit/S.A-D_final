import { useEffect, useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { useLocation, useNavigate } from "react-router-dom";
import { toast } from "react-toastify";
import { Lock, LogIn, Mail, ShieldCheck, ShoppingBag } from "lucide-react";
import { login } from "./api";
import { useAuthStore } from "./store";
import { Button, LinkButton } from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";

export function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login: saveAuth, accessToken } = useAuthStore();
  const [form, setForm] = useState({ email: "", password: "" });
  const registered =
    (location.state as { registered?: boolean } | undefined)?.registered ??
    false;

  const mutation = useMutation({
    mutationFn: login,
    onSuccess: (data) => {
      saveAuth(data);
      toast.success("Đăng nhập thành công");
      const redirectTo =
        (location.state as { from?: string } | undefined)?.from ?? "/products";
      navigate(redirectTo, { replace: true });
    },
    onError: (error: any) => {
      toast.error(error?.message || "Đăng nhập thất bại");
    },
  });

  useEffect(() => {
    if (accessToken) {
      navigate("/products", { replace: true });
    }
  }, [accessToken, navigate]);

  return (
    <div className="mx-auto grid w-full max-w-5xl overflow-hidden rounded-lg border border-neutral-200 bg-white shadow-card lg:grid-cols-[1.05fr_0.95fr]">
      <section className="p-6 sm:p-8">
        <div className="inline-flex h-11 w-11 items-center justify-center rounded-lg bg-secondary text-primary">
          <LogIn className="h-5 w-5" aria-hidden="true" />
        </div>
        <h1 className="mt-5 text-2xl font-bold text-secondary">
          Đăng nhập tài khoản
        </h1>
        <p className="mt-2 text-sm leading-6 text-neutral-600">
          Truy cập giỏ hàng, đơn hàng và thông tin giao nhận của bạn.
        </p>

        <form
          className="mt-6 grid gap-4"
          onSubmit={(event) => {
            event.preventDefault();
            mutation.mutate(form);
          }}
        >
          <label className="grid gap-2 text-sm font-semibold text-secondary">
            Email
            <div className="relative">
              <Mail className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-neutral-500" />
              <Input
                type="email"
                required
                placeholder="email@example.com"
                value={form.email}
                onChange={(event) =>
                  setForm((prev) => ({ ...prev, email: event.target.value }))
                }
                className="pl-10"
              />
            </div>
          </label>

          <label className="grid gap-2 text-sm font-semibold text-secondary">
            Mật khẩu
            <div className="relative">
              <Lock className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-neutral-500" />
              <Input
                type="password"
                required
                placeholder="Nhập mật khẩu"
                value={form.password}
                onChange={(event) =>
                  setForm((prev) => ({
                    ...prev,
                    password: event.target.value,
                  }))
                }
                className="pl-10"
              />
            </div>
          </label>

          {registered ? (
            <p className="rounded-lg bg-success/10 px-4 py-3 text-sm font-medium text-success">
              Tài khoản đã được tạo. Vui lòng đăng nhập để tiếp tục.
            </p>
          ) : null}
          {mutation.isError ? (
            <p className="rounded-lg bg-danger/10 px-4 py-3 text-sm font-medium text-danger">
              Đăng nhập thất bại. Vui lòng kiểm tra lại email và mật khẩu.
            </p>
          ) : null}

          <Button type="submit" disabled={mutation.isPending} className="w-full">
            {mutation.isPending ? "Đang đăng nhập..." : "Đăng nhập"}
          </Button>

          <div className="flex flex-wrap items-center justify-center gap-2 text-sm text-neutral-600">
            <span>Chưa có tài khoản?</span>
            <LinkButton to="/register" variant="ghost">
              Tạo tài khoản mới
            </LinkButton>
          </div>
        </form>
      </section>

      <aside className="bg-secondary p-6 text-white sm:p-8">
        <div className="flex h-full flex-col justify-between gap-8">
          <div>
            <div className="inline-flex items-center gap-2 rounded bg-white/10 px-3 py-1 text-xs font-semibold text-primary">
              <ShoppingBag className="h-4 w-4" aria-hidden="true" />
              PtitBook
            </div>
            <h2 className="mt-5 text-3xl font-bold leading-tight">
              Mua sắm nhanh hơn với tài khoản của bạn.
            </h2>
            <p className="mt-4 text-sm leading-6 text-neutral-200">
              Theo dõi đơn hàng, lưu địa chỉ giao nhận và thanh toán thuận tiện
              trong một quy trình thống nhất.
            </p>
          </div>
          <div className="rounded-lg border border-white/10 bg-white/10 p-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-primary">
              <ShieldCheck className="h-4 w-4" aria-hidden="true" />
              Tài khoản dùng thử
            </div>
            <p className="mt-3 font-mono text-sm">admin@example.com</p>
            <p className="mt-1 font-mono text-sm">Admin@123456</p>
          </div>
        </div>
      </aside>
    </div>
  );
}
