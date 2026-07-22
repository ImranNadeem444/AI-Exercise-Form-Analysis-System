import React from "react";

const base = {
  fill: "none",
  viewBox: "0 0 24 24",
  stroke: "currentColor",
  strokeWidth: 1.75,
  strokeLinecap: "round",
  strokeLinejoin: "round",
};

export const EyeIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M2.036 12.322a1.012 1.012 0 010-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178z" />
    <circle cx="12" cy="12" r="3" />
  </svg>
);

export const TrashIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M4 7h16M9 7V5a2 2 0 012-2h2a2 2 0 012 2v2m3 0l-.8 12.1A2 2 0 0116.2 21H7.8a2 2 0 01-2-1.9L5 7h14z" />
    <path d="M10 11v6M14 11v6" />
  </svg>
);

export const CalendarIcon = (props) => (
  <svg {...base} {...props}>
    <rect x="3.5" y="5" width="17" height="16" rx="2.5" />
    <path d="M16 3v4M8 3v4M3.5 10h17" />
  </svg>
);

export const ClockIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="12" cy="12" r="8.5" />
    <path d="M12 7.5V12l3 2" />
  </svg>
);

export const RepsIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M4 12a8 8 0 0114-5.3M20 12a8 8 0 01-14 5.3" />
    <path d="M18 4v3.5h-3.5M6 20v-3.5h3.5" />
  </svg>
);

export const FileVideoIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M14 3H6.5A2.5 2.5 0 004 5.5v13A2.5 2.5 0 006.5 21h11a2.5 2.5 0 002.5-2.5V9l-6-6z" />
    <path d="M14 3v6h6" />
    <path d="M9.5 12.5l4 2.2-4 2.2v-4.4z" fill="currentColor" stroke="none" />
  </svg>
);

export const CheckCircleIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="12" cy="12" r="8.5" />
    <path d="M8.5 12.3l2.4 2.4 4.6-5.2" />
  </svg>
);

export const LoaderIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="12" cy="12" r="8.5" opacity="0.25" />
    <path d="M20.5 12a8.5 8.5 0 00-8.5-8.5" />
  </svg>
);

export const PencilIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M4 20l.9-4.2L15.6 5.1a1.8 1.8 0 012.6 0l1.7 1.7a1.8 1.8 0 010 2.6L9.2 20.1 4 20z" />
    <path d="M13.8 7.1l3.1 3.1" />
  </svg>
);

export const MailIcon = (props) => (
  <svg {...base} {...props}>
    <rect x="3" y="5" width="18" height="14" rx="2.5" />
    <path d="M3.5 6.5l8.5 6.5 8.5-6.5" />
  </svg>
);

export const PhoneIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M6.5 3.5h3l1.5 4.5-2 1.5a11.5 11.5 0 005.5 5.5l1.5-2 4.5 1.5v3a2 2 0 01-2.2 2A17 17 0 014.5 5.7a2 2 0 012-2.2z" />
  </svg>
);

export const LockIcon = (props) => (
  <svg {...base} {...props}>
    <rect x="5" y="10.5" width="14" height="9.5" rx="2.5" />
    <path d="M8 10.5V7.5a4 4 0 018 0v3" />
  </svg>
);

export const CloudUploadIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M7.5 18a4 4 0 01-.5-7.97A5.5 5.5 0 0117.5 9a4 4 0 011 7.87" />
    <path d="M12 12v7M9 16l3-3 3 3" />
  </svg>
);

export const XIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M6 6l12 12M18 6L6 18" />
  </svg>
);

export const ChevronDownIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M6 9l6 6 6-6" />
  </svg>
);

export const ArrowLeftIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M19 12H5M11 6l-6 6 6 6" />
  </svg>
);

export const CameraIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M4 8.5A1.5 1.5 0 015.5 7h2l1-2h7l1 2h2A1.5 1.5 0 0120 8.5v9A1.5 1.5 0 0118.5 19h-13A1.5 1.5 0 014 17.5v-9z" />
    <circle cx="12" cy="13" r="3.5" />
  </svg>
);

export const StopIcon = (props) => (
  <svg {...base} {...props}>
    <rect x="6" y="6" width="12" height="12" rx="2.5" fill="currentColor" stroke="none" />
  </svg>
);

export const TimerIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="12" cy="13" r="8" />
    <path d="M12 9v4l2.5 1.5M9.5 3h5" />
  </svg>
);

export const SparkleIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M12 3l1.6 4.9L18.5 9.5l-4.9 1.6L12 16l-1.6-4.9L5.5 9.5l4.9-1.6L12 3z" />
    <path d="M19 15l.7 2.1L21.8 18l-2.1.7L19 20.8l-.7-2.1-2.1-.7 2.1-.7L19 15z" />
  </svg>
);

export const TrendUpIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M4 16l5.5-5.5 3.5 3.5L20 7" />
    <path d="M14 7h6v6" />
  </svg>
);

export const TrendDownIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M4 8l5.5 5.5 3.5-3.5L20 17" />
    <path d="M14 17h6v-6" />
  </svg>
);

export const SearchIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="11" cy="11" r="7" />
    <path d="M21 21l-4.3-4.3" />
  </svg>
);
