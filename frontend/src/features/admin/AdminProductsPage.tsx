import { FormEvent, useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Edit2, ImageOff, Plus, RotateCcw, Search, Trash2, X } from "lucide-react";
import { toast } from "react-toastify";
import { Button } from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";
import { formatCurrencyVND } from "../../lib/format";
import {
  createCategory,
  createProduct,
  deleteProduct,
  getCategories,
  getProductDetail,
  getProducts,
  updateProduct,
  type ProductType,
} from "../products/api";
import type { ProductDetail } from "../products/types";
import { getProductDetailLabel, getProductTypeLabel } from "../products/helpers";

type ProductFormState = {
  id?: number;
  name: string;
  price: string;
  stock: string;
  category: string;
  product_type: ProductType;
  description: string;
  is_active: boolean;
  image_url: string;
  detail: Record<string, string>;
};

const emptyForm: ProductFormState = {
  name: "",
  price: "",
  stock: "0",
  category: "",
  product_type: "BOOK",
  description: "",
  is_active: true,
  image_url: "",
  detail: {
    author: "",
    publisher: "",
    isbn: "",
  },
};

const productTypeOptions: ProductType[] = ["BOOK", "ELECTRONICS", "FASHION"];

export function AdminProductsPage() {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [keyword, setKeyword] = useState("");
  const [typeFilter, setTypeFilter] = useState<ProductType | "">("");
  const [isProductModalOpen, setIsProductModalOpen] = useState(false);
  const [isCategoryModalOpen, setIsCategoryModalOpen] = useState(false);
  const [categoryName, setCategoryName] = useState("");
  const [form, setForm] = useState<ProductFormState>(emptyForm);
  const [mode, setMode] = useState<"create" | "edit">("create");

  const productsQuery = useQuery({
    queryKey: ["admin-products", page, keyword, typeFilter],
    queryFn: () =>
      getProducts({
        page,
        page_size: 12,
        keyword: keyword.trim() || undefined,
        type: typeFilter || undefined,
        include_inactive: true,
      }),
  });

  const categoriesQuery = useQuery({
    queryKey: ["admin-categories"],
    queryFn: () => getCategories({ include_inactive: true }),
  });

  const categories = categoriesQuery.data ?? [];
  const products = productsQuery.data?.results ?? [];

  const createMutation = useMutation({
    mutationFn: createProduct,
    onSuccess: () => {
      toast.success("Đã thêm sản phẩm");
      closeProductModal();
      invalidateProducts();
    },
    onError: (error: any) => {
      toast.error(getApiErrorMessage(error, "Không thể thêm sản phẩm"));
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, payload }: { id: number; payload: Parameters<typeof updateProduct>[1] }) =>
      updateProduct(id, payload),
    onSuccess: () => {
      toast.success("Đã cập nhật sản phẩm");
      closeProductModal();
      invalidateProducts();
    },
    onError: (error: any) => {
      toast.error(getApiErrorMessage(error, "Không thể cập nhật sản phẩm"));
    },
  });

  const toggleMutation = useMutation({
    mutationFn: async ({ id, active }: { id: number; active: boolean }) => {
      if (active) {
        await updateProduct(id, { is_active: true });
        return;
      }
      await deleteProduct(id);
    },
    onSuccess: () => {
      toast.success("Đã cập nhật trạng thái sản phẩm");
      invalidateProducts();
    },
    onError: (error: any) => {
      toast.error(getApiErrorMessage(error, "Không thể cập nhật sản phẩm"));
    },
  });

  const categoryMutation = useMutation({
    mutationFn: createCategory,
    onSuccess: () => {
      toast.success("Đã thêm danh mục");
      setCategoryName("");
      setIsCategoryModalOpen(false);
      queryClient.invalidateQueries({ queryKey: ["admin-categories"] });
    },
    onError: (error: any) => {
      toast.error(getApiErrorMessage(error, "Không thể thêm danh mục"));
    },
  });

  const selectedCategoryName = useMemo(() => {
    if (!form.category) return "";
    return categories.find((item) => item.id === Number(form.category))?.name ?? "";
  }, [categories, form.category]);

  const invalidateProducts = () => {
    queryClient.invalidateQueries({ queryKey: ["admin-products"] });
    queryClient.invalidateQueries({ queryKey: ["admin-products-summary"] });
    queryClient.invalidateQueries({ queryKey: ["products"] });
  };

  const openCreateModal = () => {
    setMode("create");
    setForm({
      ...emptyForm,
      category: categories[0]?.id ? String(categories[0].id) : "",
    });
    setIsProductModalOpen(true);
  };

  const openEditModal = async (productId: number) => {
    try {
      const detail = await getProductDetail(String(productId));
      setMode("edit");
      setForm(productToForm(detail));
      setIsProductModalOpen(true);
    } catch (error: any) {
      toast.error(error?.message || "Không thể tải chi tiết sản phẩm");
    }
  };

  const closeProductModal = () => {
    setIsProductModalOpen(false);
    setMode("create");
    setForm(emptyForm);
  };

  const handleTypeChange = (type: ProductType) => {
    setForm((current) => ({
      ...current,
      product_type: type,
      detail: defaultDetailForType(type),
    }));
  };

  const handleProductSubmit = (event: FormEvent) => {
    event.preventDefault();
    const imageUrl = form.image_url.trim();
    if (imageUrl && !/^https?:\/\//i.test(imageUrl)) {
      toast.error("URL ảnh phải bắt đầu bằng http:// hoặc https://");
      return;
    }

    const payload = {
      name: form.name.trim(),
      price: form.price,
      stock: Number(form.stock),
      category: Number(form.category),
      description: form.description.trim() || null,
      is_active: form.is_active,
      detail: detailPayloadForType(form.product_type, form.detail),
      images: imageUrl
        ? [
            {
              image_url: imageUrl,
              alt_text: form.name.trim(),
              is_primary: true,
              sort_order: 0,
            },
          ]
        : mode === "edit"
          ? []
          : undefined,
    };

    if (mode === "edit" && form.id) {
      updateMutation.mutate({ id: form.id, payload });
      return;
    }

    createMutation.mutate({
      ...payload,
      product_type: form.product_type,
    });
  };

  const handleCategorySubmit = (event: FormEvent) => {
    event.preventDefault();
    if (!categoryName.trim()) return;
    categoryMutation.mutate({ name: categoryName.trim(), is_active: true });
  };

  const handleToggle = (id: number, active: boolean) => {
    if (!active && !window.confirm("Ẩn sản phẩm này khỏi cửa hàng?")) {
      return;
    }
    toggleMutation.mutate({ id, active });
  };

  return (
    <section className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm font-semibold text-neutral-600">
            Quản lý danh mục hàng hóa
          </p>
          <h1 className="mt-1 text-2xl font-bold text-secondary">
            Sản phẩm
          </h1>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button
            type="button"
            variant="secondary"
            onClick={() => setIsCategoryModalOpen(true)}
          >
            <Plus className="h-4 w-4" aria-hidden="true" />
            Danh mục
          </Button>
          <Button type="button" onClick={openCreateModal}>
            <Plus className="h-4 w-4" aria-hidden="true" />
            Thêm sản phẩm
          </Button>
        </div>
      </div>

      <div className="rounded-lg border border-neutral-200 bg-white p-4 shadow-card">
        <div className="grid gap-3 md:grid-cols-[1fr_220px]">
          <div className="relative">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-neutral-500" />
            <Input
              value={keyword}
              onChange={(event) => {
                setKeyword(event.target.value);
                setPage(1);
              }}
              placeholder="Tìm sản phẩm"
              className="pl-10"
            />
          </div>
          <select
            value={typeFilter}
            onChange={(event) => {
              setTypeFilter(event.target.value as ProductType | "");
              setPage(1);
            }}
            className="rounded-lg border border-neutral-200 bg-white px-4 py-3 text-sm font-semibold text-secondary shadow-sm outline-none transition focus:border-secondary focus:ring-2 focus:ring-primary/40"
          >
            <option value="">Tất cả loại</option>
            {productTypeOptions.map((type) => (
              <option key={type} value={type}>
                {getProductTypeLabel(type)}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="overflow-hidden rounded-lg border border-neutral-200 bg-white shadow-card">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[920px] text-left text-sm">
            <thead className="bg-neutral-50 text-xs font-bold uppercase text-neutral-600">
              <tr>
                <th className="px-4 py-3">Sản phẩm</th>
                <th className="px-4 py-3">Danh mục</th>
                <th className="px-4 py-3">Giá</th>
                <th className="px-4 py-3">Kho</th>
                <th className="px-4 py-3">Trạng thái</th>
                <th className="px-4 py-3 text-right">Thao tác</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-neutral-200">
              {productsQuery.isLoading ? (
                <tr>
                  <td colSpan={6} className="px-4 py-8 text-center text-neutral-600">
                    Đang tải sản phẩm...
                  </td>
                </tr>
              ) : products.length === 0 ? (
                <tr>
                  <td colSpan={6} className="px-4 py-8 text-center text-neutral-600">
                    Chưa có sản phẩm phù hợp.
                  </td>
                </tr>
              ) : (
                products.map((product) => (
                  <tr key={product.id} className="align-middle">
                    <td className="px-4 py-4">
                      <div className="flex items-center gap-3">
                        <div className="flex h-14 w-14 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-neutral-100">
                          {product.primary_image?.image_url ? (
                            <img
                              src={product.primary_image.image_url}
                              alt={product.primary_image.alt_text ?? product.name}
                              className="h-full w-full object-cover"
                            />
                          ) : (
                            <ImageOff className="h-5 w-5 text-neutral-500" />
                          )}
                        </div>
                        <div className="min-w-0">
                          <p className="line-clamp-1 font-bold text-secondary">
                            {product.name}
                          </p>
                          <p className="mt-1 text-xs text-neutral-600">
                            {getProductTypeLabel(product.product_type)}
                          </p>
                        </div>
                      </div>
                    </td>
                    <td className="px-4 py-4 text-neutral-700">
                      {product.category.name}
                    </td>
                    <td className="px-4 py-4 font-bold text-secondary">
                      {formatCurrencyVND(product.price)}
                    </td>
                    <td className="px-4 py-4">
                      <span
                        className={`rounded px-2.5 py-1 text-xs font-bold ${
                          product.stock <= 5
                            ? "bg-warning/10 text-warning"
                            : "bg-neutral-100 text-neutral-700"
                        }`}
                      >
                        {product.stock}
                      </span>
                    </td>
                    <td className="px-4 py-4">
                      <span
                        className={`rounded px-2.5 py-1 text-xs font-bold ${
                          product.is_active
                            ? "bg-success/10 text-success"
                            : "bg-danger/10 text-danger"
                        }`}
                      >
                        {product.is_active ? "Đang bán" : "Đã ẩn"}
                      </span>
                    </td>
                    <td className="px-4 py-4">
                      <div className="flex justify-end gap-2">
                        <Button
                          type="button"
                          variant="ghost"
                          onClick={() => openEditModal(product.id)}
                          className="h-9 min-h-0 border border-neutral-200 px-3"
                        >
                          <Edit2 className="h-4 w-4" aria-hidden="true" />
                          Sửa
                        </Button>
                        <Button
                          type="button"
                          variant="ghost"
                          onClick={() => handleToggle(product.id, !product.is_active)}
                          className={`h-9 min-h-0 border px-3 ${
                            product.is_active
                              ? "border-danger/20 text-danger hover:bg-danger/10"
                              : "border-neutral-200 text-secondary"
                          }`}
                        >
                          {product.is_active ? (
                            <Trash2 className="h-4 w-4" aria-hidden="true" />
                          ) : (
                            <RotateCcw className="h-4 w-4" aria-hidden="true" />
                          )}
                          {product.is_active ? "Ẩn" : "Khôi phục"}
                        </Button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div className="flex items-center justify-center gap-3">
        <Button
          type="button"
          variant="ghost"
          className="border border-neutral-200 bg-white"
          disabled={!productsQuery.data?.previous}
          onClick={() => setPage((current) => Math.max(1, current - 1))}
        >
          Trước
        </Button>
        <span className="rounded-lg border border-neutral-200 bg-white px-4 py-2 text-sm font-bold text-secondary">
          Trang {page}
        </span>
        <Button
          type="button"
          variant="ghost"
          className="border border-neutral-200 bg-white"
          disabled={!productsQuery.data?.next}
          onClick={() => setPage((current) => current + 1)}
        >
          Tiếp
        </Button>
      </div>

      {isProductModalOpen ? (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="max-h-[92vh] w-full max-w-3xl overflow-y-auto rounded-lg bg-white p-6 shadow-xl">
            <div className="flex items-center justify-between gap-3">
              <div>
                <h2 className="text-xl font-bold text-secondary">
                  {mode === "create" ? "Thêm sản phẩm" : "Sửa sản phẩm"}
                </h2>
                {selectedCategoryName ? (
                  <p className="mt-1 text-sm text-neutral-600">
                    Danh mục: {selectedCategoryName}
                  </p>
                ) : null}
              </div>
              <button
                type="button"
                onClick={closeProductModal}
                className="rounded-lg p-2 text-neutral-500 hover:bg-neutral-100"
                aria-label="Đóng"
                title="Đóng"
              >
                <X className="h-5 w-5" aria-hidden="true" />
              </button>
            </div>

            <form onSubmit={handleProductSubmit} className="mt-6 grid gap-4 md:grid-cols-2">
              <label className="grid gap-2 text-sm font-semibold text-secondary md:col-span-2">
                Tên sản phẩm
                <Input
                  required
                  value={form.name}
                  onChange={(event) => setForm({ ...form, name: event.target.value })}
                  placeholder="Nhập tên sản phẩm"
                />
              </label>

              <label className="grid gap-2 text-sm font-semibold text-secondary">
                Giá bán
                <Input
                  required
                  inputMode="numeric"
                  value={form.price}
                  onChange={(event) => setForm({ ...form, price: event.target.value })}
                  placeholder="0"
                />
              </label>

              <label className="grid gap-2 text-sm font-semibold text-secondary">
                Tồn kho
                <Input
                  required
                  type="number"
                  min={0}
                  value={form.stock}
                  onChange={(event) => setForm({ ...form, stock: event.target.value })}
                />
              </label>

              <label className="grid gap-2 text-sm font-semibold text-secondary">
                Danh mục
                <select
                  required
                  value={form.category}
                  onChange={(event) => setForm({ ...form, category: event.target.value })}
                  className="rounded-lg border border-neutral-200 bg-white px-4 py-3 text-sm text-secondary shadow-sm outline-none transition focus:border-secondary focus:ring-2 focus:ring-primary/40"
                >
                  <option value="">Chọn danh mục</option>
                  {categories.map((category) => (
                    <option key={category.id} value={category.id}>
                      {category.name}
                    </option>
                  ))}
                </select>
              </label>

              <label className="grid gap-2 text-sm font-semibold text-secondary">
                Loại sản phẩm
                <select
                  disabled={mode === "edit"}
                  value={form.product_type}
                  onChange={(event) => handleTypeChange(event.target.value as ProductType)}
                  className="rounded-lg border border-neutral-200 bg-white px-4 py-3 text-sm text-secondary shadow-sm outline-none transition focus:border-secondary focus:ring-2 focus:ring-primary/40 disabled:opacity-60"
                >
                  {productTypeOptions.map((type) => (
                    <option key={type} value={type}>
                      {getProductTypeLabel(type)}
                    </option>
                  ))}
                </select>
              </label>

              <label className="grid gap-2 text-sm font-semibold text-secondary md:col-span-2">
                Ảnh đại diện
                <Input
                  value={form.image_url}
                  onChange={(event) =>
                    setForm({ ...form, image_url: event.target.value })
                  }
                  placeholder="https://..."
                />
                <span className="text-xs font-normal text-neutral-600">
                  Dán URL ảnh trực tiếp. Để trống khi sửa sản phẩm nếu muốn xóa ảnh hiện tại.
                </span>
              </label>

              <label className="grid gap-2 text-sm font-semibold text-secondary md:col-span-2">
                Mô tả
                <textarea
                  value={form.description}
                  onChange={(event) =>
                    setForm({ ...form, description: event.target.value })
                  }
                  rows={4}
                  className="rounded-lg border border-neutral-200 bg-white px-4 py-3 text-sm text-secondary shadow-sm outline-none transition focus:border-secondary focus:ring-2 focus:ring-primary/40"
                />
              </label>

              {detailKeysForType(form.product_type).map((key) => (
                <label key={key} className="grid gap-2 text-sm font-semibold text-secondary">
                  {getProductDetailLabel(key)}
                  <Input
                    required
                    type={key === "warranty" ? "number" : "text"}
                    min={key === "warranty" ? 0 : undefined}
                    value={form.detail[key] ?? ""}
                    onChange={(event) =>
                      setForm({
                        ...form,
                        detail: { ...form.detail, [key]: event.target.value },
                      })
                    }
                  />
                </label>
              ))}

              <label className="flex items-center gap-3 text-sm font-semibold text-secondary md:col-span-2">
                <input
                  type="checkbox"
                  checked={form.is_active}
                  onChange={(event) =>
                    setForm({ ...form, is_active: event.target.checked })
                  }
                  className="h-4 w-4 rounded border-neutral-300 accent-secondary"
                />
                Đang bán
              </label>

              <div className="mt-2 grid grid-cols-2 gap-3 md:col-span-2">
                <Button
                  type="button"
                  variant="ghost"
                  onClick={closeProductModal}
                  className="border border-neutral-200"
                >
                  Hủy
                </Button>
                <Button
                  type="submit"
                  disabled={createMutation.isPending || updateMutation.isPending}
                >
                  {createMutation.isPending || updateMutation.isPending
                    ? "Đang lưu..."
                    : mode === "create"
                      ? "Thêm sản phẩm"
                      : "Lưu thay đổi"}
                </Button>
              </div>
            </form>
          </div>
        </div>
      ) : null}

      {isCategoryModalOpen ? (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="w-full max-w-md rounded-lg bg-white p-6 shadow-xl">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-secondary">Thêm danh mục</h2>
              <button
                type="button"
                onClick={() => setIsCategoryModalOpen(false)}
                className="rounded-lg p-2 text-neutral-500 hover:bg-neutral-100"
                aria-label="Đóng"
                title="Đóng"
              >
                <X className="h-5 w-5" aria-hidden="true" />
              </button>
            </div>
            <form onSubmit={handleCategorySubmit} className="mt-5 grid gap-4">
              <label className="grid gap-2 text-sm font-semibold text-secondary">
                Tên danh mục
                <Input
                  required
                  value={categoryName}
                  onChange={(event) => setCategoryName(event.target.value)}
                  placeholder="Nhập tên danh mục"
                />
              </label>
              <Button type="submit" disabled={categoryMutation.isPending}>
                {categoryMutation.isPending ? "Đang lưu..." : "Thêm danh mục"}
              </Button>
            </form>
          </div>
        </div>
      ) : null}
    </section>
  );
}

function defaultDetailForType(type: ProductType): Record<string, string> {
  if (type === "ELECTRONICS") {
    return { brand: "", warranty: "12" };
  }
  if (type === "FASHION") {
    return { size: "", color: "" };
  }
  return { author: "", publisher: "", isbn: "" };
}

function detailKeysForType(type: ProductType) {
  return Object.keys(defaultDetailForType(type));
}

function detailPayloadForType(type: ProductType, detail: Record<string, string>) {
  if (type === "ELECTRONICS") {
    return {
      brand: detail.brand ?? "",
      warranty: Number(detail.warranty || 0),
    };
  }
  if (type === "FASHION") {
    return {
      size: detail.size ?? "",
      color: detail.color ?? "",
    };
  }
  return {
    author: detail.author ?? "",
    publisher: detail.publisher ?? "",
    isbn: detail.isbn ?? "",
  };
}

function productToForm(product: ProductDetail): ProductFormState {
  const productType = product.product_type as ProductType;
  const detail = defaultDetailForType(productType);
  Object.entries(product.detail ?? {}).forEach(([key, value]) => {
    detail[key] = String(value);
  });

  return {
    id: product.id,
    name: product.name,
    price: product.price,
    stock: String(product.stock),
    category: String(product.category.id),
    product_type: productType,
    description: product.description ?? "",
    is_active: product.is_active,
    image_url: product.primary_image?.image_url ?? "",
    detail,
  };
}

function getApiErrorMessage(error: any, fallback: string) {
  const data = error?.response?.data;
  if (!data) {
    return error?.message || fallback;
  }

  if (typeof data === "string") {
    return data;
  }

  if (data.detail) {
    return String(data.detail);
  }

  const messages = flattenErrorMessages(data);
  return messages.length > 0 ? messages[0] : fallback;
}

function flattenErrorMessages(value: unknown, path = ""): string[] {
  if (Array.isArray(value)) {
    return value.flatMap((item, index) =>
      flattenErrorMessages(item, path ? `${path}.${index + 1}` : ""),
    );
  }

  if (value && typeof value === "object") {
    return Object.entries(value as Record<string, unknown>).flatMap(
      ([key, child]) => {
        const label = formatErrorPath(path ? `${path}.${key}` : key);
        if (Array.isArray(child) && child.every((item) => typeof item === "string")) {
          return child.map((item) => `${label}: ${item}`);
        }
        return flattenErrorMessages(child, path ? `${path}.${key}` : key);
      },
    );
  }

  if (typeof value === "string") {
    return [path ? `${formatErrorPath(path)}: ${value}` : value];
  }

  return [];
}

function formatErrorPath(path: string) {
  return path
    .replace(/^images\.1\.image_url$/, "Ảnh đại diện")
    .replace(/^images\.\d+\.image_url$/, "Ảnh đại diện")
    .replace(/^detail\.author$/, "Tác giả")
    .replace(/^detail\.publisher$/, "Nhà xuất bản")
    .replace(/^detail\.isbn$/, "ISBN")
    .replace(/^detail\.brand$/, "Thương hiệu")
    .replace(/^detail\.warranty$/, "Bảo hành")
    .replace(/^detail\.size$/, "Kích cỡ")
    .replace(/^detail\.color$/, "Màu sắc")
    .replace(/^price$/, "Giá bán")
    .replace(/^stock$/, "Tồn kho")
    .replace(/^category$/, "Danh mục")
    .replace(/^name$/, "Tên sản phẩm");
}
