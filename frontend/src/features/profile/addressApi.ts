import { apiClient } from "../../lib/axios";
import type { Address, AddressCreateRequest, AddressUpdateRequest, EsgooProvince, EsgooDistrict, EsgooResponse } from "./addressTypes";

// Backend Address API
export async function getAddresses(): Promise<Address[]> {
  const response = await apiClient.get<Address[]>("/api/users/addresses");
  return response.data;
}

export async function getAddress(id: number): Promise<Address> {
  const response = await apiClient.get<Address>(`/api/users/addresses/${id}`);
  return response.data;
}

export async function createAddress(payload: AddressCreateRequest): Promise<Address> {
  const response = await apiClient.post<Address>("/api/users/addresses", payload);
  return response.data;
}

export async function updateAddress(id: number, payload: AddressUpdateRequest): Promise<Address> {
  const response = await apiClient.patch<Address>(`/api/users/addresses/${id}`, payload);
  return response.data;
}

export async function deleteAddress(id: number): Promise<void> {
  await apiClient.delete(`/api/users/addresses/${id}`);
}

export async function setDefaultAddress(id: number): Promise<Address> {
  const response = await apiClient.post<Address>(`/api/users/addresses/${id}/set-default`);
  return response.data;
}

// Esgoo API for Vietnam provinces/districts/wards
const ESGOO_BASE_URL = "https://esgoo.net/api-tinhthanh-new";

export async function getProvinces(): Promise<EsgooProvince[]> {
  const response = await fetch(`${ESGOO_BASE_URL}/1/0.htm`);
  const data: EsgooResponse<EsgooProvince> = await response.json();
  return data.error === 0 ? data.data : [];
}

export async function getDistricts(provinceId: string): Promise<EsgooDistrict[]> {
  const response = await fetch(`${ESGOO_BASE_URL}/2/${provinceId}.htm`);
  const data: EsgooResponse<EsgooDistrict> = await response.json();
  return data.error === 0 ? data.data : [];
}

