import React, { useRef, useState } from "react";
import AppShell from "../../components/layout/AppShell";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Select from "../../components/ui/Select";
import { CloudUploadIcon, FileVideoIcon, XIcon } from "../../components/icons";
import { useAppData } from "../../context/AppDataContext";
import { formatFileSize } from "../../utils/format";

export default function UploadVideo({ onNavigate, onLogout, user }) {
  const inputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [exerciseId, setExerciseId] = useState("");
  const [dragActive, setDragActive] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const { exercises, uploadVideo } = useAppData();

  const EXERCISE_OPTIONS = exercises.map((ex) => ({ value: ex.id, label: ex.name }));

  const acceptFile = (f) => {
    if (f) setFile(f);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragActive(false);
    acceptFile(e.dataTransfer.files?.[0]);
  };

  const canAnalyze = Boolean(file) && Boolean(exerciseId) && !uploading;

  const handleAnalyze = async () => {
    setError("");
    const exercise = exercises.find((ex) => ex.id === exerciseId);
    if (!exercise) {
      setError("Choose a valid exercise.");
      return;
    }
    setUploading(true);
    try {
      await uploadVideo(exercise, file);
      onNavigate("uploads");
    } catch (err) {
      setError(err?.response?.data?.detail || err.message || "Upload failed. Please try again.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <AppShell
      active="upload-video"
      onNavigate={onNavigate}
      onLogout={onLogout}
      user={user}
      title="Upload Video"
      subtitle="Upload a video for AI form analysis."
    >
      <div className="mx-auto max-w-2xl">
        <Card className="p-6 sm:p-8">
          {error && (
            <div role="alert" className="mb-5 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-600">
              {error}
            </div>
          )}

          <Select
            label="Exercise Type"
            value={exerciseId}
            onChange={(e) => setExerciseId(e.target.value)}
            options={EXERCISE_OPTIONS}
            placeholder="Choose the exercise in this video"
            required
          />

          <div className="mt-6">
            <p className="mb-1.5 block text-sm font-medium text-ink">Video File</p>

            {!file ? (
              <div
                onDragOver={(e) => {
                  e.preventDefault();
                  setDragActive(true);
                }}
                onDragLeave={() => setDragActive(false)}
                onDrop={handleDrop}
                onClick={() => inputRef.current?.click()}
                className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-12 text-center transition-colors duration-150 ${
                  dragActive
                    ? "border-brand-primary bg-brand-primary/5"
                    : "border-line hover:border-brand-secondary hover:bg-brand-primary/[0.03]"
                }`}
              >
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-brand-primary/8 text-brand-primary">
                  <CloudUploadIcon className="h-6 w-6" />
                </div>
                <p className="mt-4 text-sm font-semibold text-ink">
                  Drag & drop your video, or <span className="text-brand-primary">browse</span>
                </p>
                <p className="mt-1 text-xs text-ink-muted">MP4, MOV, AVI, WEBM or MKV, up to 200MB</p>
                <input
                  ref={inputRef}
                  type="file"
                  accept="video/mp4,video/quicktime,video/x-msvideo,video/webm,video/x-matroska"
                  className="hidden"
                  onChange={(e) => acceptFile(e.target.files?.[0])}
                />
              </div>
            ) : (
              <div className="flex items-center gap-4 rounded-xl border border-line bg-surface-bg px-4 py-3.5">
                <div className="flex h-11 w-11 flex-shrink-0 items-center justify-center rounded-xl bg-brand-primary/10 text-brand-primary">
                  <FileVideoIcon className="h-5 w-5" />
                </div>
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-semibold text-ink">{file.name}</p>
                  <p className="text-xs text-ink-muted">{formatFileSize(file.size)}</p>
                </div>
                <button
                  type="button"
                  aria-label="Remove file"
                  onClick={() => setFile(null)}
                  className="focus-ring flex-shrink-0 rounded-lg p-1.5 text-ink-muted transition-colors hover:bg-rose-50 hover:text-rose-500"
                >
                  <XIcon className="h-4 w-4" />
                </button>
              </div>
            )}
          </div>

          <Button className="mt-8" disabled={!canAnalyze} loading={uploading} onClick={handleAnalyze}>
            {uploading ? "Uploading..." : "Analyze Video"}
          </Button>
          {!canAnalyze && !uploading && (
            <p className="mt-2 text-center text-xs text-ink-muted">
              Choose an exercise type and a video to continue.
            </p>
          )}
        </Card>
      </div>
    </AppShell>
  );
}