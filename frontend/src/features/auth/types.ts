export type UserSummary = {
  id: number;
  email: string;
  full_name: string;
  role: string;
};

export type LoginRequest = {
  email: string;
  password: string;
};

export type LoginResponse = {
  access: string;
  refresh: string;
  user: UserSummary;
};

export type RegisterRequest = {
  email: string;
  password: string;
  full_name: string;
  phone?: string | null;
  avatar_url?: string | null;
};

export type RegisterResponse = {
  email: string;
  full_name: string;
  phone?: string | null;
  avatar_url?: string | null;
};
