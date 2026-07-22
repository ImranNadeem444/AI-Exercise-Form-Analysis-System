import React, { useEffect, useRef, useState } from "react";
import Button from "../ui/Button";
import { CameraIcon, StopIcon, CloudUploadIcon } from "../icons";

const JOINTS = [
  { x: "50%", y: "22%" },
  { x: "42%", y: "38%" },
  { x: "58%", y: "38%" },
  { x: "50%", y: "52%" },
  { x: "40%", y: "72%" },
  { x: "60%", y: "72%" },
];

export default function LiveSession({ exercise, onEnd, onUseUploadInstead }) {
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const [status, setStatus] = useState("requesting"); // requesting | granted | denied
  const [count, setCount] = useState(0);
  const [score, setScore] = useState(78);

  const isTimeBased = exercise.type === "time";

  useEffect(() => {
    let cancelled = false;

    async function requestCamera() {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
        if (cancelled) {
          stream.getTracks().forEach((t) => t.stop());
          return;
        }
        streamRef.current = stream;
        if (videoRef.current) videoRef.current.srcObject = stream;
        setStatus("granted");
      } catch (err) {
        if (!cancelled) setStatus("denied");
      }
    }

    requestCamera();

    return () => {
      cancelled = true;
      streamRef.current?.getTracks().forEach((t) => t.stop());
    };
  }, []);

  // Simulated detection loop — increments reps/seconds and drifts the form
  // score, standing in for real per-frame pose analysis.
  useEffect(() => {
    if (status !== "granted") return undefined;

    const interval = setInterval(() => {
      setCount((c) => Math.min(c + 1, exercise.target));
      setScore((s) => {
        const drift = Math.round((Math.random() - 0.5) * 10);
        return Math.max(60, Math.min(98, s + drift));
      });
    }, isTimeBased ? 1000 : 2200);

    return () => clearInterval(interval);
  }, [status, exercise.target, isTimeBased]);

  const handleEnd = () => {
    streamRef.current?.getTracks().forEach((t) => t.stop());
    onEnd({ count, score, duration: isTimeBased ? count : Math.round(count * 2.2) });
  };

  if (status === "denied") {
    return (
      <div className="mx-auto max-w-lg text-center">
        <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-rose-50 text-rose-500">
          <CameraIcon className="h-7 w-7" />
        </div>
        <h2 className="mt-4 text-lg font-bold text-ink">Camera access needed</h2>
        <p className="mt-1.5 text-sm text-ink-muted">
          We couldn't access your camera. Check your browser's permission settings, or upload a
          video instead.
        </p>
        <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:justify-center">
          <Button fullWidth={false} onClick={() => setStatus("requesting")} className="px-6">
            Try Again
          </Button>
          <Button
            fullWidth={false}
            variant="outline"
            onClick={onUseUploadInstead}
            className="gap-2 px-6"
          >
            <CloudUploadIcon className="h-4 w-4" />
            Upload Instead
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-2xl">
      <div className="relative mx-auto aspect-[4/3] w-full overflow-hidden rounded-card bg-ink shadow-soft sm:aspect-video">
        <video
          ref={videoRef}
          autoPlay
          playsInline
          muted
          className="h-full w-full object-cover"
        />

        {status === "requesting" && (
          <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 bg-ink/90 text-white">
            <CameraIcon className="h-8 w-8 animate-pulseDot" />
            <p className="text-sm font-medium">Requesting camera access…</p>
          </div>
        )}

        {status === "granted" && (
          <>
            {/* simulated pose overlay */}
            <svg className="pointer-events-none absolute inset-0 h-full w-full">
              {JOINTS.map((j, i) => (
                <circle
                  key={i}
                  cx={j.x}
                  cy={j.y}
                  r="6"
                  fill="#00BFA5"
                  opacity="0.9"
                  className="animate-pulseDot"
                  style={{ animationDelay: `${i * 0.15}s` }}
                />
              ))}
            </svg>

            <div className="absolute left-4 top-4 flex items-center gap-2 rounded-full bg-ink/70 px-3 py-1.5 text-xs font-semibold text-white backdrop-blur-sm">
              <span className="h-2 w-2 rounded-full bg-rose-500 animate-pulseDot" />
              Live
            </div>

            <div className="absolute right-4 top-4 rounded-full bg-white/95 px-3 py-1.5 text-xs font-bold text-brand-primary">
              {score}% form
            </div>

            <div className="absolute bottom-4 left-1/2 -translate-x-1/2 rounded-2xl bg-white/95 px-6 py-3 text-center shadow-soft">
              <p className="text-2xl font-bold text-ink">
                {count}
                <span className="text-sm font-medium text-ink-muted">
                  {" "}
                  / {exercise.target} {isTimeBased ? "sec" : exercise.unit}
                </span>
              </p>
            </div>
          </>
        )}
      </div>

      <p className="mt-3 text-center text-xs text-ink-muted">{exercise.tip}</p>

      <div className="mt-6 flex justify-center">
        <Button
          fullWidth={false}
          variant="outline"
          onClick={handleEnd}
          disabled={status !== "granted"}
          className="gap-2 border-rose-200 px-8 text-rose-500 hover:border-rose-300 hover:bg-rose-50"
        >
          <StopIcon className="h-4 w-4" />
          End Session
        </Button>
      </div>
    </div>
  );
}
