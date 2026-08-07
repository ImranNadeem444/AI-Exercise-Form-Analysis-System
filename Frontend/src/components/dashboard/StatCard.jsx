import React from "react";
import Card from "../ui/Card";
import { TrendUpIcon, TrendDownIcon } from "../icons";

const TINTS = {
  primary: "bg-brand-primary/10 text-brand-primary",
  accent: "bg-brand-accent/10 text-brand-accent",
  amber: "bg-amber-100 text-amber-600",
  violet: "bg-violet-100 text-violet-600",
};

export default function StatCard({ icon, label, value, tint = "primary", trend }) {
  const isUp = trend?.direction === "up";
  const isDown = trend?.direction === "down";

  return (
    <Card className="group flex h-full items-center justify-center p-6 transition-all duration-200 hover:-translate-y-0.5 hover:shadow-softHover">
      <div className="flex flex-col items-center text-center">
        <div
          className={`flex h-11 w-11 items-center justify-center rounded-xl transition-transform duration-200 group-hover:scale-105 ${TINTS[tint]}`}
        >
          {icon}
        </div>

        <p className="mt-5 text-3xl font-bold text-ink">{value}</p>
        <p className="mt-1 text-sm text-ink-muted">{label}</p>

        {trend && (
          <span
            className={`mt-2.5 inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-semibold ${
              isUp
                ? "bg-brand-accent/10 text-brand-accent"
                : isDown
                ? "bg-rose-50 text-rose-500"
                : "bg-ink/5 text-ink-muted"
            }`}
          >
            {isUp && <TrendUpIcon className="h-3 w-3" />}
            {isDown && <TrendDownIcon className="h-3 w-3" />}
            {trend.label}
          </span>
        )}
      </div>
    </Card>
  );
}