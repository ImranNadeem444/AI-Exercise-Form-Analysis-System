import React from "react";
import AppShell from "../../components/layout/AppShell";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Badge from "../../components/ui/Badge";
import EmptyState from "../../components/ui/EmptyState";
import { UploadCloudIcon, VideoPlusIcon } from "../../components/layout/navIcons";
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

export default function Uploads({ onNavigate, onLogout, user }) {
  const { uploads, deleteUpload } = useAppData();

  // Temporary debugging
  console.log("Uploads:", uploads);

  const handleDelete = async (id) => {
    try {
      await deleteUpload(id);
    } catch (err) {
      console.error("Delete failed:", err);
    }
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
            const status =
              STATUS_MAP[(u.status || "").toLowerCase()] ||
              FALLBACK_STATUS;

            return (
              <Card key={u.id} className="p-5">
                <div className="flex h-32 items-center justify-center rounded-xl bg-brand-primary/5 text-brand-primary">
                  <FileVideoIcon className="h-9 w-9" />
                </div>

                <div className="mt-4 flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <p className="truncate text-sm font-semibold text-ink">
                      {u.name}
                    </p>

                    <p className="mt-0.5 text-xs text-ink-muted">
                      {u.exercise}
                      {u.size ? ` · ${u.size}` : ""}
                    </p>
                  </div>

                  <Badge tint={status.tint} icon={status.icon}>
                    {status.label}
                  </Badge>
                </div>

                <div className="mt-3 flex items-center gap-1.5 text-xs text-ink-muted">
                  <CalendarIcon className="h-3.5 w-3.5" />
                  {u.date}
                </div>

                <div className="mt-4 flex items-center gap-2 border-t border-line/70 pt-4">
                  <button
                    type="button"
                    className="focus-ring flex flex-1 items-center justify-center gap-1.5 rounded-lg py-2 text-sm font-medium text-brand-primary transition-colors hover:bg-brand-primary/8"
                  >
                    <EyeIcon className="h-4 w-4" />
                    View
                  </button>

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