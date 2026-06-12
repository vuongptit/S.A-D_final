import { useEffect, useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "react-toastify";
import { Edit2, MapPin, Plus, Star, Trash2, X } from "lucide-react";
import {
  createAddress,
  deleteAddress,
  getAddresses,
  getDistricts,
  getProvinces,
  setDefaultAddress,
  updateAddress,
} from "./addressApi";
import type {
  Address,
  AddressCreateRequest,
  EsgooDistrict,
  EsgooProvince,
} from "./addressTypes";
import { Button } from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";

type AddressFormData = {
  receiver_name: string;
  phone: string;
  house_number: string;
  province_id: string;
  district_id: string;
  province: string;
  district: string;
  is_default: boolean;
};

const initialFormData: AddressFormData = {
  receiver_name: "",
  phone: "",
  house_number: "",
  province_id: "",
  district_id: "",
  province: "",
  district: "",
  is_default: false,
};

export function AddressBook() {
  const queryClient = useQueryClient();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingAddress, setEditingAddress] = useState<Address | null>(null);
  const [formData, setFormData] = useState<AddressFormData>(initialFormData);
  const [provinces, setProvinces] = useState<EsgooProvince[]>([]);
  const [districts, setDistricts] = useState<EsgooDistrict[]>([]);

  const { data: addresses, isLoading } = useQuery({
    queryKey: ["addresses"],
    queryFn: getAddresses,
  });

  useEffect(() => {
    getProvinces().then(setProvinces);
  }, []);

  useEffect(() => {
    if (formData.province_id) {
      getDistricts(formData.province_id).then(setDistricts);
    } else {
      setDistricts([]);
    }
  }, [formData.province_id]);

  const createMutation = useMutation({
    mutationFn: createAddress,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["addresses"] });
      toast.success("Đã thêm địa chỉ");
      closeModal();
    },
    onError: (error: any) => {
      toast.error(error?.response?.data?.detail || "Không thể thêm địa chỉ");
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: AddressCreateRequest }) =>
      updateAddress(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["addresses"] });
      toast.success("Đã cập nhật địa chỉ");
      closeModal();
    },
    onError: (error: any) => {
      toast.error(error?.response?.data?.detail || "Không thể cập nhật địa chỉ");
    },
  });

  const deleteMutation = useMutation({
    mutationFn: deleteAddress,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["addresses"] });
      toast.success("Đã xóa địa chỉ");
    },
    onError: (error: any) => {
      toast.error(error?.response?.data?.detail || "Không thể xóa địa chỉ");
    },
  });

  const setDefaultMutation = useMutation({
    mutationFn: setDefaultAddress,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["addresses"] });
      toast.success("Đã đặt địa chỉ mặc định");
    },
    onError: (error: any) => {
      toast.error(
        error?.response?.data?.detail || "Không thể đặt địa chỉ mặc định",
      );
    },
  });

  const openModal = (address?: Address) => {
    if (address) {
      setEditingAddress(address);
      const province = provinces.find(
        (p) => p.full_name === address.province || p.name === address.province,
      );
      setFormData({
        receiver_name: address.receiver_name,
        phone: address.phone,
        house_number: address.house_number,
        province_id: province?.id || "",
        district_id: "",
        province: address.province,
        district: address.district,
        is_default: address.is_default,
      });

      if (province?.id) {
        getDistricts(province.id).then((loadedDistricts) => {
          setDistricts(loadedDistricts);
          const district = loadedDistricts.find(
            (d) =>
              d.full_name === address.district || d.name === address.district,
          );
          if (district?.id) {
            setFormData((prev) => ({ ...prev, district_id: district.id }));
          }
        });
      }
    } else {
      setEditingAddress(null);
      setFormData(initialFormData);
      setDistricts([]);
    }
    setIsModalOpen(true);
  };

  const closeModal = () => {
    setIsModalOpen(false);
    setEditingAddress(null);
    setFormData(initialFormData);
    setDistricts([]);
  };

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    const payload: AddressCreateRequest = {
      receiver_name: formData.receiver_name,
      phone: formData.phone,
      house_number: formData.house_number,
      district: formData.district,
      province: formData.province,
      is_default: formData.is_default,
    };

    if (editingAddress) {
      updateMutation.mutate({ id: editingAddress.id, data: payload });
    } else {
      createMutation.mutate(payload);
    }
  };

  const handleProvinceChange = (provinceId: string) => {
    const province = provinces.find((p) => p.id === provinceId);
    setFormData((prev) => ({
      ...prev,
      province_id: provinceId,
      province: province?.full_name || "",
      district_id: "",
      district: "",
    }));
  };

  const handleDistrictChange = (districtId: string) => {
    const district = districts.find((d) => d.id === districtId);
    setFormData((prev) => ({
      ...prev,
      district_id: districtId,
      district: district?.full_name || "",
    }));
  };

  const handleDelete = (id: number) => {
    if (window.confirm("Bạn có chắc muốn xóa địa chỉ này?")) {
      deleteMutation.mutate(id);
    }
  };

  if (isLoading) {
    return (
      <div className="h-40 animate-pulse rounded-lg bg-neutral-100" />
    );
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-bold text-secondary">Sổ địa chỉ</h2>
          <p className="mt-1 text-sm text-neutral-600">
            Quản lý địa chỉ nhận hàng cho các đơn mua sắm.
          </p>
        </div>
        <Button type="button" onClick={() => openModal()}>
          <Plus className="h-4 w-4" aria-hidden="true" />
          Thêm địa chỉ
        </Button>
      </div>

      <div className="space-y-3">
        {addresses?.length === 0 && (
          <div className="rounded-lg border border-dashed border-neutral-300 p-8 text-center">
            <MapPin className="mx-auto h-12 w-12 text-neutral-400" />
            <p className="mt-2 font-semibold text-secondary">
              Chưa có địa chỉ giao hàng
            </p>
            <p className="mt-1 text-sm text-neutral-600">
              Thêm địa chỉ đầu tiên để đặt hàng nhanh hơn.
            </p>
          </div>
        )}

        {addresses?.map((address) => (
          <div
            key={address.id}
            className={`relative rounded-lg border bg-white p-4 shadow-sm transition ${
              address.is_default ? "border-secondary" : "border-neutral-200"
            }`}
          >
            {address.is_default ? (
              <span className="absolute right-4 top-4 flex items-center gap-1 rounded bg-primary px-2 py-1 text-xs font-bold text-secondary">
                <Star className="h-3 w-3 fill-secondary" aria-hidden="true" />
                Mặc định
              </span>
            ) : null}

            <div className="pr-28">
              <h3 className="font-bold text-secondary">
                {address.receiver_name}
              </h3>
              <p className="mt-1 text-sm text-neutral-600">{address.phone}</p>
              <p className="mt-1 text-sm leading-6 text-neutral-600">
                {address.house_number}, {address.district}, {address.province}
              </p>
            </div>

            <div className="mt-4 flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => openModal(address)}
                className="inline-flex items-center gap-1 rounded-lg border border-neutral-200 px-3 py-2 text-xs font-semibold text-neutral-700 transition hover:bg-neutral-100"
              >
                <Edit2 className="h-3 w-3" aria-hidden="true" />
                Sửa
              </button>
              <button
                type="button"
                onClick={() => handleDelete(address.id)}
                className="inline-flex items-center gap-1 rounded-lg border border-danger/20 px-3 py-2 text-xs font-semibold text-danger transition hover:bg-danger/10"
              >
                <Trash2 className="h-3 w-3" aria-hidden="true" />
                Xóa
              </button>
              {!address.is_default ? (
                <button
                  type="button"
                  onClick={() => setDefaultMutation.mutate(address.id)}
                  className="inline-flex items-center gap-1 rounded-lg border border-neutral-200 px-3 py-2 text-xs font-semibold text-secondary transition hover:bg-neutral-100"
                >
                  <Star className="h-3 w-3" aria-hidden="true" />
                  Đặt mặc định
                </button>
              ) : null}
            </div>
          </div>
        ))}
      </div>

      {isModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="relative max-h-[90vh] w-full max-w-lg overflow-y-auto rounded-lg bg-white p-6 shadow-xl">
            <button
              type="button"
              onClick={closeModal}
              className="absolute right-4 top-4 rounded-lg p-2 text-neutral-500 transition hover:bg-neutral-100"
              aria-label="Đóng"
              title="Đóng"
            >
              <X className="h-5 w-5" aria-hidden="true" />
            </button>

            <h3 className="text-lg font-bold text-secondary">
              {editingAddress ? "Sửa địa chỉ" : "Thêm địa chỉ mới"}
            </h3>

            <form onSubmit={handleSubmit} className="mt-6 grid gap-4">
              <label className="grid gap-2 text-sm font-semibold text-secondary">
                Người nhận
                <Input
                  required
                  value={formData.receiver_name}
                  onChange={(event) =>
                    setFormData({
                      ...formData,
                      receiver_name: event.target.value,
                    })
                  }
                  placeholder="Họ và tên người nhận"
                />
              </label>

              <label className="grid gap-2 text-sm font-semibold text-secondary">
                Số điện thoại
                <Input
                  required
                  value={formData.phone}
                  onChange={(event) =>
                    setFormData({ ...formData, phone: event.target.value })
                  }
                  placeholder="Số điện thoại"
                />
              </label>

              <label className="grid gap-2 text-sm font-semibold text-secondary">
                Số nhà, tên đường
                <Input
                  required
                  value={formData.house_number}
                  onChange={(event) =>
                    setFormData({
                      ...formData,
                      house_number: event.target.value,
                    })
                  }
                  placeholder="Số nhà, tên đường"
                />
              </label>

              <label className="grid gap-2 text-sm font-semibold text-secondary">
                Tỉnh/Thành phố
                <select
                  required
                  className="rounded-lg border border-neutral-200 bg-white px-4 py-3 text-sm text-secondary shadow-sm outline-none transition focus:border-secondary focus:ring-2 focus:ring-primary/40"
                  value={formData.province_id}
                  onChange={(event) => handleProvinceChange(event.target.value)}
                >
                  <option value="">Chọn tỉnh/thành phố</option>
                  {provinces.map((province) => (
                    <option key={province.id} value={province.id}>
                      {province.full_name}
                    </option>
                  ))}
                </select>
              </label>

              <label className="grid gap-2 text-sm font-semibold text-secondary">
                Quận/Huyện
                <select
                  required
                  disabled={!formData.province_id}
                  className="rounded-lg border border-neutral-200 bg-white px-4 py-3 text-sm text-secondary shadow-sm outline-none transition focus:border-secondary focus:ring-2 focus:ring-primary/40 disabled:opacity-50"
                  value={formData.district_id}
                  onChange={(event) => handleDistrictChange(event.target.value)}
                >
                  <option value="">Chọn quận/huyện</option>
                  {districts.map((district) => (
                    <option key={district.id} value={district.id}>
                      {district.full_name}
                    </option>
                  ))}
                </select>
              </label>

              <label className="flex items-center gap-3 text-sm font-semibold text-secondary">
                <input
                  type="checkbox"
                  checked={formData.is_default}
                  onChange={(event) =>
                    setFormData({
                      ...formData,
                      is_default: event.target.checked,
                    })
                  }
                  className="h-4 w-4 rounded border-neutral-300 accent-secondary"
                />
                Đặt làm địa chỉ mặc định
              </label>

              <div className="mt-4 grid grid-cols-2 gap-3">
                <Button
                  type="button"
                  variant="ghost"
                  onClick={closeModal}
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
                    : editingAddress
                      ? "Cập nhật"
                      : "Thêm địa chỉ"}
                </Button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
