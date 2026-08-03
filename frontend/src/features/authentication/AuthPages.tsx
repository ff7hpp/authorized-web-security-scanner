import { FormEvent, useState } from "react";
import { Link, Navigate, useNavigate } from "react-router";

import { apiRequest } from "./api";
import { getErrorMessage, useAuth } from "./useAuth";

const termsVersion = import.meta.env.VITE_AUTH_TERMS_VERSION ?? "2026-01";

type FormProps = {
  title: string;
  children: React.ReactNode;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void | Promise<void>;
  error: string | null;
};

function AuthForm({ title, children, onSubmit, error }: FormProps) {
  return (
    <main className="auth-page">
      <section className="auth-panel" aria-labelledby="auth-title">
        <p className="auth-eyebrow">Authorized Web Security Scanner</p>
        <h1 id="auth-title">{title}</h1>
        {error && (
          <p className="auth-error" role="alert">
            {error}
          </p>
        )}
        <form onSubmit={onSubmit}>{children}</form>
      </section>
    </main>
  );
}

export function SignInPage() {
  const { accessToken, signIn } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState<string | null>(null);
  if (accessToken) return <Navigate to="/account" replace />;

  return (
    <AuthForm
      title="Sign in"
      error={error}
      onSubmit={async (event) => {
        event.preventDefault();
        const values = new FormData(event.currentTarget);
        try {
          await signIn(
            String(values.get("identifier")),
            String(values.get("password")),
          );
          navigate("/account");
        } catch (requestError) {
          setError(getErrorMessage(requestError));
        }
      }}
    >
      <label>
        Email or username
        <input name="identifier" autoComplete="username" required />
      </label>
      <label>
        Password
        <input
          name="password"
          type="password"
          autoComplete="current-password"
          required
        />
      </label>
      <button type="submit">Sign in</button>
      <p>
        <Link to="/forgot-password">Forgot password?</Link>{" "}
        <Link to="/register">Create account</Link>
      </p>
    </AuthForm>
  );
}

export function RegisterPage() {
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();
  return (
    <AuthForm
      title="Create account"
      error={error}
      onSubmit={async (event) => {
        event.preventDefault();
        const values = new FormData(event.currentTarget);
        try {
          await apiRequest("/auth/register/", {
            method: "POST",
            body: JSON.stringify({
              username: values.get("username"),
              email: values.get("email"),
              password: values.get("password"),
              password_confirmation: values.get("password_confirmation"),
              terms_version: termsVersion,
              terms_accepted: values.get("terms") === "on",
            }),
          });
          navigate("/verify-email");
        } catch (requestError) {
          setError(getErrorMessage(requestError));
        }
      }}
    >
      <label>
        Username
        <input name="username" autoComplete="username" required />
      </label>
      <label>
        Email
        <input name="email" type="email" autoComplete="email" required />
      </label>
      <label>
        Password
        <input
          name="password"
          type="password"
          autoComplete="new-password"
          required
        />
      </label>
      <label>
        Confirm password
        <input
          name="password_confirmation"
          type="password"
          autoComplete="new-password"
          required
        />
      </label>
      <label className="check">
        <input name="terms" type="checkbox" required /> I accept authorized-use
        terms.
      </label>
      <button type="submit">Create account</button>
      <p>
        <Link to="/sign-in">Back to sign in</Link>
      </p>
    </AuthForm>
  );
}

export function VerifyEmailPage() {
  return (
    <TokenPage
      title="Verify email"
      endpoint="/auth/email-verification/confirm/"
      success="Email verified. You can now sign in."
    />
  );
}

export function ForgotPasswordPage() {
  const [error, setError] = useState<string | null>(null);
  const [sent, setSent] = useState(false);
  return (
    <AuthForm
      title="Reset password"
      error={error}
      onSubmit={async (event) => {
        event.preventDefault();
        try {
          await apiRequest("/auth/password-reset/request/", {
            method: "POST",
            body: JSON.stringify({
              email: new FormData(event.currentTarget).get("email"),
            }),
          });
          setSent(true);
        } catch (requestError) {
          setError(getErrorMessage(requestError));
        }
      }}
    >
      {sent ? (
        <p role="status">If account eligible, reset instructions sent.</p>
      ) : (
        <>
          <label>
            Email
            <input name="email" type="email" autoComplete="email" required />
          </label>
          <button type="submit">Send reset link</button>
        </>
      )}
      <p>
        <Link to="/sign-in">Back to sign in</Link>
      </p>
    </AuthForm>
  );
}

function TokenPage({
  title,
  endpoint,
  success,
}: {
  title: string;
  endpoint: string;
  success: string;
}) {
  const [error, setError] = useState<string | null>(null);
  const [complete, setComplete] = useState(false);
  return (
    <AuthForm
      title={title}
      error={error}
      onSubmit={async (event) => {
        event.preventDefault();
        try {
          await apiRequest(endpoint, {
            method: "POST",
            body: JSON.stringify({
              token: new FormData(event.currentTarget).get("token"),
            }),
          });
          setComplete(true);
        } catch (requestError) {
          setError(getErrorMessage(requestError));
        }
      }}
    >
      {complete ? (
        <p role="status">{success}</p>
      ) : (
        <>
          <label>
            Token
            <input name="token" autoComplete="one-time-code" required />
          </label>
          <button type="submit">Continue</button>
        </>
      )}
      <p>
        <Link to="/sign-in">Back to sign in</Link>
      </p>
    </AuthForm>
  );
}

export function ResetPasswordPage() {
  const [error, setError] = useState<string | null>(null);
  const [complete, setComplete] = useState(false);
  return (
    <AuthForm
      title="Choose new password"
      error={error}
      onSubmit={async (event) => {
        event.preventDefault();
        const values = new FormData(event.currentTarget);
        try {
          await apiRequest("/auth/password-reset/confirm/", {
            method: "POST",
            body: JSON.stringify({
              token: values.get("token"),
              new_password: values.get("password"),
              new_password_confirmation: values.get("password_confirmation"),
            }),
          });
          setComplete(true);
        } catch (requestError) {
          setError(getErrorMessage(requestError));
        }
      }}
    >
      {complete ? (
        <p role="status">
          Password changed. <Link to="/sign-in">Sign in</Link>
        </p>
      ) : (
        <>
          <label>
            Reset token
            <input name="token" autoComplete="one-time-code" required />
          </label>
          <label>
            New password
            <input
              name="password"
              type="password"
              autoComplete="new-password"
              required
            />
          </label>
          <label>
            Confirm password
            <input
              name="password_confirmation"
              type="password"
              autoComplete="new-password"
              required
            />
          </label>
          <button type="submit">Reset password</button>
        </>
      )}
    </AuthForm>
  );
}

export function ProtectedAccountPage() {
  const { accessToken, isReady, signOut, user } = useAuth();
  if (!isReady) return <main className="auth-page">Loading account...</main>;
  if (!accessToken) return <Navigate to="/sign-in" replace />;
  return (
    <main className="auth-page">
      <section className="auth-panel">
        <p className="auth-eyebrow">Authenticated account</p>
        <h1>{user?.username}</h1>
        <p>{user?.email}</p>
        <button type="button" onClick={() => void signOut()}>
          Sign out
        </button>
      </section>
    </main>
  );
}
