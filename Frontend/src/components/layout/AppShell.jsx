import React, { useState } from "react";
import Sidebar from "./Sidebar";
import Topbar from "./Topbar";


export default function AppShell({
  active,
  onNavigate,
  onLogout,
  user,
  title,
  subtitle,
  action,
  children,
}) {
  const [drawerOpen, setDrawerOpen] = useState(false);

 return (
  <div className="min-h-screen bg-surface-bg lg:flex">
    <Sidebar
      active={active}
      onNavigate={onNavigate}
      onLogout={onLogout}
      user={user}
      isOpen={drawerOpen}
      onClose={() => setDrawerOpen(false)}
    />

    <div className="flex min-h-screen min-w-0 flex-1 flex-col">
      <Topbar
        title={title}
        subtitle={subtitle}
        action={action}
        onMenuClick={() => setDrawerOpen(true)}
      />
      <main className="flex-1 px-5 py-6 sm:px-8 sm:py-8">{children}</main>
    </div>
  </div>
);
}
