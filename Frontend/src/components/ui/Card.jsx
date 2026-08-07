import React from "react";


export default function Card({ children, className = "" }) {
  return (
    <div
      className={`w-full rounded-card border  border-line/60 bg-surface-card p-8 shadow-soft sm:p-10 ${className}`}
    >
      {children}
    </div>
  );
}
