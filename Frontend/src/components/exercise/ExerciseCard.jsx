import React from "react";
import { EXERCISE_ICONS } from "./exerciseIcons";

export default function ExerciseCard({ exercise, onSelect }) {
  const Icon = EXERCISE_ICONS[exercise.icon];

  return (
    <button
      type="button"
      onClick={() => onSelect(exercise)}
      className="focus-ring group flex flex-col items-center rounded-card border border-line/60 bg-surface-card p-6 text-center shadow-soft transition-all duration-200 hover:-translate-y-0.5 hover:shadow-softHover"
    >
      <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-primary/8 text-brand-primary transition-colors duration-200 group-hover:bg-brand-primary group-hover:text-white">
        <Icon className="h-7 w-7" />
      </div>
      <p className="mt-4 text-sm font-bold text-ink">{exercise.name}</p>
      <p className="mt-1 text-xs text-ink-muted">
        {exercise.target} {exercise.unit}
      </p>
    </button>
  );
}
