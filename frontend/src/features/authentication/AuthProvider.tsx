import { type ReactNode, useEffect, useState } from "react";

import { apiRequest } from "./api";
import { AuthContext, type AuthUser } from "./AuthContext";

type AuthResponse = {
  data: {
    access_token: string;
    user: AuthUser;
  };
};

type CurrentUserResponse = {
  data: AuthUser;
};

export function AuthProvider({ children }: { children: ReactNode }) {
  const [accessToken, setAccessToken] = useState<string | null>(null);
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    let mounted = true;
    async function restoreSession() {
      try {
        const refresh = await apiRequest<AuthResponse>("/auth/token/refresh/", {
          method: "POST",
        });
        const currentUser = await apiRequest<CurrentUserResponse>(
          "/users/me/",
          {},
          refresh.data.access_token,
        );
        if (mounted) {
          setAccessToken(refresh.data.access_token);
          setUser(currentUser.data);
        }
      } catch {
        // Missing or expired refresh cookies are normal for anonymous visitors.
      } finally {
        if (mounted) setIsReady(true);
      }
    }
    void restoreSession();
    return () => {
      mounted = false;
    };
  }, []);

  async function signIn(identifier: string, password: string) {
    const response = await apiRequest<AuthResponse>("/auth/login/", {
      method: "POST",
      body: JSON.stringify({ identifier, password }),
    });
    setAccessToken(response.data.access_token);
    setUser(response.data.user);
  }

  async function signOut() {
    try {
      await apiRequest<void>("/auth/logout/", { method: "POST" }, accessToken);
    } finally {
      setAccessToken(null);
      setUser(null);
    }
  }

  return (
    <AuthContext.Provider
      value={{ accessToken, user, isReady, signIn, signOut }}
    >
      {children}
    </AuthContext.Provider>
  );
}
