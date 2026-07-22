import React from "react";
import Logo from "../Logo";
import {
  DashboardIcon,
  PlayIcon,
  ReportIcon,
  UploadCloudIcon,
  UserIcon,
  VideoPlusIcon,
  LogoutIcon,
  CloseIcon,
} from "./navIcons";

export const NAV_SECTIONS = [
  {
    label: "Main Menu",
    items: [
      { key: "dashboard", label: "Dashboard", icon: DashboardIcon },
      { key: "start-exercise", label: "Start Exercise", icon: PlayIcon },
    ],
  },
  {
    label: "My Account",
    items: [
      { key: "reports", label: "My Reports", icon: ReportIcon },
      { key: "uploads", label: "My Uploads", icon: UploadCloudIcon },
      { key: "profile", label: "My Profile", icon: UserIcon },
      { key: "upload-video", label: "Upload Video", icon: VideoPlusIcon },
    ],
  },
];

function NavItem({ item, active, onClick }) {
  const Icon = item.icon;
  return (
    <button
      type="button"
      onClick={onClick}
      className={`focus-ring group relative flex w-full items-center gap-3 rounded-xl px-3.5 py-2.5 text-base font-medium transition-colors duration-150 ${
        active
          ? "bg-brand-primary/8 text-brand-primary"
          : "text-ink-muted hover:bg-ink/5 hover:text-ink"
      }`}
    >
      {/* left accent rail */}
      <span
        className={`absolute left-0 top-1/2 h-5 w-[3px] -translate-y-1/2 rounded-full bg-brand-primary transition-opacity duration-150 ${
          active ? "opacity-100" : "opacity-0"
        }`}
      />
      <Icon className={`h-5 w-5 flex-shrink-0 ${active ? "text-brand-primary" : "text-ink-muted group-hover:text-ink"}`} />
      <span className="flex-1 text-left">{item.label}</span>
      {/* tracked-joint pulse dot — signature detail tying nav state back to pose tracking */}
      {active && (
        <span className="relative h-2 w-2 flex-shrink-0">
          <span className="absolute inset-0 rounded-full bg-brand-accent animate-pulseDot" />
        </span>
      )}
    </button>
  );
}

export default function Sidebar({ active, onNavigate, user, isOpen, onClose, onLogout }) {
  const content = (
    <div className="flex h-full flex-col bg-surface-card">
      {/* Brand header */}
      <div className="flex items-center justify-between px-5 pb-6 pt-10">
        <Logo />
        <button
          type="button"
          onClick={onClose}
          className="focus-ring rounded-lg p-1.5 text-ink-muted hover:bg-ink/5 lg:hidden"
          aria-label="Close menu"
        >
          <CloseIcon className="h-5 w-5" />
        </button>
      </div>

      {/* Nav */}
      <nav className="flex-1 space-y-6 overflow-y-auto px-3 pt-7">
        {NAV_SECTIONS.map((section) => (
          <div key={section.label}>
            <p className="px-3.5 pb-2 text-xs font-semibold uppercase tracking-wider text-ink-muted/70">
              {section.label}
            </p>
            <div className="space-y-1">
              {section.items.map((item) => (
                <NavItem
                  key={item.key}
                  item={item}
                  active={active === item.key}
                  onClick={() => {
                    onNavigate(item.key);
                    onClose?.();
                  }}
                />
              ))}
            </div>
          </div>
        ))}
      </nav>

      {/* User card + logout */}
      <div className="border-t border-line/70 p-4">
        <div className="flex items-center gap-3 rounded-xl bg-surface-bg px-3 py-2.5">
          <div className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-full bg-brand-primary text-sm font-bold text-white">
            {(user?.name?.[0] || "U").toUpperCase()}
          </div>
          <div className="min-w-0 leading-tight">
            <p className="truncate text-base font-semibold text-ink">{user?.name || "User"}</p>
            <p className="text-sm text-ink-muted">{user?.role || "Member"}</p>
          </div>
        </div>
        <button
          type="button"
          onClick={onLogout}
          className="focus-ring mt-2 flex w-full items-center gap-3 rounded-xl px-3.5 py-2.5 text-base font-medium text-rose-500 transition-colors hover:bg-rose-50"
        >
          <LogoutIcon className="h-5 w-5" />
          Log Out
        </button>
      </div>
    </div>
  );

  return (
    <>
      {/* Desktop */}
      <aside className="hidden lg:block lg:w-64 lg:flex-shrink-0 lg:border-r lg:border-line/70">
        <div className="lg:sticky lg:top-0 lg:h-screen lg:w-64">{content}</div>
      </aside>

      {/* Mobile drawer */}
      <div
        className={`fixed inset-0 z-40 lg:hidden ${isOpen ? "" : "pointer-events-none"}`}
        aria-hidden={!isOpen}
      >
        <div
          onClick={onClose}
          className={`absolute inset-0 bg-ink/40 transition-opacity duration-200 ${
            isOpen ? "opacity-100" : "opacity-0"
          }`}
        />
        <div
          className={`absolute left-0 top-0 h-full w-72 max-w-[80%] shadow-softHover transition-transform duration-200 ${
            isOpen ? "translate-x-0" : "-translate-x-full"
          }`}
        >
          {content}
        </div>
      </div>
    </>
  );
}