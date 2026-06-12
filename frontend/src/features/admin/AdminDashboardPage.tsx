import { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { Boxes, ClipboardList, PackageSearch, Wallet } from "lucide-react";
import { getProducts } from "../products/api";
import { getOrders } from "../orders/api";
import { formatCurrencyVND } from "../../lib/format";
import {
  formatOrderDate,
  orderStatusLabels,
  statusStyles,
} from "../orders/helpers";

export function AdminDashboardPage() {
  const productsQuery = useQuery({
    queryKey: ["admin-products-summary"],
    queryFn: () => getProducts({ include_inactive: true, page_size: 100 }),
  });
  const ordersQuery = useQuery({
    queryKey: ["admin-orders-summary"],
    queryFn: () => getOrders(),
  });

  const products = productsQuery.data?.results ?? [];
  const orders = ordersQuery.data ?? [];

  const stats = useMemo(() => {
    const revenue = orders.reduce(
      (sum, order) => sum + Number(order.total_amount || 0),
      0,
    );
    return {
      revenue,
      orderCount: orders.length,
      productCount: products.length,
      lowStock: products.filter((product) => product.stock <= 5).length,
    };
  }, [orders, products]);

  const recentOrders = orders.slice(0, 5);
  const lowStockProducts = products
    .filter((product) => product.stock <= 5)
    .slice(0, 5);

  return (
    <section className="space-y-6">
      <div>
        <p className="text-sm font-semibold text-neutral-600">
          Trung tâm vận hành
        </p>
        <h1 className="mt-1 text-2xl font-bold text-secondary">
          Tổng quan cửa hàng
        </h1>
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <StatCard
          icon={Wallet}
          label="Doanh thu"
          value={formatCurrencyVND(stats.revenue)}
        />
        <StatCard
          icon={ClipboardList}
          label="Đơn hàng"
          value={String(stats.orderCount)}
        />
        <StatCard
          icon={Boxes}
          label="Sản phẩm"
          value={String(stats.productCount)}
        />
        <StatCard
          icon={PackageSearch}
          label="Sắp hết hàng"
          value={String(stats.lowStock)}
        />
      </div>

      <div className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
        <div className="rounded-lg border border-neutral-200 bg-white shadow-card">
          <div className="border-b border-neutral-200 p-5">
            <h2 className="text-lg font-bold text-secondary">Đơn mới</h2>
          </div>
          <div className="divide-y divide-neutral-200">
            {recentOrders.length === 0 ? (
              <p className="p-5 text-sm text-neutral-600">Chưa có đơn hàng.</p>
            ) : (
              recentOrders.map((order) => (
                <div
                  key={order.id}
                  className="flex flex-wrap items-center justify-between gap-3 p-5"
                >
                  <div>
                    <p className="text-sm font-bold text-secondary">
                      Đơn hàng #{order.id}
                    </p>
                    <p className="mt-1 text-xs text-neutral-600">
                      {formatOrderDate(order.created_at)}
                    </p>
                  </div>
                  <div className="flex items-center gap-3">
                    <span
                      className={`rounded px-3 py-1 text-xs font-bold ${statusStyles[order.status]}`}
                    >
                      {orderStatusLabels[order.status]}
                    </span>
                    <p className="text-sm font-bold text-secondary">
                      {formatCurrencyVND(order.total_amount)}
                    </p>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="rounded-lg border border-neutral-200 bg-white shadow-card">
          <div className="border-b border-neutral-200 p-5">
            <h2 className="text-lg font-bold text-secondary">Tồn kho thấp</h2>
          </div>
          <div className="divide-y divide-neutral-200">
            {lowStockProducts.length === 0 ? (
              <p className="p-5 text-sm text-neutral-600">
                Không có sản phẩm tồn kho thấp.
              </p>
            ) : (
              lowStockProducts.map((product) => (
                <div
                  key={product.id}
                  className="flex items-center justify-between gap-3 p-5"
                >
                  <div className="min-w-0">
                    <p className="line-clamp-1 text-sm font-bold text-secondary">
                      {product.name}
                    </p>
                    <p className="mt-1 text-xs text-neutral-600">
                      {product.category.name}
                    </p>
                  </div>
                  <span className="rounded bg-warning/10 px-3 py-1 text-xs font-bold text-warning">
                    Còn {product.stock}
                  </span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </section>
  );
}

type StatCardProps = {
  icon: typeof Wallet;
  label: string;
  value: string;
};

function StatCard({ icon: Icon, label, value }: StatCardProps) {
  return (
    <div className="rounded-lg border border-neutral-200 bg-white p-5 shadow-card">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-sm font-semibold text-neutral-600">{label}</p>
          <p className="mt-2 text-2xl font-bold text-secondary">{value}</p>
        </div>
        <span className="flex h-11 w-11 items-center justify-center rounded-lg bg-primary text-secondary">
          <Icon className="h-5 w-5" aria-hidden="true" />
        </span>
      </div>
    </div>
  );
}
