import React, { useEffect, useRef, useState } from "react";
import { MenuIcon, BellIcon } from "./navIcons";
import NotificationsPanel from "./NotificationsPanel";
import { useAppData } from "../../context/AppDataContext";

export default function Topbar({ title, subtitle, action, onMenuClick }) {
  const { notifications, unreadCount, markNotificationRead, markAllNotificationsRead } = useAppData();
  const [panelOpen, setPanelOpen] = useState(false);
  const wrapRef = useRef(null);

  useEffect(() => {
    if (!panelOpen) return undefined;
    const handleClick = (e) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target)) setPanelOpen(false);
    };
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, [panelOpen]);

  return (
<header className="sticky top-4 z-30 mx-5 flex items-center justify-between gap-4 rounded-2xl border border-line/70 bg-surface-card/90 px-6 py-6 shadow-sm backdrop-blur-sm sm:mx-8 sm:px-10 sm:py-7">      <div className="flex min-w-0 items-center gap-3">
        <button
          type="button"
          onClick={onMenuClick}
          className="focus-ring flex-shrink-0 rounded-lg p-2 text-ink-muted hover:bg-ink/5 lg:hidden"
          aria-label="Open menu"
        >
          <MenuIcon className="h-5 w-5" />
        </button>
        <div className="min-w-0">
        <h1 className="truncate text-xl font-bold text-ink sm:text-2xl">{title}</h1>
          {subtitle && (
           <p className="truncate text-sm text-ink-muted">{subtitle}</p>
          )}
        </div>
      </div>

      <div className="flex flex-shrink-0 items-center gap-3">
        <div ref={wrapRef} className="relative">
          <button
            type="button"
            onClick={() => setPanelOpen((o) => !o)}
            className="focus-ring relative rounded-full p-2 text-ink-muted hover:bg-ink/5"
            aria-label="Notifications"
            aria-expanded={panelOpen}
          >
            <BellIcon className="h-5 w-5" />
            {unreadCount > 0 && (
              <span className="absolute right-1 top-1 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-brand-accent px-1 text-[10px] font-bold leading-none text-white">
                {unreadCount > 9 ? "9+" : unreadCount}
              </span>
            )}
          </button>

          {panelOpen && (
            <NotificationsPanel
              notifications={notifications}
              onMarkRead={markNotificationRead}
              onMarkAllRead={markAllNotificationsRead}
              onClose={() => setPanelOpen(false)}
            />
          )}
        </div>
        {action}
      </div>
    </header>
  );
}
