import React, { useEffect, useRef, useState } from "react";
import Button from "../ui/Button";
import { CameraIcon, StopIcon, CloudUploadIcon } from "../icons";

const CONNECTIONS = [
  ["left_shoulder", "left_elbow"],
  ["left_elbow", "left_wrist"],
  ["right_shoulder", "right_elbow"],
  ["right_elbow", "right_wrist"],
  ["left_shoulder", "right_shoulder"],
  ["left_shoulder", "left_hip"],
  ["right_shoulder", "right_hip"],
  ["left_hip", "right_hip"],
];

export default function LiveSession({
  exercise,
  onEnd,
  onUseUploadInstead,
}) {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const streamRef = useRef(null);
  const socketRef = useRef(null);
  const sendingRef = useRef(false);
  const lastSendTimeRef = useRef(0);

  const [status, setStatus] = useState("requesting");
  const [socketStatus, setSocketStatus] = useState("connecting");

  const [count, setCount] = useState(0);
  const [score, setScore] = useState(0);

  const [angle, setAngle] = useState(null);
  const [stage, setStage] = useState(null);
  const [activeArm, setActiveArm] = useState(null);

  const [feedback, setFeedback] = useState(
    "Position yourself in front of the camera."
  );

  const [poseDetected, setPoseDetected] = useState(false);
  const [landmarks, setLandmarks] = useState({});

  // DTW RESULT STATES
  const [repResult, setRepResult] = useState(null);
  const [dtwDeviation, setDtwDeviation] = useState(null);
  const [correctReps, setCorrectReps] = useState(0);
  const [incorrectReps, setIncorrectReps] = useState(0);

  const isTimeBased = exercise?.type === "time";

  // =====================================================
  // CAMERA
  // =====================================================

  useEffect(() => {
    let cancelled = false;

    async function requestCamera() {
      try {
        setStatus("requesting");

        const stream = await navigator.mediaDevices.getUserMedia({
          video: {
            width: { ideal: 640 },
            height: { ideal: 480 },
            facingMode: "user",
          },
          audio: false,
        });

        if (cancelled) {
          stream.getTracks().forEach((track) => track.stop());
          return;
        }

        streamRef.current = stream;

        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          await videoRef.current.play();
        }

        setStatus("granted");
      } catch (error) {
        console.error("Camera error:", error);

        if (!cancelled) {
          setStatus("denied");
        }
      }
    }

    requestCamera();

    return () => {
      cancelled = true;

      streamRef.current
        ?.getTracks()
        .forEach((track) => track.stop());
    };
  }, []);

  // =====================================================
  // WEBSOCKET
  // =====================================================

  useEffect(() => {
    if (status !== "granted") {
      return undefined;
    }

    let closedByCleanup = false;

    const socket = new WebSocket(
      "ws://127.0.0.1:8000/ws/live-feedback"
    );

    socketRef.current = socket;
    setSocketStatus("connecting");

    socket.onopen = () => {
      console.log("Live AI WebSocket connected");

      setSocketStatus("connected");

      setFeedback(
        "AI connected. Start with your arm fully extended."
      );
    };

    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        const type = data.type;

        // ===============================================
        // PER-FRAME / CALIBRATION / REP UPDATES
        // ===============================================

        if (
          type === "status" ||
          type === "live" ||
          type === "calibration" ||
          type === "rep_complete"
        ) {
          if (typeof data.pose_detected === "boolean") {
            setPoseDetected(data.pose_detected);
          }

          if (typeof data.count === "number") {
            setCount(data.count);
          }

          if (typeof data.score === "number") {
            setScore(Math.round(data.score));
          }

          if (typeof data.angle === "number") {
            setAngle(data.angle);
          }

          if (data.active_arm !== undefined) {
            setActiveArm(data.active_arm);
          }

          if (data.feedback) {
            setFeedback(data.feedback);
          }

          if (data.landmarks) {
            setLandmarks(data.landmarks);
          }

          if (typeof data.dtw_score === "number") {
            setDtwDeviation(data.dtw_score);
          }

          if (typeof data.calibrating === "boolean") {
            setStage(data.calibrating ? "Calibrating" : "Tracking");
          }
        }

        // ===============================================
        // COMPLETE REP -> CORRECT / INCORRECT BREAKDOWN
        // ===============================================

        if (type === "rep_complete") {
          console.log("DTW REP RESULT:", data);

          const wasGoodRep = data.feedback === "Good form";

          setRepResult(wasGoodRep ? "Correct" : "Needs work");

          if (wasGoodRep) {
            setCorrectReps((prev) => prev + 1);
          } else {
            setIncorrectReps((prev) => prev + 1);
          }
        }

        // ===============================================
        // BACKEND ERROR
        // ===============================================

        if (type === "error") {
          console.error("Live AI error:", data.message);

          setFeedback(
            data.message || "Live AI analysis error."
          );
        }

        // ===============================================
        // SESSION ENDED
        // ===============================================

        if (type === "ended") {
          if (typeof data.count === "number") {
            setCount(data.count);
          }

          if (typeof data.score === "number") {
            setScore(Math.round(data.score));
          }
        }
      } catch (error) {
        console.error("Invalid WebSocket message:", error);
      } finally {
        sendingRef.current = false;
      }
    };

    socket.onerror = (error) => {
      console.error("WebSocket error:", error);

      sendingRef.current = false;
      setSocketStatus("error");

      setFeedback("Could not connect to live AI.");
    };

    socket.onclose = () => {
      sendingRef.current = false;

      if (!closedByCleanup) {
        setSocketStatus("disconnected");
      }

      console.log("Live AI WebSocket closed");
    };

    return () => {
      closedByCleanup = true;

      if (
        socket.readyState === WebSocket.OPEN ||
        socket.readyState === WebSocket.CONNECTING
      ) {
        socket.close();
      }

      socketRef.current = null;
    };
  }, [status]);

  // =====================================================
  // SEND CAMERA FRAMES TO FASTAPI
  // =====================================================

  useEffect(() => {
    if (
      status !== "granted" ||
      socketStatus !== "connected"
    ) {
      return undefined;
    }

    const interval = setInterval(() => {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      const socket = socketRef.current;

      if (!video || !canvas || !socket) {
        return;
      }

      if (socket.readyState !== WebSocket.OPEN) {
        return;
      }

      if (video.readyState < 2) {
        return;
      }

      // Watchdog: If sendingRef has been true for over 3 seconds without a response, force reset it
      if (sendingRef.current) {
        if (Date.now() - lastSendTimeRef.current > 3000) {
          console.warn("Frame send timeout: resetting sendingRef mutex");
          sendingRef.current = false;
        } else {
          return;
        }
      }

      const width = 480;

      const sourceWidth = video.videoWidth || 640;
      const sourceHeight = video.videoHeight || 480;

      const height = Math.round(
        width * (sourceHeight / sourceWidth)
      );

      canvas.width = width;
      canvas.height = height;

      const context = canvas.getContext("2d");

      if (!context) {
        return;
      }

      context.drawImage(
        video,
        0,
        0,
        width,
        height
      );

      const image = canvas.toDataURL(
        "image/jpeg",
        0.65
      );

      sendingRef.current = true;
      lastSendTimeRef.current = Date.now();

      try {
        socket.send(
          JSON.stringify({
            type: "frame",
            exercise: exercise?.id || "bicep",
            image,
          })
        );
      } catch (error) {
        sendingRef.current = false;

        console.error("Frame send failed:", error);
      }
    }, 200);

    return () => clearInterval(interval);
  }, [status, socketStatus, exercise]);

  // =====================================================
  // END SESSION
  // =====================================================

  const handleEnd = () => {
    const socket = socketRef.current;

    if (
      socket &&
      socket.readyState === WebSocket.OPEN
    ) {
      try {
        socket.send(
          JSON.stringify({
            type: "end",
          })
        );
      } catch {
        // Ignore shutdown error.
      }
    }

    streamRef.current
      ?.getTracks()
      .forEach((track) => track.stop());

    const finalDuration = isTimeBased
      ? count
      : Math.round(count * 2.2);

    onEnd({
      count,
      score,
      duration: finalDuration,
    });
  };

  // =====================================================
  // CAMERA DENIED
  // =====================================================

  if (status === "denied") {
    return (
      <div className="mx-auto max-w-lg text-center">
        <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-rose-50 text-rose-500">
          <CameraIcon className="h-7 w-7" />
        </div>

        <h2 className="mt-4 text-lg font-bold text-ink">
          Camera access needed
        </h2>

        <p className="mt-1.5 text-sm text-ink-muted">
          We couldn't access your camera. Check your browser
          permission settings to continue with Live AI tracking.
        </p>

        <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:justify-center">
          <Button
            fullWidth={false}
            onClick={() => window.location.reload()}
            className="px-6"
          >
            Try Again
          </Button>
        </div>
      </div>
    );
  }

  // =====================================================
  // UI
  // =====================================================

  return (
    <div className="mx-auto max-w-2xl">

      {/* Used to send camera frames to backend */}
      <canvas
        ref={canvasRef}
        className="hidden"
      />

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

            <p className="text-sm font-medium">
              Requesting camera access...
            </p>
          </div>
        )}

        {status === "granted" && (
          <>
            {/* REAL MEDIAPIPE SKELETON */}
            <svg
              viewBox="0 0 100 100"
              preserveAspectRatio="none"
              className="pointer-events-none absolute inset-0 h-full w-full"
            >
              {CONNECTIONS.map(([startName, endName]) => {
                const start = landmarks[startName];
                const end = landmarks[endName];

                if (!start || !end) {
                  return null;
                }

                return (
                  <line
                    key={`${startName}-${endName}`}
                    x1={start.x * 100}
                    y1={start.y * 100}
                    x2={end.x * 100}
                    y2={end.y * 100}
                    stroke="#00BFA5"
                    strokeWidth="1.5"
                    opacity="1"
                  />
                );
              })}

              {Object.entries(landmarks).map(
                ([name, point]) => {
                  if (!point) {
                    return null;
                  }

                  return (
                    <circle
                      key={name}
                      cx={point.x * 100}
                      cy={point.y * 100}
                      r="2"
                      fill="#00BFA5"
                    />
                  );
                }
              )}
            </svg>

            {/* LIVE INDICATOR */}
            <div className="absolute left-4 top-4 flex items-center gap-2 rounded-full bg-ink/70 px-3 py-1.5 text-xs font-semibold text-white backdrop-blur-sm">
              <span className="h-2 w-2 rounded-full bg-rose-500 animate-pulseDot" />
              Live
            </div>

            {/* REAL DTW SCORE */}
            <div className="absolute right-4 top-4 rounded-full bg-white/95 px-3 py-1.5 text-xs font-bold text-brand-primary">
              DTW {score}%
            </div>

            {/* REP COUNT */}
            <div className="absolute bottom-4 left-1/2 -translate-x-1/2 rounded-2xl bg-white/95 px-6 py-3 text-center shadow-soft">
              <p className="text-2xl font-bold text-ink">
                {count}

                <span className="text-sm font-medium text-ink-muted">
                  {" "}
                  / {exercise?.target ?? "-"}{" "}
                  {isTimeBased
                    ? "sec"
                    : exercise?.unit || "reps"}
                </span>
              </p>
            </div>
          </>
        )}
      </div>

      {/* =================================================
          LIVE AI INFORMATION
      ================================================= */}

      <div className="mt-4 rounded-xl border border-line/70 bg-white p-4">

        <div className="flex flex-wrap items-center justify-center gap-x-5 gap-y-2 text-xs text-ink-muted">

          <span>
            AI:{" "}
            <strong className="text-ink">
              {socketStatus === "connected"
                ? "Connected"
                : socketStatus}
            </strong>
          </span>

          <span>
            Pose:{" "}
            <strong className="text-ink">
              {poseDetected
                ? "Detected"
                : "Searching"}
            </strong>
          </span>

          {activeArm && (
            <span>
              Arm:{" "}
              <strong className="text-ink">
                {activeArm}
              </strong>
            </span>
          )}

          {angle !== null && (
            <span>
              Elbow:{" "}
              <strong className="text-ink">
                {angle.toFixed(1)}°
              </strong>
            </span>
          )}

          {stage && (
            <span>
              Stage:{" "}
              <strong className="text-ink">
                {stage}
              </strong>
            </span>
          )}

        </div>

        {/* ===============================================
            DTW REP RESULT
        =============================================== */}

        {repResult && (
          <div className="mt-4 rounded-xl bg-slate-50 p-4 text-center">

            <p className="text-xs font-medium text-ink-muted">
              Last Rep Reference Comparison
            </p>

            <p className="mt-1 text-xl font-bold text-ink">
              {score}% — {repResult}
            </p>

            {dtwDeviation !== null && (
              <p className="mt-1 text-xs text-ink-muted">
                DTW form score: {dtwDeviation.toFixed(1)}%
              </p>
            )}

            <div className="mt-3 flex justify-center gap-5 text-xs">
              <span>
                Correct:{" "}
                <strong className="text-ink">
                  {correctReps}
                </strong>
              </span>

              <span>
                Needs work:{" "}
                <strong className="text-ink">
                  {incorrectReps}
                </strong>
              </span>
            </div>

          </div>
        )}

        <p className="mt-3 text-center text-sm font-medium text-brand-primary">
          {feedback}
        </p>

      </div>

      <p className="mt-3 text-center text-xs text-ink-muted">
        {exercise?.tip}
      </p>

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