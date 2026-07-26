import React, { useState, useEffect } from "react";
import AppShell from "../../components/layout/AppShell";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import PasswordInput from "../../components/ui/PasswordInput";
import { PencilIcon, MailIcon, PhoneIcon, CheckCircleIcon } from "../../components/icons";
import { useAuth } from "../../context/AuthContext";
import apiClient from "../../api/client";
import { getErrorMessage } from "../../api/getErrorMessage";

export default function Profile({ onNavigate, onLogout, user }) {
  const { updateProfile } = useAuth();
  const [form, setForm] = useState({
    name: user?.name || "",
    email: user?.email || "",
    phone: user?.phone || "",
  });
  const [passwords, setPasswords] = useState({ current: "", next: "", confirm: "" });
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const [pwError, setPwError] = useState("");
  const [pwSaved, setPwSaved] = useState(false);
  const [pwSaving, setPwSaving] = useState(false);

  useEffect(() => {
    setForm({
      name: user?.name || "",
      email: user?.email || "",
      phone: user?.phone || "",
    });
  }, [user]);

  const update = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }));
  const updatePw = (key) => (e) => setPasswords((p) => ({ ...p, [key]: e.target.value }));

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      const result = await updateProfile({ fullName: form.name, email: form.email, phone: form.phone });
      if (!result.success) {
        setError(result.message);
        return;
      }
      setSaved(true);
      setTimeout(() => setSaved(false), 2500);
    } finally {
      setSaving(false);
    }
  };

  const handlePasswordSave = async (e) => {
    e.preventDefault();
    setPwError("");

    if (!passwords.current || !passwords.next || !passwords.confirm) {
      setPwError("Fill in all three password fields.");
      return;
    }
    if (passwords.next.length < 8) {
      setPwError("New password must be at least 8 characters.");
      return;
    }
    if (passwords.next !== passwords.confirm) {
      setPwError("Passwords do not match.");
      return;
    }

    setPwSaving(true);
    try {
      await apiClient.put("/auth/change-password", {
        current_password: passwords.current,
        new_password: passwords.next,
        confirm_password: passwords.confirm,
      });
      setPasswords({ current: "", next: "", confirm: "" });
      setPwSaved(true);
      setTimeout(() => setPwSaved(false), 2500);
    } catch (err) {
      setPwError(getErrorMessage(err, "Could not change password."));
    } finally {
      setPwSaving(false);
    }
  };

  return (
    <AppShell
      active="profile"
      onNavigate={onNavigate}
      onLogout={onLogout}
      user={user}
      title="My Profile"
      subtitle="Manage your account details."
    >
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
        <Card className="flex flex-col items-center p-8 text-center lg:col-span-1">
          <div className="relative">
            <div className="flex h-24 w-24 items-center justify-center rounded-full bg-brand-primary text-3xl font-bold text-white">
              {(form.name?.[0] || "U").toUpperCase()}
            </div>
            <button
              type="button"
              aria-label="Change photo"
              className="focus-ring absolute -bottom-1 -right-1 flex h-8 w-8 items-center justify-center rounded-full bg-surface-card text-brand-primary shadow-soft ring-1 ring-line/70 transition-colors hover:bg-brand-primary/8"
            >
              <PencilIcon className="h-3.5 w-3.5" />
            </button>
          </div>
          <p className="mt-4 text-lg font-bold text-ink">{form.name}</p>
          <p className="text-sm text-ink-muted">{user?.role || "Member"}</p>

          <div className="mt-6 w-full space-y-2.5 border-t border-line/70 pt-5 text-left">
            <div className="flex items-center gap-2.5 text-sm text-ink-muted">
              <MailIcon className="h-4 w-4 flex-shrink-0" />
              <span className="truncate">{form.email}</span>
            </div>
            <div className="flex items-center gap-2.5 text-sm text-ink-muted">
              <PhoneIcon className="h-4 w-4 flex-shrink-0" />
              <span className="truncate">{form.phone}</span>
            </div>
          </div>
        </Card>

        <div className="space-y-5 lg:col-span-2">
          <Card className="p-6 sm:p-8">
            <h3 className="text-base font-bold text-ink">Account Details</h3>
            <p className="text-sm text-ink-muted">Update your personal information.</p>

            {error && (
              <div role="alert" className="mt-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-600">
                {error}
              </div>
            )}

            <div className="mt-6 grid grid-cols-1 gap-5 sm:grid-cols-2">
              <Input label="Full Name" value={form.name} onChange={update("name")} required />
              <Input label="Email Address" type="email" value={form.email} onChange={update("email")} required />
              <Input label="Phone Number" value={form.phone} onChange={update("phone")} />
            </div>

            <div className="mt-6 flex items-center justify-end gap-3">
              {saved && (
                <span className="flex items-center gap-1.5 text-sm font-medium text-brand-accent">
                  <CheckCircleIcon className="h-4 w-4" />
                  Saved
                </span>
              )}
              <Button fullWidth={false} onClick={handleSave} loading={saving} className="px-8">
                Save Changes
              </Button>
            </div>
          </Card>

          <Card className="p-6 sm:p-8">
            <h3 className="text-base font-bold text-ink">Change Password</h3>
            <p className="text-sm text-ink-muted">Leave blank to keep your current password.</p>

            {pwError && (
              <div role="alert" className="mt-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-600">
                {pwError}
              </div>
            )}

            <div className="mt-6 grid grid-cols-1 gap-5 sm:grid-cols-2">
              <div className="sm:col-span-2">
                <PasswordInput
                  label="Current Password"
                  value={passwords.current}
                  onChange={updatePw("current")}
                  autoComplete="current-password"
                />
              </div>
              <PasswordInput
                label="New Password"
                value={passwords.next}
                onChange={updatePw("next")}
                autoComplete="new-password"
              />
              <PasswordInput
                label="Confirm New Password"
                value={passwords.confirm}
                onChange={updatePw("confirm")}
                autoComplete="new-password"
              />
            </div>

            <div className="mt-6 flex items-center justify-end gap-3">
              {pwSaved && (
                <span className="flex items-center gap-1.5 text-sm font-medium text-brand-accent">
                  <CheckCircleIcon className="h-4 w-4" />
                  Password updated
                </span>
              )}
              <Button fullWidth={false} onClick={handlePasswordSave} loading={pwSaving} className="px-8">
                Update Password
              </Button>
            </div>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}