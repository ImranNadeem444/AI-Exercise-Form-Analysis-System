import React from "react";


export default function FeatureCard({ icon, label, delay = 0 }) {
  return (
    <div
      className="flex items-center gap-3 rounded-2xl border border-white/40 bg-white/60 px-4 py-3 opacity-0 shadow-sm backdrop-blur-sm animate-fadeUp"
      style={{ animationDelay: `${delay}ms`, animationFillMode: "forwards" }}
    >
      <span className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-xl bg-brand-accent/15 text-brand-accent">
        {icon}
      </span>
      <span className="text-sm font-semibold text-ink">{label}</span>
    </div>
  );
}
