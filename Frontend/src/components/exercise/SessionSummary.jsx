import React from "react";
import Card from "../ui/Card";
import Button from "../ui/Button";
import { EXERCISE_ICONS } from "./exerciseIcons";
import { CheckCircleIcon, ClockIcon, RepsIcon } from "../icons";

function scoreTint(score) {
  if (score >= 85) return { text: "text-brand-accent", bg: "bg-brand-accent/10" };
  if (score >= 65) return { text: "text-amber-600", bg: "bg-amber-100" };
  return { text: "text-rose-500", bg: "bg-rose-50" };
}

export default function SessionSummary({ exercise, result, onDoAnother, onViewReports, onGoDashboard }) {
  const Icon = EXERCISE_ICONS[exercise.icon];
  const tint = scoreTint(result.score);
  const isTimeBased = exercise.type === "time";

  return (
    <div className="mx-auto max-w-lg text-center">
      <div className={`mx-auto flex h-16 w-16 items-center justify-center rounded-2xl ${tint.bg} ${tint.text}`}>
        <CheckCircleIcon className="h-8 w-8" />
      </div>
      <h2 className="mt-4 text-xl font-bold text-ink">Session Complete</h2>
      <p className="mt-1 text-sm text-ink-muted">
        Nice work on your {exercise.name.toLowerCase()} session.
      </p>

      <Card className="mt-6 p-6">
        <div className="flex items-center justify-center gap-3">
          <div className={`flex h-11 w-11 items-center justify-center rounded-xl ${tint.bg} ${tint.text}`}>
            <Icon className="h-5 w-5" />
          </div>
          <p className="text-lg font-bold text-ink">{exercise.name}</p>
        </div>

        <div className="mt-6 grid grid-cols-2 gap-4 border-t border-line/70 pt-6">
          <div>
            <p className={`text-3xl font-bold ${tint.text}`}>{result.score}%</p>
            <p className="mt-1 text-xs text-ink-muted">Form Score</p>
          </div>
          <div>
            <p className="text-3xl font-bold text-ink">{result.count}</p>
            <p className="mt-1 text-xs text-ink-muted">
              {isTimeBased ? "Seconds Held" : "Reps Completed"}
            </p>
          </div>
        </div>

        <div className="mt-5 flex items-center justify-center gap-1.5 text-xs text-ink-muted">
          <ClockIcon className="h-3.5 w-3.5" />
          Total time: {result.duration}s
        </div>
      </Card>

      <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:justify-center">
        <Button fullWidth={false} onClick={onViewReports} className="gap-2 px-6">
          <RepsIcon className="h-4 w-4" />
          View in Reports
        </Button>
        <Button fullWidth={false} variant="outline" onClick={onDoAnother} className="px-6">
          Do Another Exercise
        </Button>
      </div>
      <button
        type="button"
        onClick={onGoDashboard}
        className="focus-ring mt-4 rounded-lg text-sm font-medium text-ink-muted transition-colors hover:text-brand-primary"
      >
        Back to Dashboard
      </button>
    </div>
  );
}
