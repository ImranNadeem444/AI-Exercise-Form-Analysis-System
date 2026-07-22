import React from "react";


export default function Logo({ variant = "dark", size = "md" }) {
  const textColor = variant === "light" ? "text-white" : "text-ink";
  const subColor = variant === "light" ? "text-white/70" : "text-ink-muted";
  const dims = size === "lg" ? "h-11 w-11" : "h-9 w-9";
  const textSize = size === "lg" ? "text-2xl" : "text-lg";

  return (
    <div className="flex items-center gap-3">
   
  
      <div className="leading-tight">
  <p className={`font-bold ${textSize} ${textColor}`}>FormSense AI</p>
  <p className={`mt-1 text-[14px] font-medium tracking-wide ${subColor}`}>
    EXERCISE FORM ANALYSIS
  </p>
</div>
    </div>
  );
}
