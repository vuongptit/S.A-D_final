export interface Address {
  id: number;
  receiver_name: string;
  phone: string;
  house_number: string;
  district: string;
  province: string;
  is_default: boolean;
  created_at: string;
  updated_at: string;
}

export interface AddressCreateRequest {
  receiver_name: string;
  phone: string;
  house_number: string;
  district: string;
  province: string;
  is_default?: boolean;
}

export interface AddressUpdateRequest {
  receiver_name?: string;
  phone?: string;
  house_number?: string;
  district?: string;
  province?: string;
  is_default?: boolean;
}

// Esgoo API types
export interface EsgooProvince {
  id: string;
  name: string;
  full_name: string;
}

export interface EsgooDistrict {
  id: string;
  name: string;
  full_name: string;
  parent_id: string;
}

export interface EsgooResponse<T> {
  error: number;
  data: T[];
}
