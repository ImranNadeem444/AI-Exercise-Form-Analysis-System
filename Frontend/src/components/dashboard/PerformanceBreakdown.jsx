import React from "react";

const TINTS = ["bg-brand-primary", "bg-brand-accent", "bg-amber-400", "bg-violet-400"];

export default function PerformanceBreakdown({ data }) {
  if (!data || data.length === 0) {
    return (
      <div className="mt-6 flex h-40 items-center justify-center rounded-xl border border-dashed border-line text-sm text-ink-muted">
        No sessions yet — your performance by exercise will show up here.
      </div>
    );
  }

  return (
    <div className="mt-7 space-y-5">
      {data.map((item, i) => (
        <div key={item.label}>
          <div className="mb-1.5 flex items-center justify-between text-sm">
            <span className="font-medium text-ink">{item.label}</span>
            <span className="font-semibold text-ink-muted">{item.score}%</span>
          </div>
          <div className="h-2.5 w-full overflow-hidden rounded-full bg-ink/5">
            <div
              className={`h-full rounded-full ${TINTS[i % TINTS.length]} transition-all duration-500`}
              style={{ width: `${item.score}%` }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}
