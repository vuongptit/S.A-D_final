import { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ChevronLeft, ChevronRight, Search, Sparkles, X } from "lucide-react";
import { toast } from "react-toastify";
import { getProducts } from "./api";
import { ProductCard } from "./components/ProductCard";
import { addToCart } from "../cart/api";
import { Input } from "../../components/ui/Input";
import { Button } from "../../components/ui/Button";

const PRODUCTS_PER_PAGE = 9;

export function ProductListPage() {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [debouncedSearch, setDebouncedSearch] = useState("");

  useEffect(() => {
    const handler = window.setTimeout(() => {
      setDebouncedSearch(search.trim());
      setPage(1);
    }, 450);

    return () => window.clearTimeout(handler);
  }, [search]);

  const productsQuery = useQuery({
    queryKey: ["products", page, debouncedSearch],
    queryFn: () =>
      getProducts({
        page,
        page_size: PRODUCTS_PER_PAGE,
        keyword: debouncedSearch || undefined,
      }),
  });

  const addMutation = useMutation({
    mutationFn: (productId: number) =>
      addToCart({ product_id: productId, quantity: 1 }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["cart"] });
      toast.success("Đã thêm sản phẩm vào giỏ hàng");
    },
    onError: (error: any) => {
      toast.error(error?.message || "Không thể thêm sản phẩm vào giỏ hàng");
    },
  });

  const products = productsQuery.data?.results || [];
  const hasNextPage = !!productsQuery.data?.next;
  const hasPrevPage = !!productsQuery.data?.previous;

  return (
    <section className="space-y-6">
      <div className="overflow-hidden rounded-lg bg-secondary text-white shadow-card">
        <div className="grid gap-6 px-5 py-6 md:grid-cols-[1fr_420px] md:items-center md:px-8">
          <div>
            <div className="inline-flex items-center gap-2 rounded bg-white/10 px-3 py-1 text-xs font-semibold text-primary">
              <Sparkles className="h-4 w-4" aria-hidden="true" />
              Mua sắm thông minh
            </div>
            <h1 className="mt-4 text-2xl font-bold tracking-normal sm:text-3xl">
              Khám phá sản phẩm nổi bật hôm nay
            </h1>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-neutral-200">
              Sách, thiết bị điện tử và thời trang được sắp xếp rõ ràng để bạn
              chọn nhanh, kiểm tra tồn kho và thêm vào giỏ hàng ngay.
            </p>
          </div>

          <div className="rounded-lg bg-white p-3 shadow-soft">
            <div className="flex items-center gap-2">
              <div className="relative flex-1">
                <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-neutral-500" />
                <Input
                  placeholder="Tìm theo tên sản phẩm"
                  value={search}
                  onChange={(event) => setSearch(event.target.value)}
                  className="pl-10"
                />
              </div>
              <Button
                type="button"
                variant="ghost"
                onClick={() => setSearch("")}
                disabled={!search}
                aria-label="Xóa tìm kiếm"
                title="Xóa tìm kiếm"
              >
                <X className="h-4 w-4" aria-hidden="true" />
              </Button>
            </div>
          </div>
        </div>
      </div>

      {productsQuery.isLoading ? (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: PRODUCTS_PER_PAGE }).map((_, index) => (
            <div
              key={index}
              className="h-80 animate-pulse rounded-lg border border-neutral-200 bg-white shadow-card"
            />
          ))}
        </div>
      ) : null}

      {productsQuery.isError ? (
        <div className="rounded-lg border border-danger/20 bg-danger/10 p-5 text-sm font-medium text-danger">
          Không thể tải danh sách sản phẩm. Vui lòng thử lại.
        </div>
      ) : null}

      {!productsQuery.isLoading && products.length === 0 ? (
        <div className="rounded-lg border border-dashed border-neutral-300 bg-white p-8 text-center">
          <h2 className="text-lg font-semibold text-secondary">
            Không tìm thấy sản phẩm
          </h2>
          <p className="mt-2 text-sm text-neutral-600">
            Hãy thử từ khóa khác hoặc xóa bộ lọc tìm kiếm hiện tại.
          </p>
          <Button
            type="button"
            variant="secondary"
            onClick={() => setSearch("")}
            className="mt-5"
          >
            Xóa tìm kiếm
          </Button>
        </div>
      ) : null}

      {!productsQuery.isLoading && products.length > 0 ? (
        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {products.map((product) => (
            <ProductCard
              key={product.id}
              product={product}
              onAddToCart={(productId) => addMutation.mutate(productId)}
            />
          ))}
        </div>
      ) : null}

      {!productsQuery.isLoading && products.length > 0 && (
        <div className="flex items-center justify-center gap-3 pt-4">
          <Button
            type="button"
            variant="ghost"
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={!hasPrevPage}
            className="border border-neutral-200 bg-white"
          >
            <ChevronLeft className="h-4 w-4" aria-hidden="true" />
            Trước
          </Button>
          <span className="rounded-lg border border-neutral-200 bg-white px-4 py-2 text-sm font-semibold text-neutral-700">
            Trang {page}
          </span>
          <Button
            type="button"
            variant="ghost"
            onClick={() => setPage((p) => p + 1)}
            disabled={!hasNextPage}
            className="border border-neutral-200 bg-white"
          >
            Tiếp
            <ChevronRight className="h-4 w-4" aria-hidden="true" />
          </Button>
        </div>
      )}
    </section>
  );
}
