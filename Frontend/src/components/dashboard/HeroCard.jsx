import React from "react";
import { SparkleIcon } from "../icons";

const TODAY = new Date().toLocaleDateString("en-US", {
  weekday: "long",
  month: "long",
  day: "numeric",
});

export default function HeroCard({ name, stats }) {
  const { totalSessions, averageScore, weeklySessions, weeklyGoal, scoreTrend } = stats;
  const goalPct = Math.min(100, Math.round((weeklySessions / weeklyGoal) * 100));

  const summary = totalSessions
    ? `You've logged ${weeklySessions} session${weeklySessions === 1 ? "" : "s"} this week at a ${averageScore}% average form score${
        scoreTrend.direction === "up"
          ? ", trending up — nice momentum."
          : scoreTrend.direction === "down"
          ? ". Form dipped slightly — a slower rep pace should help."
          : ". Consistent as ever."
      }`
    : "No sessions logged yet — start your first exercise to see your progress here.";

  return (
    <div className="relative overflow-hidden rounded-card border border-line/60 bg-gradient-to-br from-brand-primary via-brand-primary to-[#0F3D80] p-7 text-white shadow-soft sm:p-9">
      {/* soft decorative glow, purely visual */}
      <div className="pointer-events-none absolute -right-16 -top-16 h-56 w-56 rounded-full bg-white/10 blur-3xl" />
      <div className="pointer-events-none absolute -bottom-20 left-10 h-48 w-48 rounded-full bg-brand-accent/20 blur-3xl" />

      <div className="relative flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
        <div className="max-w-xl">
          <p className="text-sm font-medium text-white/70">{TODAY}</p>
          <h2 className="mt-1 text-2xl font-bold sm:text-3xl">Welcome back, {name?.split(" ")[0] || "there"}</h2>

          <div className="mt-4 flex items-start gap-2.5 rounded-xl bg-white/10 px-4 py-3 backdrop-blur-sm">
            <SparkleIcon className="mt-0.5 h-4 w-4 flex-shrink-0 text-brand-accent" />
            <p className="text-sm leading-relaxed text-white/90">{summary}</p>
          </div>
        </div>

        <div className="w-full max-w-xs flex-shrink-0 rounded-xl bg-white/10 p-5 backdrop-blur-sm">
          <div className="flex items-center justify-between text-sm">
            <span className="font-semibold">Weekly goal</span>
            <span className="text-white/80">
              {weeklySessions}/{weeklyGoal} sessions
            </span>
          </div>
          <div className="mt-3 h-2.5 w-full overflow-hidden rounded-full bg-white/20">
            <div
              className="h-full rounded-full bg-brand-accent transition-all duration-500"
              style={{ width: `${goalPct}%` }}
            />
          </div>
          <p className="mt-2 text-xs text-white/70">
            {goalPct >= 100 ? "Goal reached — great work this week." : `${100 - goalPct}% to go`}
          </p>
        </div>
      </div>
    </div>
  );
}
