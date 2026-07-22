import React, { useId } from "react";


export default function Input({
  label,
  type = "text",
  value,
  onChange,
  onBlur,
  placeholder,
  error,
  success,
  icon,
  autoComplete,
  required = false,
  ...rest
}) {
  const id = useId();
  const hasError = Boolean(error);
  const hasSuccess = Boolean(success) && !hasError;

  const borderState = hasError
    ? "border-red-400 focus:border-red-500 focus:ring-red-100"
    : hasSuccess
    ? "border-brand-accent focus:border-brand-accent focus:ring-brand-accent/10"
    : "border-line focus:border-brand-primary focus:ring-brand-primary/10";

  return (
    <div className="w-full">
      {label && (
        <label
          htmlFor={id}
          className="mb-1.5 block text-sm font-medium text-ink"
        >
          {label}
          {required && <span className="ml-0.5 text-red-500">*</span>}
        </label>
      )}

      <div className="relative">
        {icon && (
          <span className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-ink-muted">
            {icon}
          </span>
        )}
        <input
          id={id}
          type={type}
          value={value}
          onChange={onChange}
          onBlur={onBlur}
          placeholder={placeholder}
          autoComplete={autoComplete}
          aria-invalid={hasError}
          aria-describedby={hasError ? `${id}-error` : undefined}
          className={`w-full rounded-xl border bg-white ${icon ? "pl-11" : "pl-4"} pr-4 py-3 text-[15px] text-ink placeholder:text-ink-muted/60 outline-none transition-all duration-200 focus:ring-4 ${borderState}`}
          {...rest}
        />
      </div>

      {hasError && (
        <p
          id={`${id}-error`}
          className="mt-1.5 flex items-center gap-1 text-xs font-medium text-red-500"
        >
          <svg className="h-3.5 w-3.5 flex-shrink-0" viewBox="0 0 20 20" fill="currentColor">
            <path
              fillRule="evenodd"
              d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l6.28 11.18c.75 1.334-.213 2.987-1.744 2.987H3.72c-1.53 0-2.494-1.653-1.744-2.987l6.28-11.18zM11 14a1 1 0 11-2 0 1 1 0 012 0zm-1-3a1 1 0 01-1-1V7a1 1 0 112 0v3a1 1 0 01-1 1z"
              clipRule="evenodd"
            />
          </svg>
          {error}
        </p>
      )}
      {hasSuccess && !hasError && (
        <p className="mt-1.5 flex items-center gap-1 text-xs font-medium text-brand-accent">
          <svg className="h-3.5 w-3.5 flex-shrink-0" viewBox="0 0 20 20" fill="currentColor">
            <path
              fillRule="evenodd"
              d="M16.704 4.153a.75.75 0 01.143 1.052l-8 10.5a.75.75 0 01-1.127.075l-4.5-4.5a.75.75 0 011.06-1.06l3.894 3.893 7.48-9.817a.75.75 0 011.05-.143z"
              clipRule="evenodd"
            />
          </svg>
          {success}
        </p>
      )}
    </div>
  );
}
