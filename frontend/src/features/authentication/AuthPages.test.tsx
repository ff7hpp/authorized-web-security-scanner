import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router";
import { afterEach, beforeEach, vi } from "vitest";

import { AuthProvider } from "./AuthProvider";
import { ProtectedAccountPage, RegisterPage, SignInPage } from "./AuthPages";

function renderRoute(path: string) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider>
        <Routes>
          <Route path="/sign-in" element={<SignInPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/account" element={<ProtectedAccountPage />} />
        </Routes>
      </AuthProvider>
    </MemoryRouter>,
  );
}

describe("authentication pages", () => {
  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        json: async () => ({
          error: { code: "authentication_required", message: "", details: {} },
        }),
      }),
    );
  });

  afterEach(() => vi.unstubAllGlobals());

  it("renders sign-in and registration forms", async () => {
    renderRoute("/sign-in");
    await waitFor(() => expect(fetch).toHaveBeenCalled());
    expect(screen.getByRole("heading", { name: "Sign in" })).toBeVisible();
    expect(screen.getByLabelText(/email or username/i)).toBeVisible();
  });

  it("redirects anonymous visitors from protected account route", async () => {
    renderRoute("/account");
    expect(
      await screen.findByRole("heading", { name: "Sign in" }),
    ).toBeVisible();
  });

  it("renders account creation controls", async () => {
    renderRoute("/register");
    await waitFor(() => expect(fetch).toHaveBeenCalled());
    expect(
      screen.getByRole("heading", { name: "Create account" }),
    ).toBeVisible();
    expect(screen.getByRole("checkbox")).toBeVisible();
  });
});
