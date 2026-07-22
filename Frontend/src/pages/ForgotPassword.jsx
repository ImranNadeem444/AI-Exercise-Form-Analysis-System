import React, { useState } from "react";
import AuthLayout from "../components/AuthLayout";
import Card from "../components/ui/Card";
import Input from "../components/ui/Input";
import Button from "../components/ui/Button";
import apiClient from "../api/client";
import { getErrorMessage } from "../api/getErrorMessage";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export default function ForgotPassword({ onNavigate }) {
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [sent, setSent] = useState(false);

  const handleChange = (e) => {
    setEmail(e.target.value);
    if (error) setError("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!email) {
      setError("Email is required.");
      return;
    }
    if (!EMAIL_RE.test(email)) {
      setError("Enter a valid email address.");
      return;
    }

    setLoading(true);
    try {
      await apiClient.post("/auth/forgot-password", { email });
      setSent(true);
    } catch (err) {
      setError(getErrorMessage(err, "Could not send reset link."));
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthLayout>
      <Card>
        {!sent ? (
          <>
            <h2 className="text-[26px] font-bold text-ink">Forgot Password</h2>
            <p className="mt-1.5 text-[15px] leading-relaxed text-ink-muted">
              Enter your email address and we&apos;ll send you a password reset link.
            </p>

            <form className="mt-7 space-y-5" onSubmit={handleSubmit} noValidate>
              <Input
                label="Email"
                type="email"
                placeholder="Email"
                value={email}
                onChange={handleChange}
                error={error}
                autoComplete="email"
                required
              />

              <Button type="submit" loading={loading}>
                Send Reset Link
              </Button>
            </form>
          </>
        ) : (
          <div className="py-2 text-center">
            <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-brand-accent/10">
              <svg className="h-8 w-8 text-brand-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
              </svg>
            </div>
            <h2 className="mt-5 text-xl font-bold text-ink">Check your inbox</h2>
            <p className="mt-2 text-[15px] leading-relaxed text-ink-muted">
              Password reset link has been sent to <span className="font-semibold text-ink">{email}</span>.
            </p>
          </div>
        )}

        <button
          type="button"
          onClick={() => onNavigate?.("login")}
          className="focus-ring mt-7 flex w-full items-center justify-center gap-1.5 rounded text-sm font-semibold text-brand-primary hover:text-[#0F52A0]"
        >
          <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M10 19l-7-7m0 0l7-7m-7 7h18" />
          </svg>
          Back to Login
        </button>
      </Card>
    </AuthLayout>
  );
}