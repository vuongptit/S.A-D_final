import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";
import type { UserSummary } from "./types";

type AuthState = {
  accessToken: string | null;
  refreshToken: string | null;
  user: UserSummary | null;
  login: (payload: {
    access: string;
    refresh: string;
    user: UserSummary;
  }) => void;
  logout: () => void;
  setUser: (user: UserSummary) => void;
};

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      accessToken: null,
      refreshToken: null,
      user: null,
      login: ({ access, refresh, user }) =>
        set({ accessToken: access, refreshToken: refresh, user }),
      logout: () => set({ accessToken: null, refreshToken: null, user: null }),
      setUser: (user) => set({ user }),
    }),
    {
      name: "auth",
      storage: createJSONStorage(() => localStorage),
    },
  ),
);

export const getAuthState = () => useAuthStore.getState();
