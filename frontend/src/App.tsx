import { Route, Routes } from "react-router";

import { AuthProvider } from "./features/authentication/AuthProvider";
import {
  ForgotPasswordPage,
  ProtectedAccountPage,
  RegisterPage,
  ResetPasswordPage,
  SignInPage,
  VerifyEmailPage,
} from "./features/authentication/AuthPages";
import { HomePage } from "./features/home/HomePage";

export function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/sign-in" element={<SignInPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/verify-email" element={<VerifyEmailPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/reset-password" element={<ResetPasswordPage />} />
        <Route path="/account" element={<ProtectedAccountPage />} />
      </Routes>
    </AuthProvider>
  );
}
