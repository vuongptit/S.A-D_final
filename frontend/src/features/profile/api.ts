import { apiClient } from "../../lib/axios";
import type { ProfileUpdateRequest } from "./types";

export async function updateProfile(payload: ProfileUpdateRequest) {
  const response = await apiClient.patch("/api/users/profile", payload);
  return response.data;
}

export async function getMe() {
  const response = await apiClient.get("/api/users/me");
  return response.data;
}
