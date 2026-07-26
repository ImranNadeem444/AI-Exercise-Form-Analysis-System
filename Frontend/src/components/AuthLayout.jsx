import React from "react";
import Logo from "./Logo";
import FeatureCard from "./FeatureCard";
import PoseIllustration from "./PoseIllustration";

const FEATURES = [
  {
    label: "AI Pose Detection",
    icon: (
      <svg className="h-4.5 w-4.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
        <circle cx="12" cy="12" r="3" />
        <path strokeLinecap="round" d="M4 12h3M17 12h3M12 4v3M12 17v3" />
      </svg>
    ),
  },
  {
    label: "Exercise Reports",
    icon: (
      <svg className="h-4.5 w-4.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M9 17V9m4 8V5m4 12v-4M5 21h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v14a2 2 0 002 2z" />
      </svg>
    ),
  },
  {
    label: "Performance Tracking",
    icon: (
      <svg className="h-4.5 w-4.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
      </svg>
    ),
  },
];



export default function AuthLayout({ children }) {
  return (
    <div className="min-h-screen w-full bg-surface-bg lg:flex">
      {/* Branding panel */}
<div className="relative overflow-hidden lg:flex lg:w-[45%] lg:flex-col lg:justify-center lg:p-12 lg:py-14">        {/* soft decorative shapes */}
        <div className="pointer-events-none absolute inset-0 hidden lg:block">
          <div className="absolute -left-24 -top-24 h-72 w-72 rounded-full bg-brand-secondary/10" />
          <div className="absolute -bottom-32 -right-16 h-96 w-96 rounded-full bg-brand-primary/10" />
          <div className="absolute right-10 top-1/3 h-24 w-24 rounded-full bg-brand-accent/10" />
        </div>

        {/* Mobile header (illustration hidden) */}
        <div className="flex items-center justify-center border-b border-line/70 bg-surface-card px-6 py-6 lg:hidden">
          <Logo />
        </div>

        {/* Desktop branding content */}
        {/* Desktop branding content */}
<div className="relative z-10 hidden lg:flex lg:flex-col lg:items-center lg:text-center">
    <div className="mb-6">
      <Logo size="lg" />
    </div>

    <div className="mt-10">
      <h1 className="text-[28px] font-bold leading-tight text-ink xl:text-[32px]">
        AI Exercise Form Analysis
      </h1>
      <p className="mt-3 max-w-sm text-[15px] leading-relaxed text-ink-muted">
        Improve your exercise form with AI-powered pose estimation.
      </p>
    </div>

  <div className="mt-10">
    <PoseIllustration />
  </div>
</div>

        <div className="relative z-10 mt-10 hidden gap-3 lg:flex lg:flex-col">
          {FEATURES.map((f, i) => (
            <FeatureCard key={f.label} icon={f.icon} label={f.label} delay={200 + i * 120} />
          ))}
        </div>
      </div>

      {/* Auth card panel */}
<div className="flex flex-1 items-start justify-center px-5 py-10 sm:px-8 lg:w-[55%] lg:px-16 lg:pt-24">        <div className="w-full max-w-[480px]">{children}</div>
      </div>
    </div>
  );
}
