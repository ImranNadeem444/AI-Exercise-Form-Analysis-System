import React, { useState } from "react";
import AuthLayout from "../components/AuthLayout";
import Card from "../components/ui/Card";
import Input from "../components/ui/Input";
import PasswordInput from "../components/ui/PasswordInput";
import PasswordStrength from "../components/ui/PasswordStrength";
import Button from "../components/ui/Button";
import { useAuth } from "../context/AuthContext";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const USERNAME_RE = /^[a-zA-Z0-9_]{3,20}$/;

export default function Register({ onNavigate }) {
  const { register } = useAuth();
  const [form, setForm] = useState({
    fullName: "",
    username: "",
    email: "",
    password: "",
    confirmPassword: "",
  });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [formError, setFormError] = useState("");

  const validate = () => {
    const next = {};
    if (!form.fullName.trim()) next.fullName = "Full name is required.";
    if (!form.username) next.username = "Username is required.";
    else if (!USERNAME_RE.test(form.username))
      next.username = "3–20 characters, letters, numbers, underscore only.";
    if (!form.email) next.email = "Email is required.";
    else if (!EMAIL_RE.test(form.email)) next.email = "Enter a valid email address.";
    if (!form.password) next.password = "Password is required.";
    else if (form.password.length < 8) next.password = "Use at least 8 characters.";
    if (!form.confirmPassword) next.confirmPassword = "Please confirm your password.";
    else if (form.confirmPassword !== form.password)
      next.confirmPassword = "Passwords do not match.";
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
      const result = await register(form);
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
        <h2 className="text-[26px] font-bold text-ink">Create Account</h2>
        <p className="mt-1.5 text-[15px] text-ink-muted">
          Start tracking your form with AI-powered feedback.
        </p>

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
            label="Full Name"
            placeholder="Name"
            value={form.fullName}
            onChange={handleChange("fullName")}
            error={errors.fullName}
            autoComplete="name"
            required
          />

          <Input
            label="Username"
            placeholder="Your Username"
            value={form.username}
            onChange={handleChange("username")}
            error={errors.username}
            autoComplete="username"
            required
          />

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
              placeholder="Create a password"
              value={form.password}
              onChange={handleChange("password")}
              error={errors.password}
              autoComplete="new-password"
              required
            />
            <PasswordStrength password={form.password} />
          </div>

          <PasswordInput
            label="Confirm Password"
            placeholder="Re-enter your password"
            value={form.confirmPassword}
            onChange={handleChange("confirmPassword")}
            error={errors.confirmPassword}
            autoComplete="new-password"
            required
          />

          <Button type="submit" loading={loading}>
            Create Account
          </Button>
        </form>

        <p className="mt-7 text-center text-sm text-ink-muted">
          Already have an account?{" "}
          <button
            type="button"
            onClick={() => onNavigate?.("login")}
            className="focus-ring rounded font-semibold text-brand-primary hover:text-[#0F52A0]"
          >
            Sign In
          </button>
        </p>
      </Card>
    </AuthLayout>
  );
}
