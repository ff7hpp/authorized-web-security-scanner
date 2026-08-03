import { createContext } from "react";

export type AuthUser = {
  id: string;
  username: string;
  email: string;
  account_status: string;
};

export type AuthContextValue = {
  accessToken: string | null;
  user: AuthUser | null;
  isReady: boolean;
  signIn: (identifier: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
};

export const AuthContext = createContext<AuthContextValue | null>(null);
