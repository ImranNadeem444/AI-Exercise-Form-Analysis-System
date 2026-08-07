import React, { useState } from "react";
import AuthLayout from "../components/AuthLayout";
import Card from "../components/ui/Card";
import Input from "../components/ui/Input";
import PasswordInput from "../components/ui/PasswordInput";
import Checkbox from "../components/ui/Checkbox";
import Button from "../components/ui/Button";
import { useAuth } from "../context/AuthContext";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export default function Login({ onNavigate }) {
  const { login } = useAuth();
  const [form, setForm] = useState({ email: "", password: "" });
  const [errors, setErrors] = useState({});
  const [remember, setRemember] = useState(false);
  const [loading, setLoading] = useState(false);
  const [formError, setFormError] = useState("");

  const validate = () => {
    const next = {};
    if (!form.email) next.email = "Email is required.";
    else if (!EMAIL_RE.test(form.email)) next.email = "Enter a valid email address.";
    if (!form.password) next.password = "Password is required.";
    setErrors(next);
    return Object.keys(next).length === 0;
  };

  const handleChange = (field) => (e) => {
    setForm((f) => ({ ...f, [field]: e.target.value }));
    if (errors[field]) setErrors((er) => ({ ...er, [field]: undefined }));
    if (formError) setFormError("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    setLoading(true);
    setFormError("");
    try {
      const result = await login(form.email, form.password);
      if (!result.success) {
        setFormError(result.message);
        return;
      }
      onNavigate("dashboard");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthLayout>
      <Card>
        <h2 className="text-[26px] font-bold text-ink">Welcome Back</h2>
        <p className="mt-1.5 text-[15px] text-ink-muted">Sign in to continue.</p>

        

        {formError && (
          <div
            role="alert"
            className="mt-5 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-600"
          >
            {formError}
          </div>
        )}

        <form className="mt-7 space-y-5" onSubmit={handleSubmit} noValidate>
          <Input
            label="Email"
            type="email"
            placeholder="Email"
            value={form.email}
            onChange={handleChange("email")}
            error={errors.email}
            autoComplete="email"
            required
          />

          <div>
            <PasswordInput
              label="Password"
              placeholder="Enter your password"
              value={form.password}
              onChange={handleChange("password")}
              error={errors.password}
              autoComplete="current-password"
              required
            />
            <div className="mt-3 flex items-center justify-between">
              <Checkbox
                label="Remember me"
                checked={remember}
                onChange={(e) => setRemember(e.target.checked)}
              />
              <button
                type="button"
                onClick={() => onNavigate?.("forgot-password")}
                className="focus-ring rounded text-sm font-semibold text-brand-primary transition-colors hover:text-[#0F52A0]"
              >
                Forgot Password?
              </button>
            </div>
          </div>

          <Button type="submit" loading={loading}>
            Sign In
          </Button>
        </form>

        <div className="my-6 flex items-center gap-3">
          <div className="h-px flex-1 bg-line" />
          <span className="text-xs font-medium uppercase tracking-wide text-ink-muted">or</span>
          <div className="h-px flex-1 bg-line" />
        </div>


        <p className="mt-7 text-center text-sm text-ink-muted">
          Don&apos;t have an account?{" "}
          <button
            type="button"
            onClick={() => onNavigate?.("register")}
            className="focus-ring rounded font-semibold text-brand-primary hover:text-[#0F52A0]"
          >
            Create Account
          </button>
        </p>
      </Card>
    </AuthLayout>
  );
}
