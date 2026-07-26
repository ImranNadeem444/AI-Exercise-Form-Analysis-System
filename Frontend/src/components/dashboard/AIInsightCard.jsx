import React from "react";
import Card from "../ui/Card";
import Badge from "../ui/Badge";
import { SparkleIcon, TrendUpIcon, TrendDownIcon } from "../icons";

export default function AIInsightCard({ bestExercise, worstExercise, scoreTrend, totalSessions }) {
  if (!totalSessions) {
    return (
      <Card className="p-6">
        <div className="flex items-center gap-2.5">
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-accent/10 text-brand-accent">
            <SparkleIcon className="h-4.5 w-4.5" />
          </span>
          <div>
            <h3 className="text-base font-bold text-ink">AI Insights</h3>
            <p className="text-sm text-ink-muted">Coaching notes from your session data</p>
          </div>
        </div>
        <p className="mt-5 text-sm text-ink-muted">
          Complete a session and your personalized form insights will appear here.
        </p>
      </Card>
    );
  }

  const insights = [];

  if (bestExercise) {
    insights.push({
      tint: "accent",
      icon: <TrendUpIcon className="h-3.5 w-3.5" />,
      text: `${bestExercise.label} form is your strongest, averaging ${bestExercise.score}%.`,
    });
  }
  if (worstExercise && worstExercise.label !== bestExercise?.label) {
    insights.push({
      tint: "amber",
      icon: <TrendDownIcon className="h-3.5 w-3.5" />,
      text: `${worstExercise.label} is trailing at ${worstExercise.score}% — a good focus for your next session.`,
    });
  }
  insights.push({
    tint: scoreTrend.direction === "down" ? "rose" : "primary",
    icon: <SparkleIcon className="h-3.5 w-3.5" />,
    text:
      scoreTrend.direction === "up"
        ? "Your form score is trending upward across recent sessions."
        : scoreTrend.direction === "down"
        ? "Your form score has dipped slightly — consider slowing your tempo."
        : "Your form score has held steady across recent sessions.",
  });

  return (
    <Card className="p-6">
      <div className="flex items-center gap-2.5">
        <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-accent/10 text-brand-accent">
          <SparkleIcon className="h-4.5 w-4.5" />
        </span>
        <div>
          <h3 className="text-base font-bold text-ink">AI Insights</h3>
          <p className="text-sm text-ink-muted">Coaching notes from your session data</p>
        </div>
      </div>

      <ul className="mt-5 space-y-3">
        {insights.map((item, i) => (
          <li key={i} className="flex items-start gap-3 rounded-xl bg-surface-bg px-4 py-3">
            <Badge tint={item.tint} icon={item.icon} />
            <span className="text-sm leading-relaxed text-ink">{item.text}</span>
          </li>
        ))}
      </ul>

      {worstExercise && (
        <p className="mt-4 text-xs text-ink-muted">
          Recommended focus: <span className="font-semibold text-ink">{worstExercise.label}</span>
        </p>
      )}
    </Card>
  );
}
