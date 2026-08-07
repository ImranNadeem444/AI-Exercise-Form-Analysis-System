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
        Select Tracking Mode
      </p>

      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
        <button
          type="button"
          onClick={() => onSelectMode("camera")}
          className="focus-ring group flex flex-col items-center rounded-card border-2 border-brand-primary bg-surface-card p-8 text-center shadow-soft transition-all duration-200 hover:-translate-y-0.5 hover:shadow-softHover"
        >
          <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-primary text-white transition-colors duration-200">
            <CameraIcon className="h-7 w-7" />
          </div>
          <p className="mt-4 text-base font-bold text-ink">Live Webcam (Active)</p>
          <p className="mt-1.5 text-sm text-ink-muted">
            Get real-time pose tracking, rep counting, and DTW reference feedback.
          </p>
        </button>

        <button
          type="button"
          onClick={() => onSelectMode("camera")}
          className="focus-ring group flex flex-col items-center rounded-card border border-line/60 bg-surface-card p-8 text-center shadow-soft opacity-80 transition-all duration-200 hover:-translate-y-0.5 hover:border-brand-primary/40 hover:shadow-softHover"
        >
          <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-slate-100 text-slate-500">
            <CloudUploadIcon className="h-7 w-7" />
          </div>
          <p className="mt-4 text-base font-bold text-ink">Upload Video</p>
          <p className="mt-1.5 text-sm text-ink-muted">
            (Redirects to Live Webcam session)
          </p>
        </button>
      </div>
    </div>
  );
}
