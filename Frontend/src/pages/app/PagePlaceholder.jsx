import React from "react";
import AppShell from "../../components/layout/AppShell";

export default function PagePlaceholder({ navKey, title, subtitle, stage, onNavigate, onLogout, user }) {
  return (
    <AppShell
      active={navKey}
      onNavigate={onNavigate}
      onLogout={onLogout}
      user={user}
      title={title}
      subtitle={subtitle}
    >
      <div className="flex min-h-[50vh] flex-col items-center justify-center rounded-card border border-dashed border-line bg-surface-card/60 px-6 py-16 text-center">
        <p className="text-sm font-semibold uppercase tracking-wider text-brand-accent">Coming in {stage}</p>
        <h2 className="mt-2 text-xl font-bold text-ink">{title}</h2>
        <p className="mt-1 max-w-sm text-sm text-ink-muted">
          This page is scaffolded in the shell already — content gets built out in {stage}.
        </p>
      </div>
    </AppShell>
  );
}
