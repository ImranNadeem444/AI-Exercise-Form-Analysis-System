import React from "react";
import AppShell from "../../components/layout/AppShell";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Badge from "../../components/ui/Badge";
import EmptyState from "../../components/ui/EmptyState";

import {
  UploadCloudIcon,
  VideoPlusIcon,
} from "../../components/layout/navIcons";

import {
  FileVideoIcon,
  CheckCircleIcon,
  LoaderIcon,
  TrashIcon,
  EyeIcon,
  CalendarIcon,
  XIcon,
} from "../../components/icons";

import { useAppData } from "../../context/AppDataContext";


const STATUS_MAP = {
  completed: {
    label: "Analyzed",
    tint: "accent",
    icon: <CheckCircleIcon className="h-3.5 w-3.5" />,
  },

  analyzed: {
    label: "Analyzed",
    tint: "accent",
    icon: <CheckCircleIcon className="h-3.5 w-3.5" />,
  },

  processing: {
    label: "Processing",
    tint: "amber",
    icon: <LoaderIcon className="h-3.5 w-3.5 animate-spin" />,
  },

  pending: {
    label: "Pending",
    tint: "slate",
    icon: <LoaderIcon className="h-3.5 w-3.5" />,
  },

  failed: {
    label: "Failed",
    tint: "rose",
    icon: <XIcon className="h-3.5 w-3.5" />,
  },

  unknown: {
    label: "Unknown",
    tint: "slate",
    icon: <XIcon className="h-3.5 w-3.5" />,
  },
};


const FALLBACK_STATUS = STATUS_MAP.unknown;


export default function Uploads({
  onNavigate,
  onLogout,
  user,
  onViewAnalysis,
}) {
  const { uploads, deleteUpload } = useAppData();

  console.log("Uploads from AppDataContext:", uploads);


  const handleDelete = async (id) => {
    try {
      await deleteUpload(id);
    } catch (err) {
      console.error("Delete failed:", err);
    }
  };


  const handleView = (upload) => {
    if (onViewAnalysis) {
      onViewAnalysis(upload);
      return;
    }

    console.error(
      "onViewAnalysis was not provided to Uploads component."
    );
  };


  return (
    <AppShell
      active="uploads"
      onNavigate={onNavigate}
      onLogout={onLogout}
      user={user}
      title="My Uploads"
      subtitle="Videos you've uploaded for analysis."
      action={
        <Button
          fullWidth={false}
          onClick={() => onNavigate("upload-video")}
          className="gap-2"
        >
          <VideoPlusIcon className="h-4 w-4" />
          Upload Video
        </Button>
      }
    >
      {uploads.length === 0 ? (
        <EmptyState
          icon={<UploadCloudIcon className="h-6 w-6" />}
          title="No uploads yet"
          description="Upload a workout video and we'll run AI form analysis on it."
          actionLabel="Upload Video"
          onAction={() => onNavigate("upload-video")}
        />
      ) : (
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-3">
          {uploads.map((u) => {
            /*
             * Get analysis status.
             *
             * Supports both raw backend data and
             * transformed AppDataContext data.
             */
            const rawStatus =
              u.analysis_status ||
              u.analysisStatus ||
              u.status ||
              "unknown";

            const normalizedStatus =
              String(rawStatus).toLowerCase();

            const status =
              STATUS_MAP[normalizedStatus] ||
              FALLBACK_STATUS;


            /*
             * AI RESULTS
             *
             * Supports BOTH naming formats.
             *
             * AppDataContext:
             * reps
             * correctReps
             * incorrectReps
             *
             * Backend:
             * total_reps
             * correct_reps
             * incorrect_reps
             */

            const score =
              u.score != null
                ? Number(u.score)
                : null;

            const totalReps =
              u.reps ??
              u.total_reps ??
              0;

            const correctReps =
              u.correctReps ??
              u.correct_reps ??
              0;

            const incorrectReps =
              u.incorrectReps ??
              u.incorrect_reps ??
              0;


            return (
              <Card
                key={u.id}
                className="p-5"
              >
                {/* Video placeholder */}

                <div className="flex h-32 items-center justify-center rounded-xl bg-brand-primary/5 text-brand-primary">
                  <FileVideoIcon className="h-9 w-9" />
                </div>


                {/* File name + status */}

                <div className="mt-4 flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <p className="truncate text-sm font-semibold text-ink">
                      {u.name}
                    </p>

                    <p className="mt-0.5 text-xs text-ink-muted">
                      {u.exercise}

                      {u.size
                        ? ` · ${u.size}`
                        : ""}
                    </p>
                  </div>


                  <Badge
                    tint={status.tint}
                    icon={status.icon}
                  >
                    {status.label}
                  </Badge>
                </div>


                {/* Upload date */}

                <div className="mt-3 flex items-center gap-1.5 text-xs text-ink-muted">
                  <CalendarIcon className="h-3.5 w-3.5" />

                  {u.date}
                </div>


                {/* AI ANALYSIS RESULT */}

                {normalizedStatus === "completed" && (
                  <div className="mt-4 rounded-lg bg-brand-primary/5 p-3">

                    {/* Score */}

                    <div className="flex items-center justify-between">
                      <span className="text-xs text-ink-muted">
                        AI Score
                      </span>

                      <span className="text-sm font-semibold text-ink">
                        {score !== null
                          ? `${score.toFixed(1)}%`
                          : "N/A"}
                      </span>
                    </div>


                    {/* Repetition statistics */}

                    <div className="mt-3 grid grid-cols-3 gap-2 text-center">

                      {/* Total reps */}

                      <div>
                        <p className="text-sm font-semibold text-ink">
                          {totalReps}
                        </p>

                        <p className="text-[11px] text-ink-muted">
                          Reps
                        </p>
                      </div>


                      {/* Correct reps */}

                      <div>
                        <p className="text-sm font-semibold text-ink">
                          {correctReps}
                        </p>

                        <p className="text-[11px] text-ink-muted">
                          Correct
                        </p>
                      </div>


                      {/* Incorrect reps */}

                      <div>
                        <p className="text-sm font-semibold text-ink">
                          {incorrectReps}
                        </p>

                        <p className="text-[11px] text-ink-muted">
                          Incorrect
                        </p>
                      </div>

                    </div>


                    {/* AI Feedback */}

                    {u.feedback && (
                      <div className="mt-3 border-t border-line/70 pt-3">
                        <p className="text-[11px] text-ink-muted">
                          AI Feedback
                        </p>

                        <p className="mt-1 text-xs text-ink">
                          {u.feedback}
                        </p>
                      </div>
                    )}
                  </div>
                )}


                {/* Processing */}

                {normalizedStatus === "processing" && (
                  <div className="mt-4 rounded-lg bg-amber-50 p-3">
                    <p className="text-xs text-amber-700">
                      AI is analyzing your exercise video...
                    </p>
                  </div>
                )}


                {/* Failed */}

                {normalizedStatus === "failed" && (
                  <div className="mt-4 rounded-lg bg-rose-50 p-3">
                    <p className="text-xs text-rose-600">
                      {u.feedback ||
                        "AI analysis failed. Please try again."}
                    </p>
                  </div>
                )}


                {/* Actions */}

                <div className="mt-4 flex items-center gap-2 border-t border-line/70 pt-4">

                  {/* View Analysis */}

                  <button
                    type="button"
                    onClick={() => handleView(u)}
                    disabled={
                      normalizedStatus !== "completed" &&
                      normalizedStatus !== "analyzed"
                    }
                    className="focus-ring flex flex-1 items-center justify-center gap-1.5 rounded-lg py-2 text-sm font-medium text-brand-primary transition-colors hover:bg-brand-primary/8 disabled:cursor-not-allowed disabled:opacity-40"
                  >
                    <EyeIcon className="h-4 w-4" />

                    View
                  </button>


                  {/* Delete */}

                  <button
                    type="button"
                    aria-label={`Delete ${u.name}`}
                    onClick={() => handleDelete(u.id)}
                    className="focus-ring rounded-lg p-2 text-ink-muted transition-colors hover:bg-rose-50 hover:text-rose-500"
                  >
                    <TrashIcon className="h-4 w-4" />
                  </button>

                </div>
              </Card>
            );
          })}
        </div>
      )}
    </AppShell>
  );
}