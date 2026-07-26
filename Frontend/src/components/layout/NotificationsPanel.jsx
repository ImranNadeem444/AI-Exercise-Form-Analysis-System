import React from "react";
import { CheckCircleIcon, FileVideoIcon } from "../icons";
import { DashboardIcon } from "./navIcons";
import { timeAgo } from "../../utils/format";

const TYPE_ICON = {
  session: { icon: CheckCircleIcon, tint: "bg-brand-accent/10 text-brand-accent" },
  upload: { icon: FileVideoIcon, tint: "bg-brand-primary/10 text-brand-primary" },
  system: { icon: DashboardIcon, tint: "bg-violet-100 text-violet-600" },
};

export default function NotificationsPanel({ notifications, onMarkRead, onMarkAllRead, onClose }) {
  return (
    <div
      role="menu"
      className="absolute right-0 top-full z-40 mt-2 w-[340px] overflow-hidden rounded-2xl border border-line/70 bg-surface-card shadow-softHover sm:w-[380px]"
    >
      <div className="flex items-center justify-between border-b border-line/70 px-4 py-3.5">
        <p className="text-sm font-bold text-ink">Notifications</p>
        {notifications.some((n) => !n.read) && (
          <button
            type="button"
            onClick={onMarkAllRead}
            className="focus-ring rounded text-xs font-semibold text-brand-primary hover:text-[#0F52A0]"
          >
            Mark all read
          </button>
        )}
      </div>

      <div className="max-h-[360px] overflow-y-auto">
        {notifications.length === 0 ? (
          <div className="px-4 py-10 text-center text-sm text-ink-muted">
            You're all caught up — no notifications yet.
          </div>
        ) : (
          notifications.map((n) => {
            const { icon: Icon, tint } = TYPE_ICON[n.type] || TYPE_ICON.system;
            return (
              <button
                key={n.id}
                type="button"
                onClick={() => {
                  onMarkRead(n.id);
                  onClose();
                }}
                className={`flex w-full items-start gap-3 border-b border-line/50 px-4 py-3.5 text-left transition-colors last:border-0 hover:bg-ink/[0.02] ${
                  !n.read ? "bg-brand-primary/[0.03]" : ""
                }`}
              >
                <div className={`mt-0.5 flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-xl ${tint}`}>
                  <Icon className="h-4.5 w-4.5" />
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-start justify-between gap-2">
                    <p className="text-sm font-semibold text-ink">{n.title}</p>
                    {!n.read && <span className="mt-1.5 h-1.5 w-1.5 flex-shrink-0 rounded-full bg-brand-accent" />}
                  </div>
                  <p className="mt-0.5 text-xs leading-relaxed text-ink-muted">{n.message}</p>
                  <p className="mt-1 text-[11px] font-medium text-ink-muted/70">{timeAgo(n.timestamp)}</p>
                </div>
              </button>
            );
          })
        )}
      </div>
    </div>
  );
}
