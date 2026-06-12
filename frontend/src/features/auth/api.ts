import { apiClient } from "../../lib/axios";
import type {
  LoginRequest,
  LoginResponse,
  RegisterRequest,
  RegisterResponse,
} from "./types";

export async function login(payload: LoginRequest) {
  const response = await apiClient.post<LoginResponse>(
    "/api/users/login",
    payload,
  );
  return response.data;
}

export async function register(payload: RegisterRequest) {
  const response = await apiClient.post<RegisterResponse>(
    "/api/users/register",
    payload,
  );
  return response.data;
}
