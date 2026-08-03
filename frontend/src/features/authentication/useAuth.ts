import { useContext } from "react";

import { AuthContext } from "./AuthContext";
import type { ApiError } from "./api";

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within AuthProvider.");
  }
  return context;
}

export function getErrorMessage(error: unknown) {
  const apiError = error as ApiError;
  return apiError?.message ?? "Unable to complete this request.";
}
