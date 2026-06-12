import { useEffect, useState, type ChangeEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "react-toastify";
import { Camera, MapPin, Save, User } from "lucide-react";
import { getMe, updateProfile } from "./api";
import { useAuthStore } from "../auth/store";
import { Button } from "../../components/ui/Button";
import { Input } from "../../components/ui/Input";
import { AddressBook } from "./AddressBook";

type TabType = "profile" | "addresses";
type GenderValue = "MALE" | "FEMALE" | "OTHER";

export function ProfilePage() {
  const [activeTab, setActiveTab] = useState<TabType>("profile");
  const queryClient = useQueryClient();
  const setAuthUser = useAuthStore((state) => state.setUser);

  const { data: user, isLoading } = useQuery({
    queryKey: ["me"],
    queryFn: getMe,
  });

  const [form, setForm] = useState({
    full_name: "",
    phone: "",
    bio: "",
    gender: "",
    date_of_birth: "",
    avatar_url: "",
  });
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    if (user) {
      setForm({
        full_name: user.full_name || "",
        phone: user.phone || "",
        bio: user.bio || "",
        gender: user.gender || "",
        date_of_birth: user.date_of_birth || "",
        avatar_url: user.avatar_url || "",
      });
    }
  }, [user]);

  const mutation = useMutation({
    mutationFn: updateProfile,
    onSuccess: (updatedUser) => {
      queryClient.setQueryData(["me"], updatedUser);
      setAuthUser(updatedUser);
      toast.success("Đã cập nhật hồ sơ");
    },
    onError: (error: any) => {
      toast.error(error?.message || "Không thể cập nhật hồ sơ");
    },
  });

  const handleAvatarUpload = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setUploading(true);
    const formData = new FormData();
    formData.append("file", file);
    formData.append("upload_preset", "localhelp_preset");

    try {
      const res = await fetch(
        "https://api.cloudinary.com/v1_1/dwtpcdjhe/image/upload",
        {
          method: "POST",
          body: formData,
        },
      );
      const data = await res.json();
      if (data.secure_url) {
        setForm((prev) => ({ ...prev, avatar_url: data.secure_url }));
        mutation.mutate({ avatar_url: data.secure_url });
      } else {
        toast.error("Không nhận được đường dẫn ảnh sau khi tải lên");
      }
    } catch (err) {
      console.error(err);
      toast.error("Không thể tải ảnh đại diện");
    } finally {
      setUploading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="h-72 animate-pulse rounded-lg border border-neutral-200 bg-white shadow-card" />
    );
  }

  const tabs = [
    { id: "profile" as TabType, label: "Thông tin cá nhân", icon: User },
    { id: "addresses" as TabType, label: "Sổ địa chỉ", icon: MapPin },
  ];

  return (
    <div className="mx-auto max-w-6xl">
      <div className="mb-5">
        <p className="text-sm font-semibold text-neutral-600">
          Tài khoản khách hàng
        </p>
        <h1 className="mt-1 text-2xl font-bold text-secondary">
          Hồ sơ của bạn
        </h1>
      </div>

      <div className="grid gap-6 lg:grid-cols-[260px_1fr]">
        <aside className="lg:sticky lg:top-28 lg:self-start">
          <div className="flex gap-2 overflow-x-auto rounded-lg border border-neutral-200 bg-white p-2 shadow-card lg:grid">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              const active = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setActiveTab(tab.id)}
                  className={`inline-flex min-w-max items-center gap-3 rounded-lg px-4 py-3 text-left text-sm font-semibold transition lg:w-full ${
                    active
                      ? "bg-secondary text-white"
                      : "text-neutral-700 hover:bg-neutral-100"
                  }`}
                >
                  <Icon className="h-4 w-4" aria-hidden="true" />
                  {tab.label}
                </button>
              );
            })}
          </div>
        </aside>

        <div>
          {activeTab === "profile" && (
            <section className="rounded-lg border border-neutral-200 bg-white p-6 shadow-card sm:p-8">
              <div>
                <h2 className="text-xl font-bold text-secondary">
                  Thông tin cá nhân
                </h2>
                <p className="mt-2 text-sm leading-6 text-neutral-600">
                  Cập nhật thông tin liên hệ dùng cho đơn hàng và giao nhận.
                </p>
              </div>

              <div className="mt-8 flex flex-wrap items-center gap-6">
                <div className="relative h-24 w-24 overflow-hidden rounded-full bg-neutral-100 shadow-sm">
                  {form.avatar_url ? (
                    <img
                      src={form.avatar_url}
                      alt="Ảnh đại diện"
                      className="h-full w-full object-cover"
                    />
                  ) : (
                    <User className="h-full w-full p-4 text-neutral-400" />
                  )}
                  <label className="absolute inset-0 flex cursor-pointer items-center justify-center bg-black/45 opacity-0 transition-opacity hover:opacity-100">
                    <Camera className="h-5 w-5 text-white" aria-hidden="true" />
                    <input
                      type="file"
                      accept="image/*"
                      className="hidden"
                      onChange={handleAvatarUpload}
                      disabled={uploading}
                    />
                  </label>
                </div>
                <div>
                  <h3 className="font-bold text-secondary">{form.full_name}</h3>
                  <p className="text-sm text-neutral-600">
                    {user?.email} · Email không thể thay đổi
                  </p>
                  {uploading ? (
                    <p className="mt-1 text-xs font-semibold text-warning">
                      Đang tải ảnh...
                    </p>
                  ) : null}
                </div>
              </div>

              <form
                className="mt-8 grid gap-4 md:grid-cols-2"
                onSubmit={(event) => {
                  event.preventDefault();
                  mutation.mutate({
                    full_name: form.full_name,
                    phone: form.phone || null,
                    bio: form.bio || null,
                    gender: (form.gender as GenderValue) || null,
                    date_of_birth: form.date_of_birth || null,
                  });
                }}
              >
                <label className="grid gap-2 text-sm font-semibold text-secondary">
                  Họ và tên
                  <Input
                    required
                    value={form.full_name}
                    onChange={(event) =>
                      setForm({ ...form, full_name: event.target.value })
                    }
                  />
                </label>

                <label className="grid gap-2 text-sm font-semibold text-secondary">
                  Số điện thoại
                  <Input
                    value={form.phone}
                    onChange={(event) =>
                      setForm({ ...form, phone: event.target.value })
                    }
                  />
                </label>

                <label className="grid gap-2 text-sm font-semibold text-secondary">
                  Giới tính
                  <select
                    className="rounded-lg border border-neutral-200 bg-white px-4 py-3 text-sm text-secondary shadow-sm outline-none transition focus:border-secondary focus:ring-2 focus:ring-primary/40"
                    value={form.gender}
                    onChange={(event) =>
                      setForm({ ...form, gender: event.target.value })
                    }
                  >
                    <option value="">Không tiết lộ</option>
                    <option value="MALE">Nam</option>
                    <option value="FEMALE">Nữ</option>
                    <option value="OTHER">Khác</option>
                  </select>
                </label>

                <label className="grid gap-2 text-sm font-semibold text-secondary">
                  Ngày sinh
                  <Input
                    type="date"
                    value={form.date_of_birth}
                    onChange={(event) =>
                      setForm({ ...form, date_of_birth: event.target.value })
                    }
                  />
                </label>

                <label className="grid gap-2 text-sm font-semibold text-secondary md:col-span-2">
                  Giới thiệu ngắn
                  <textarea
                    className="min-h-28 rounded-lg border border-neutral-200 bg-white px-4 py-3 text-sm text-secondary shadow-sm outline-none transition placeholder:text-neutral-500 focus:border-secondary focus:ring-2 focus:ring-primary/40"
                    value={form.bio}
                    onChange={(event) =>
                      setForm({ ...form, bio: event.target.value })
                    }
                    placeholder="Thông tin thêm cho hồ sơ khách hàng"
                  />
                </label>

                <Button
                  type="submit"
                  disabled={mutation.isPending || uploading}
                  className="md:col-span-2"
                >
                  <Save className="h-4 w-4" aria-hidden="true" />
                  {mutation.isPending ? "Đang lưu..." : "Lưu thay đổi"}
                </Button>
              </form>
            </section>
          )}

          {activeTab === "addresses" && (
            <section className="rounded-lg border border-neutral-200 bg-white p-6 shadow-card">
              <AddressBook />
            </section>
          )}
        </div>
      </div>
    </div>
  );
}
