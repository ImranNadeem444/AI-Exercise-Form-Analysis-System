import React from "react";

const TINTS = {
  accent: "bg-brand-accent/10 text-brand-accent",
  primary: "bg-brand-primary/10 text-brand-primary",
  amber: "bg-amber-100 text-amber-600",
  rose: "bg-rose-50 text-rose-500",
  slate: "bg-ink/5 text-ink-muted",
};

export default function Badge({ children, tint = "slate", icon }) {
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold ${TINTS[tint]}`}
    >
      {icon}
      {children}
    </span>
  );
}
