import { NavLink, Outlet } from "react-router-dom";
import { BarChart3, Boxes, ClipboardList, ShieldCheck } from "lucide-react";
import { cn } from "../../lib/cn";

const navItems = [
  { to: "/admin", label: "Tổng quan", icon: BarChart3, end: true },
  { to: "/admin/products", label: "Sản phẩm", icon: Boxes },
  { to: "/admin/orders", label: "Đơn hàng", icon: ClipboardList },
];

export function AdminLayout() {
  return (
    <div className="grid gap-6 lg:grid-cols-[260px_1fr]">
      <aside className="lg:sticky lg:top-28 lg:self-start">
        <div className="rounded-lg border border-neutral-200 bg-white p-3 shadow-card">
          <div className="mb-3 flex items-center gap-3 border-b border-neutral-200 px-3 pb-3">
            <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-secondary text-primary">
              <ShieldCheck className="h-5 w-5" aria-hidden="true" />
            </span>
            <div>
              <p className="text-sm font-bold text-secondary">Quản trị</p>
              <p className="text-xs text-neutral-600">PtitBook Admin</p>
            </div>
          </div>
          <nav className="grid gap-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.end}
                  className={({ isActive }) =>
                    cn(
                      "flex items-center gap-3 rounded-lg px-3 py-3 text-sm font-semibold text-neutral-700 transition hover:bg-neutral-100 hover:text-secondary",
                      isActive && "bg-secondary text-white hover:bg-secondary hover:text-white",
                    )
                  }
                >
                  <Icon className="h-4 w-4" aria-hidden="true" />
                  {item.label}
                </NavLink>
              );
            })}
          </nav>
        </div>
      </aside>

      <div className="min-w-0">
        <Outlet />
      </div>
    </div>
  );
}
