import React from "react";

export default function Button({
  children,
  type = "button",
  variant = "primary",
  fullWidth = true,
  disabled = false,
  onClick,
  className = "",
  ...rest
}) {
  const base =
    "inline-flex items-center justify-center gap-2 rounded-card font-semibold text-[15px] px-6 py-3.5 transition-all duration-200 focus-ring disabled:cursor-not-allowed disabled:opacity-60";

  const variants = {
    primary:
      "bg-brand-primary text-white shadow-soft hover:bg-[#0F52A0] hover:shadow-softHover active:scale-[0.98]",
    secondary:
      "bg-brand-accent text-white shadow-soft hover:brightness-95 hover:shadow-softHover active:scale-[0.98]",
    outline:
      "bg-white text-ink border border-line hover:border-brand-secondary hover:bg-brand-primary/5 active:scale-[0.98]",
  };

  return (
    <button
      type={type}
      disabled={disabled}
      onClick={onClick}
      className={`${base} ${variants[variant]} ${
        fullWidth ? "w-full" : ""
      } ${className}`}
      {...rest}
    >
      {children}
    </button>
  );
}