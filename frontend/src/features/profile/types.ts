export interface ProfileUpdateRequest {
  full_name?: string;
  phone?: string | null;
  avatar_url?: string | null;
  gender?: "MALE" | "FEMALE" | "OTHER" | null;
  date_of_birth?: string | null;
  bio?: string | null;
}
