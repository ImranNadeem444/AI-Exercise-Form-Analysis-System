import React from "react";
import Button from "./Button";

export default function EmptyState({ icon, title, description, actionLabel, onAction }) {
  return (
    <div className="flex min-h-[40vh] flex-col items-center justify-center rounded-card border border-dashed border-line bg-surface-card/60 px-6 py-16 text-center">
      {icon && (
        <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-primary/8 text-brand-primary">
          {icon}
        </div>
      )}
      <h2 className="mt-4 text-lg font-bold text-ink">{title}</h2>
      {description && (
        <p className="mt-1.5 max-w-sm text-sm text-ink-muted">{description}</p>
      )}
      {actionLabel && (
        <Button fullWidth={false} onClick={onAction} className="mt-6 gap-2 px-6">
          {actionLabel}
        </Button>
      )}
    </div>
  );
}
