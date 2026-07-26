import React from "react";


const base = {
  fill: "none",
  viewBox: "0 0 24 24",
  stroke: "currentColor",
  strokeWidth: 1.75,
  strokeLinecap: "round",
  strokeLinejoin: "round",
};

export const DashboardIcon = (props) => (
  <svg {...base} {...props}>
    <rect x="3.5" y="3.5" width="7.5" height="7.5" rx="2" />
    <rect x="13" y="3.5" width="7.5" height="4.5" rx="2" />
    <rect x="13" y="10" width="7.5" height="10.5" rx="2" />
    <rect x="3.5" y="13" width="7.5" height="7.5" rx="2" />
  </svg>
);

export const PlayIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="12" cy="12" r="8.5" />
    <path d="M10.2 8.7l5 3.3-5 3.3v-6.6z" fill="currentColor" stroke="none" />
  </svg>
);

export const ReportIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M9 17V9m4 8V5m4 12v-4M5 21h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v14a2 2 0 002 2z" />
  </svg>
);

export const UploadCloudIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M7.5 18a4 4 0 01-.5-7.97A5.5 5.5 0 0117.5 9a4 4 0 011 7.87" />
    <path d="M12 12v7M9 16l3-3 3 3" />
  </svg>
);

export const UserIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="12" cy="8" r="3.5" />
    <path d="M4.5 20c1.2-3.6 4.2-5.5 7.5-5.5s6.3 1.9 7.5 5.5" />
  </svg>
);

export const VideoPlusIcon = (props) => (
  <svg {...base} {...props}>
    <rect x="3" y="6" width="12.5" height="12" rx="2.5" />
    <path d="M15.5 10.5l5-2.8v9l-5-2.8" />
    <path d="M7.5 9.5v5M5 12h5" />
  </svg>
);

export const LogoutIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M9 8V6a2 2 0 012-2h5a2 2 0 012 2v12a2 2 0 01-2 2h-5a2 2 0 01-2-2v-2" />
    <path d="M3 12h11.5M11 8.5l3.5 3.5-3.5 3.5" />
  </svg>
);

export const MenuIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M4 7h16M4 12h16M4 17h16" />
  </svg>
);

export const CloseIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M6 6l12 12M18 6L6 18" />
  </svg>
);

export const BellIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M6 9a6 6 0 1112 0c0 4 1.5 5.5 1.5 5.5H4.5S6 13 6 9z" />
    <path d="M10 19a2 2 0 004 0" />
  </svg>
);
