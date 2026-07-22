import React, { useMemo } from "react";

export default function PasswordStrength({ password = "" }) {
  const { score, label, color } = useMemo(() => {
    if (!password) return { score: 0, label: "", color: "bg-line" };

    let s = 0;
    if (password.length >= 8) s++;
    if (/[A-Z]/.test(password)) s++;
    if (/[0-9]/.test(password)) s++;
    if (/[^A-Za-z0-9]/.test(password)) s++;

    const levels = [
      { label: "Too weak", color: "bg-red-400" },
      { label: "Weak", color: "bg-orange-400" },
      { label: "Good", color: "bg-brand-secondary" },
      { label: "Strong", color: "bg-brand-accent" },
    ];
    const idx = Math.min(s, levels.length - 1);
    return { score: s, ...levels[idx] };
  }, [password]);

  if (!password) return null;

  return (
    <div className="mt-2" aria-live="polite">
      <div className="flex gap-1.5">
        {[0, 1, 2, 3].map((i) => (
          <div
            key={i}
            className={`h-1.5 flex-1 rounded-full transition-colors duration-300 ${
              i <= score ? color : "bg-line"
            }`}
          />
        ))}
      </div>
      <p className="mt-1 text-xs font-medium text-ink-muted">{label}</p>
    </div>
  );
}
