import React from "react";
import Card from "../ui/Card";
import Badge from "../ui/Badge";
import { ReportIcon, UploadCloudIcon } from "../layout/navIcons";
import { CheckCircleIcon, LoaderIcon, CalendarIcon } from "../icons";

function scoreTint(score) {
  if (score >= 85) return "accent";
  if (score >= 65) return "amber";
  return "rose";
}

export default function RecentActivity({ reports, uploads }) {
  const items = [
    ...reports.slice(0, 3).map((r) => ({
      key: `report-${r.id}`,
      icon: <ReportIcon className="h-4 w-4" />,
      title: `${r.exercise} session`,
      date: r.date,
      badge: <Badge tint={scoreTint(r.score)}>{r.score}%</Badge>,
    })),
    ...uploads.slice(0, 2).map((u) => ({
      key: `upload-${u.id}`,
      icon: <UploadCloudIcon className="h-4 w-4" />,
      title: u.name,
      date: u.date,
      badge:
        u.status === "analyzed" ? (
          <Badge tint="accent" icon={<CheckCircleIcon className="h-3.5 w-3.5" />}>
            Analyzed
          </Badge>
        ) : (
          <Badge tint="amber" icon={<LoaderIcon className="h-3.5 w-3.5 animate-spin" />}>
            Processing
          </Badge>
        ),
    })),
  ].sort((a, b) => new Date(b.date) - new Date(a.date));

  if (items.length === 0) {
    return (
      <Card className="p-6">
        <h3 className="text-base font-bold text-ink">Recent Activity</h3>
        <p className="mt-2 text-sm text-ink-muted">
          Your recent sessions and uploads will show up here.
        </p>
      </Card>
    );
  }

  return (
    <Card className="p-6">
      <h3 className="text-base font-bold text-ink">Recent Activity</h3>
      <p className="text-sm text-ink-muted">Latest sessions and uploads</p>

      <ul className="mt-5 space-y-1">
        {items.slice(0, 5).map((item) => (
          <li
            key={item.key}
            className="flex items-center gap-3 rounded-xl px-2 py-2.5 transition-colors hover:bg-surface-bg"
          >
            <span className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-xl bg-brand-primary/8 text-brand-primary">
              {item.icon}
            </span>
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-semibold text-ink">{item.title}</p>
              <p className="flex items-center gap-1 text-xs text-ink-muted">
                <CalendarIcon className="h-3 w-3" />
                {item.date}
              </p>
            </div>
            {item.badge}
          </li>
        ))}
      </ul>
    </Card>
  );
}
