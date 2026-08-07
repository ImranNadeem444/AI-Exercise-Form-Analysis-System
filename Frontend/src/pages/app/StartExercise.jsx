import React, { useState } from "react";
import AppShell from "../../components/layout/AppShell";
import ExerciseCard from "../../components/exercise/ExerciseCard";
import ModeSelect from "../../components/exercise/ModeSelect";
import LiveSession from "../../components/exercise/LiveSession";
import SessionSummary from "../../components/exercise/SessionSummary";
import { useAppData } from "../../context/AppDataContext";

const STEP = {
  SELECT_EXERCISE: "select-exercise",
  SELECT_MODE: "select-mode",
  LIVE_SESSION: "live-session",
  SUMMARY: "summary",
};

const TITLES = {
  [STEP.SELECT_EXERCISE]: {
    title: "Start Exercise",
    subtitle: "Choose an exercise to begin a guided, AI-tracked session.",
  },
  [STEP.SELECT_MODE]: {
    title: "Choose Tracking Mode",
    subtitle: "Live camera feedback or analyze a video after the fact.",
  },
  [STEP.LIVE_SESSION]: {
    title: "Live Session",
    subtitle: "Stay in frame — we're tracking your form in real time.",
  },
  [STEP.SUMMARY]: {
    title: "Session Summary",
    subtitle: "Here's how that session went.",
  },
};

export default function StartExercise({ onNavigate, onLogout, user }) {
  const [step, setStep] = useState(STEP.SELECT_EXERCISE);
  const [exercise, setExercise] = useState(null);
  const [result, setResult] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [error, setError] = useState("");
  const { exercises, startSession, finishSession } = useAppData();

  const handleSelectExercise = (ex) => {
    setExercise(ex);
    setStep(STEP.SELECT_MODE);
  };

  const handleSelectMode = async (mode) => {
    if (mode === "upload") {
      onNavigate("upload-video");
      return;
    }
    setError("");
    try {
      const session = await startSession(exercise);
      setSessionId(session.id);
      setStep(STEP.LIVE_SESSION);
    } catch (err) {
      setError(err.message || "Could not start session.");
    }
  };

  const handleEndSession = async (sessionResult) => {
    try {
      await finishSession(sessionId, exercise, sessionResult);
      setResult(sessionResult);
      setStep(STEP.SUMMARY);
    } catch (err) {
      setError("Could not save session. Please try again.");
    }
  };

  const handleDoAnother = () => {
    setExercise(null);
    setResult(null);
    setSessionId(null);
    setStep(STEP.SELECT_EXERCISE);
  };

  const { title, subtitle } = TITLES[step];

  return (
    <AppShell
      active="start-exercise"
      onNavigate={onNavigate}
      onLogout={onLogout}
      user={user}
      title={title}
      subtitle={subtitle}
    >
      {error && (
        <div role="alert" className="mb-5 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-600">
          {error}
        </div>
      )}

      {step === STEP.SELECT_EXERCISE && (
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 xl:grid-cols-4">
          {exercises.map((ex) => (
            <ExerciseCard key={ex.id} exercise={ex} onSelect={handleSelectExercise} />
          ))}
        </div>
      )}

      {step === STEP.SELECT_MODE && exercise && (
        <ModeSelect
          exercise={exercise}
          onBack={() => setStep(STEP.SELECT_EXERCISE)}
          onSelectMode={handleSelectMode}
        />
      )}

      {step === STEP.LIVE_SESSION && exercise && (
        <LiveSession
          exercise={exercise}
          onEnd={handleEndSession}
          onUseUploadInstead={() => onNavigate("upload-video")}
        />
      )}

      {step === STEP.SUMMARY && exercise && result && (
        <SessionSummary
          exercise={exercise}
          result={result}
          onDoAnother={handleDoAnother}
          onViewReports={() => onNavigate("reports")}
          onGoDashboard={() => onNavigate("dashboard")}
        />
      )}
    </AppShell>
  );
}