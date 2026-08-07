import React from "react";

import AppShell from "../../components/layout/AppShell";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";

import {
  CheckCircleIcon,
  XIcon,
  FileVideoIcon,
  CalendarIcon,
} from "../../components/icons";


export default function AnalysisDetails({
  onNavigate,
  onLogout,
  user,
  analysis,
}) {
  /*
   * If no upload was selected.
   *
   * This can happen if the browser is refreshed
   * while the user is on the analysis-details page.
   */
  if (!analysis) {
    return (
      <AppShell
        active="uploads"
        onNavigate={onNavigate}
        onLogout={onLogout}
        user={user}
        title="Analysis Details"
        subtitle="Exercise AI analysis results."
      >
        <Card className="p-6">
          <div className="text-center">
            <h2 className="text-lg font-semibold text-ink">
              No analysis selected
            </h2>

            <p className="mt-2 text-sm text-ink-muted">
              Go back to My Uploads and select a completed
              analysis.
            </p>

            <div className="mt-5">
              <Button
                fullWidth={false}
                onClick={() => onNavigate("uploads")}
              >
                Back to Uploads
              </Button>
            </div>
          </div>
        </Card>
      </AppShell>
    );
  }


  /*
   * Support both frontend-transformed names
   * and raw backend names.
   */
  const score =
    analysis.score != null
      ? Number(analysis.score)
      : 0;


  const totalReps =
    analysis.reps ??
    analysis.total_reps ??
    0;


  const correctReps =
    analysis.correctReps ??
    analysis.correct_reps ??
    0;


  const incorrectReps =
    analysis.incorrectReps ??
    analysis.incorrect_reps ??
    0;


  const feedback =
    analysis.feedback ||
    "Exercise analysis completed successfully.";


  const exerciseName =
    analysis.exercise ||
    "Exercise";


  const fileName =
    analysis.name ||
    analysis.filename ||
    "Uploaded video";


  const date =
    analysis.date ||
    analysis.uploaded_at ||
    "";


  /*
   * Simple performance label based on AI score.
   */
  let performanceLabel = "Needs Improvement";

  if (score >= 90) {
    performanceLabel = "Excellent";
  } else if (score >= 80) {
    performanceLabel = "Very Good";
  } else if (score >= 70) {
    performanceLabel = "Good";
  } else if (score >= 50) {
    performanceLabel = "Fair";
  }


  return (
    <AppShell
      active="uploads"
      onNavigate={onNavigate}
      onLogout={onLogout}
      user={user}
      title="Analysis Details"
      subtitle="Detailed AI exercise form analysis."
      action={
        <Button
          fullWidth={false}
          onClick={() => onNavigate("uploads")}
        >
          Back to Uploads
        </Button>
      }
    >
      <div className="space-y-5">

        {/* =====================================================
            VIDEO / EXERCISE INFORMATION
        ===================================================== */}

        <Card className="p-5">
          <div className="flex items-center gap-4">

            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-xl bg-brand-primary/10 text-brand-primary">
              <FileVideoIcon className="h-7 w-7" />
            </div>


            <div className="min-w-0">
              <h2 className="truncate text-base font-semibold text-ink">
                {fileName}
              </h2>

              <p className="mt-1 text-sm text-ink-muted">
                {exerciseName}
              </p>


              {date && (
                <div className="mt-2 flex items-center gap-1.5 text-xs text-ink-muted">
                  <CalendarIcon className="h-3.5 w-3.5" />

                  {date}
                </div>
              )}
            </div>

          </div>
        </Card>


        {/* =====================================================
            AI SCORE
        ===================================================== */}

        <Card className="p-6">

          <div className="flex flex-col items-center justify-center text-center">

            <p className="text-sm font-medium text-ink-muted">
              AI Form Score
            </p>


            <div className="mt-3 flex h-32 w-32 items-center justify-center rounded-full border-8 border-brand-primary/15">

              <div>
                <p className="text-3xl font-bold text-brand-primary">
                  {score.toFixed(1)}%
                </p>

                <p className="mt-1 text-xs text-ink-muted">
                  Score
                </p>
              </div>

            </div>


            <h2 className="mt-4 text-lg font-semibold text-ink">
              {performanceLabel}
            </h2>


            <p className="mt-1 max-w-lg text-sm text-ink-muted">
              Your exercise form was analyzed using pose
              estimation, repetition segmentation, range of
              motion, and reference movement comparison.
            </p>

          </div>

        </Card>


        {/* =====================================================
            REP STATISTICS
        ===================================================== */}

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">

          {/* Total Reps */}

          <Card className="p-5">
            <div className="text-center">

              <p className="text-3xl font-bold text-ink">
                {totalReps}
              </p>

              <p className="mt-1 text-sm text-ink-muted">
                Total Reps
              </p>

            </div>
          </Card>


          {/* Correct Reps */}

          <Card className="p-5">
            <div className="text-center">

              <div className="flex items-center justify-center gap-2">

                <CheckCircleIcon className="h-5 w-5 text-emerald-500" />

                <p className="text-3xl font-bold text-ink">
                  {correctReps}
                </p>

              </div>

              <p className="mt-1 text-sm text-ink-muted">
                Correct Reps
              </p>

            </div>
          </Card>


          {/* Incorrect Reps */}

          <Card className="p-5">
            <div className="text-center">

              <div className="flex items-center justify-center gap-2">

                <XIcon className="h-5 w-5 text-rose-500" />

                <p className="text-3xl font-bold text-ink">
                  {incorrectReps}
                </p>

              </div>

              <p className="mt-1 text-sm text-ink-muted">
                Incorrect Reps
              </p>

            </div>
          </Card>

        </div>


        {/* =====================================================
            REP ACCURACY
        ===================================================== */}

        <Card className="p-5">

          <h2 className="text-base font-semibold text-ink">
            Repetition Accuracy
          </h2>


          <p className="mt-1 text-sm text-ink-muted">
            Correct repetitions compared with total counted
            repetitions.
          </p>


          <div className="mt-5">

            <div className="mb-2 flex items-center justify-between">

              <span className="text-sm text-ink-muted">
                Accuracy
              </span>

              <span className="text-sm font-semibold text-ink">
                {totalReps > 0
                  ? `${(
                      (correctReps / totalReps) *
                      100
                    ).toFixed(1)}%`
                  : "0.0%"}
              </span>

            </div>


            <div className="h-3 overflow-hidden rounded-full bg-brand-primary/10">

              <div
                className="h-full rounded-full bg-brand-primary transition-all"
                style={{
                  width:
                    totalReps > 0
                      ? `${Math.min(
                          (correctReps / totalReps) *
                            100,
                          100
                        )}%`
                      : "0%",
                }}
              />

            </div>

          </div>

        </Card>


        {/* =====================================================
            AI FEEDBACK
        ===================================================== */}

        <Card className="p-5">

          <h2 className="text-base font-semibold text-ink">
            AI Feedback
          </h2>


          <p className="mt-1 text-sm text-ink-muted">
            Feedback generated from your exercise analysis.
          </p>


          <div className="mt-4 rounded-xl bg-brand-primary/5 p-4">

            <p className="text-sm leading-6 text-ink">
              {feedback}
            </p>

          </div>

        </Card>


        {/* =====================================================
            ANALYSIS SUMMARY
        ===================================================== */}

        <Card className="p-5">

          <h2 className="text-base font-semibold text-ink">
            Analysis Summary
          </h2>


          <div className="mt-4 space-y-3">

            <div className="flex items-center justify-between border-b border-line/70 pb-3">

              <span className="text-sm text-ink-muted">
                Exercise
              </span>

              <span className="text-sm font-medium text-ink">
                {exerciseName}
              </span>

            </div>


            <div className="flex items-center justify-between border-b border-line/70 pb-3">

              <span className="text-sm text-ink-muted">
                AI Score
              </span>

              <span className="text-sm font-medium text-ink">
                {score.toFixed(1)}%
              </span>

            </div>


            <div className="flex items-center justify-between border-b border-line/70 pb-3">

              <span className="text-sm text-ink-muted">
                Counted Reps
              </span>

              <span className="text-sm font-medium text-ink">
                {totalReps}
              </span>

            </div>


            <div className="flex items-center justify-between border-b border-line/70 pb-3">

              <span className="text-sm text-ink-muted">
                Correct
              </span>

              <span className="text-sm font-medium text-emerald-600">
                {correctReps}
              </span>

            </div>


            <div className="flex items-center justify-between">

              <span className="text-sm text-ink-muted">
                Incorrect
              </span>

              <span className="text-sm font-medium text-rose-600">
                {incorrectReps}
              </span>

            </div>

          </div>

        </Card>


        {/* =====================================================
            BOTTOM BUTTON
        ===================================================== */}

        <div className="flex justify-end">

          <Button
            fullWidth={false}
            onClick={() => onNavigate("uploads")}
          >
            Back to My Uploads
          </Button>

        </div>

      </div>
    </AppShell>
  );
}