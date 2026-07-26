import React from "react";
import { EXERCISE_ICONS } from "./exerciseIcons";
import { CameraIcon, CloudUploadIcon, ArrowLeftIcon } from "../icons";

export default function ModeSelect({ exercise, onBack, onSelectMode }) {
  const Icon = EXERCISE_ICONS[exercise.icon];

  return (
    <div className="mx-auto max-w-2xl">
      <button
        type="button"
        onClick={onBack}
        className="focus-ring mb-6 flex items-center gap-1.5 rounded-lg text-sm font-medium text-ink-muted transition-colors hover:text-brand-primary"
      >
        <ArrowLeftIcon className="h-4 w-4" />
        Choose a different exercise
      </button>

      <div className="mb-8 flex items-center gap-4 rounded-card border border-line/60 bg-surface-card p-5 shadow-soft">
        <div className="flex h-12 w-12 flex-shrink-0 items-center justify-center rounded-xl bg-brand-primary/8 text-brand-primary">
          <Icon className="h-6 w-6" />
        </div>
        <div>
          <p className="text-base font-bold text-ink">{exercise.name}</p>
          <p className="text-sm text-ink-muted">{exercise.tip}</p>
        </div>
      </div>

      <p className="mb-4 text-sm font-semibold uppercase tracking-wider text-ink-muted">
        How would you like to track this?
      </p>

      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
        <button
          type="button"
          onClick={() => onSelectMode("camera")}
          className="focus-ring group flex flex-col items-center rounded-card border border-line/60 bg-surface-card p-8 text-center shadow-soft transition-all duration-200 hover:-translate-y-0.5 hover:border-brand-primary/40 hover:shadow-softHover"
        >
          <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-primary/8 text-brand-primary transition-colors duration-200 group-hover:bg-brand-primary group-hover:text-white">
            <CameraIcon className="h-7 w-7" />
          </div>
          <p className="mt-4 text-base font-bold text-ink">Live Camera</p>
          <p className="mt-1.5 text-sm text-ink-muted">
            Get real-time form feedback as you exercise.
          </p>
        </button>

        <button
          type="button"
          onClick={() => onSelectMode("upload")}
          className="focus-ring group flex flex-col items-center rounded-card border border-line/60 bg-surface-card p-8 text-center shadow-soft transition-all duration-200 hover:-translate-y-0.5 hover:border-brand-accent/40 hover:shadow-softHover"
        >
          <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-accent/10 text-brand-accent transition-colors duration-200 group-hover:bg-brand-accent group-hover:text-white">
            <CloudUploadIcon className="h-7 w-7" />
          </div>
          <p className="mt-4 text-base font-bold text-ink">Upload Video</p>
          <p className="mt-1.5 text-sm text-ink-muted">
            Analyze a recording at your own pace.
          </p>
        </button>
      </div>
    </div>
  );
}
