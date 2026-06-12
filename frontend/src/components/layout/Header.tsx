import { Link, NavLink, useNavigate } from "react-router-dom";
import {
  LogIn,
  LogOut,
  PackageCheck,
  ShieldCheck,
  ShoppingBag,
  ShoppingCart,
  Store,
  UserPlus,
} from "lucide-react";
import { useAuthStore } from "../../features/auth/store";
import { Button, LinkButton } from "../ui/Button";
import { HeaderUserProfile } from "./HeaderUserProfile";
import { cn } from "../../lib/cn";

const navLinkClass =
  "inline-flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-semibold text-neutral-700 transition hover:bg-neutral-100 hover:text-secondary";

export function Header() {
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <header className="sticky top-0 z-40 border-b border-neutral-200 bg-white/95 shadow-sm backdrop-blur">
      <div className="mx-auto flex w-full max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-3 sm:px-6">
        <Link to="/products" className="flex items-center gap-2">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-secondary text-primary shadow-soft">
            <Store className="h-5 w-5" aria-hidden="true" />
          </div>
          <div>
            <p className="text-lg font-semibold text-secondary">PtitBook</p>
            <p className="text-xs font-medium text-neutral-600">
              Nhà sách trực tuyến
            </p>
          </div>
        </Link>

        <nav className="order-last flex w-full items-center gap-2 overflow-x-auto rounded-lg bg-neutral-50 p-1 md:order-none md:w-auto md:bg-transparent md:p-0">
          <NavLink
            to="/products"
            className={({ isActive }) =>
              cn(
                navLinkClass,
                isActive && "bg-white text-secondary shadow-sm md:bg-neutral-100",
              )
            }
          >
            <ShoppingBag className="h-4 w-4" aria-hidden="true" />
            Sản phẩm
          </NavLink>
          <NavLink
            to="/cart"
            className={({ isActive }) =>
              cn(
                navLinkClass,
                isActive && "bg-white text-secondary shadow-sm md:bg-neutral-100",
              )
            }
          >
            <ShoppingCart className="h-4 w-4" aria-hidden="true" />
            Giỏ hàng
          </NavLink>
          <NavLink
            to="/orders"
            className={({ isActive }) =>
              cn(
                navLinkClass,
                isActive && "bg-white text-secondary shadow-sm md:bg-neutral-100",
              )
            }
          >
            <PackageCheck className="h-4 w-4" aria-hidden="true" />
            Đơn hàng
          </NavLink>
          {user && ["ADMIN", "STAFF"].includes(user.role) ? (
            <NavLink
              to="/admin"
              className={({ isActive }) =>
                cn(
                  navLinkClass,
                  isActive && "bg-white text-secondary shadow-sm md:bg-neutral-100",
                )
              }
            >
              <ShieldCheck className="h-4 w-4" aria-hidden="true" />
              Quản trị
            </NavLink>
          ) : null}
        </nav>

        <div className="flex items-center gap-3">
          {user ? (
            <div className="flex items-center gap-3">
              <HeaderUserProfile user={user} />
              <Button variant="ghost" onClick={handleLogout}>
                <LogOut className="h-4 w-4" aria-hidden="true" />
                Đăng xuất
              </Button>
            </div>
          ) : (
            <div className="flex items-center gap-2">
              <LinkButton to="/login" variant="ghost">
                <LogIn className="h-4 w-4" aria-hidden="true" />
                Đăng nhập
              </LinkButton>
              <LinkButton to="/register">
                <UserPlus className="h-4 w-4" aria-hidden="true" />
                Đăng ký
              </LinkButton>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
