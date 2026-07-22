import React from "react";


const base = {
  fill: "none",
  viewBox: "0 0 24 24",
  stroke: "currentColor",
  strokeWidth: 1.75,
  strokeLinecap: "round",
  strokeLinejoin: "round",
};

export const SquatIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="12" cy="4.5" r="2" />
    <path d="M12 6.5v5M12 11.5l-4 3v4M12 11.5l4 3v4M8 18.5h1.5M14.5 18.5H16" />
  </svg>
);

export const LungeIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="10" cy="4.5" r="2" />
    <path d="M10 6.5l1 5M11 11.5l5 2M11 11.5l-4.5 2v5M16 13.5v5" />
  </svg>
);

export const PlankIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="17.5" cy="8" r="2" />
    <path d="M15.7 9.3L6 15v4M15.7 9.3l2.8 3.2M6 15h12" />
  </svg>
);

export const WristIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="12" cy="12" r="7" />
    <path d="M12 12l3-2.5M16.5 6.5l1.5.5-.5 1.5" />
  </svg>
);

export const BicepIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="7" cy="6" r="2" />
    <path d="M7 8v5l4 3" />
    <circle cx="15" cy="17.5" r="2.2" />
    <path d="M11 16l1.6-1" />
  </svg>
);

export const NeckIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="10" cy="5.5" r="2.3" />
    <path d="M10 7.8v4.2M10 12l5 2M16 8.5c1 1 1.4 2.4 1 3.7" />
  </svg>
);

export const PushUpIcon = (props) => (
  <svg {...base} {...props}>
    <circle cx="17" cy="7.5" r="2" />
    <path d="M15.3 8.8L5 16h3M15.3 8.8l2 2.4M8 16v3M14.5 12.5v3.5" />
  </svg>
);

export const BenchIcon = (props) => (
  <svg {...base} {...props}>
    <path d="M3.5 9.5h3v5h-3zM17.5 9.5h3v5h-3z" />
    <path d="M6.5 11h11v2h-11z" />
    <path d="M3 20v-3.5M21 20v-3.5" />
  </svg>
);

export const EXERCISE_ICONS = {
  squat: SquatIcon,
  lunge: LungeIcon,
  plank: PlankIcon,
  wrist: WristIcon,
  bicep: BicepIcon,
  neck: NeckIcon,
  pushup: PushUpIcon,
  bench: BenchIcon,
};
