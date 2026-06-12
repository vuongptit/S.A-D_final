import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { toast } from "react-toastify";
import { Lock, Mail, Phone, ShieldCheck, User, UserPlus } from "lucide-react";
import { register } from "./api";
import { Button, LinkButton } from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";

export function RegisterPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    password: "",
    phone: "",
  });

  const mutation = useMutation({
    mutationFn: register,
    onSuccess: () => {
      toast.success("Tạo tài khoản thành công");
      navigate("/login", { replace: true, state: { registered: true } });
    },
    onError: (error: any) => {
      const data = error?.response?.data;
      if (data) {
        const fieldMessages: Record<string, string> = {
          email:
            "Email này đã được đăng ký. Vui lòng dùng email khác hoặc đăng nhập.",
          password: "Mật khẩu không hợp lệ. Vui lòng dùng ít nhất 6 ký tự.",
          full_name: "Vui lòng nhập họ và tên đầy đủ.",
          phone: "Vui lòng nhập số điện thoại hợp lệ.",
        };
        const messages = Object.entries(data).map(([field, errors]) => {
          const errorMsg = Array.isArray(errors) ? errors[0] : String(errors);
          return fieldMessages[field] || errorMsg;
        });
        toast.error(
          messages[0] ||
            "Đăng ký thất bại. Vui lòng kiểm tra thông tin.",
        );
      } else {
        toast.error(error?.message || "Đăng ký thất bại. Vui lòng thử lại.");
      }
    },
  });

  return (
    <div className="mx-auto grid w-full max-w-5xl overflow-hidden rounded-lg border border-neutral-200 bg-white shadow-card lg:grid-cols-[1.05fr_0.95fr]">
      <section className="p-6 sm:p-8">
        <div className="inline-flex h-11 w-11 items-center justify-center rounded-lg bg-secondary text-primary">
          <UserPlus className="h-5 w-5" aria-hidden="true" />
        </div>
        <h1 className="mt-5 text-2xl font-bold text-secondary">
          Tạo tài khoản mới
        </h1>
        <p className="mt-2 text-sm leading-6 text-neutral-600">
          Lưu thông tin giao nhận và quản lý đơn hàng thuận tiện hơn.
        </p>

        <form
          className="mt-6 grid gap-4"
          onSubmit={(event) => {
            event.preventDefault();
            mutation.mutate({
              full_name: form.full_name,
              email: form.email,
              password: form.password,
              phone: form.phone || null,
            });
          }}
        >
          <label className="grid gap-2 text-sm font-semibold text-secondary">
            Họ và tên
            <div className="relative">
              <User className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-neutral-500" />
              <Input
                required
                placeholder="Nguyễn Văn A"
                value={form.full_name}
                onChange={(event) =>
                  setForm((prev) => ({
                    ...prev,
                    full_name: event.target.value,
                  }))
                }
                className="pl-10"
              />
            </div>
          </label>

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
                placeholder="Tạo mật khẩu"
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

          <label className="grid gap-2 text-sm font-semibold text-secondary">
            Số điện thoại
            <div className="relative">
              <Phone className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-neutral-500" />
              <Input
                placeholder="0900 123 456"
                value={form.phone}
                onChange={(event) =>
                  setForm((prev) => ({ ...prev, phone: event.target.value }))
                }
                className="pl-10"
              />
            </div>
          </label>

          {mutation.isError ? (
            <p className="rounded-lg bg-danger/10 px-4 py-3 text-sm font-medium text-danger">
              Đăng ký thất bại. Vui lòng kiểm tra thông tin và thử lại.
            </p>
          ) : null}

          <Button type="submit" disabled={mutation.isPending} className="w-full">
            {mutation.isPending ? "Đang tạo tài khoản..." : "Tạo tài khoản"}
          </Button>

          <div className="flex flex-wrap items-center justify-center gap-2 text-sm text-neutral-600">
            <span>Đã có tài khoản?</span>
            <LinkButton to="/login" variant="ghost">
              Đăng nhập
            </LinkButton>
          </div>
        </form>
      </section>

      <aside className="bg-secondary p-6 text-white sm:p-8">
        <div className="flex h-full flex-col justify-between gap-8">
          <div>
            <div className="inline-flex items-center gap-2 rounded bg-white/10 px-3 py-1 text-xs font-semibold text-primary">
              <ShieldCheck className="h-4 w-4" aria-hidden="true" />
              Bảo mật tài khoản
            </div>
            <h2 className="mt-5 text-3xl font-bold leading-tight">
              Một tài khoản cho toàn bộ trải nghiệm mua sắm.
            </h2>
            <p className="mt-4 text-sm leading-6 text-neutral-200">
              Thông tin cá nhân, địa chỉ giao hàng và lịch sử mua sắm được quản
              lý tập trung để bạn đặt hàng nhanh hơn.
            </p>
          </div>
          <div className="rounded-lg border border-white/10 bg-white/10 p-4 text-sm leading-6 text-neutral-200">
            Hãy dùng email thật để nhận thông tin đơn hàng và cập nhật thanh toán.
          </div>
        </div>
      </aside>
    </div>
  );
}
