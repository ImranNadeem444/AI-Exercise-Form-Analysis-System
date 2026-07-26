import React, { useId } from "react";
import { ChevronDownIcon } from "../icons";

export default function Select({
  label,
  value,
  onChange,
  options = [],
  placeholder = "Select an option",
  error,
  required = false,
  ...rest
}) {
  const id = useId();
  const hasError = Boolean(error);

  const borderState = hasError
    ? "border-red-400 focus:border-red-500 focus:ring-red-100"
    : "border-line focus:border-brand-primary focus:ring-brand-primary/10";

  return (
    <div className="w-full">
      {label && (
        <label htmlFor={id} className="mb-1.5 block text-sm font-medium text-ink">
          {label}
          {required && <span className="ml-0.5 text-red-500">*</span>}
        </label>
      )}

      <div className="relative">
        <select
          id={id}
          value={value}
          onChange={onChange}
          aria-invalid={hasError}
          className={`w-full appearance-none rounded-xl border bg-white pl-4 pr-11 py-3 text-[15px] text-ink outline-none transition-all duration-200 focus:ring-4 ${borderState}`}
          {...rest}
        >
          <option value="" disabled>
            {placeholder}
          </option>
          {options.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
        <ChevronDownIcon className="pointer-events-none absolute right-4 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-muted" />
      </div>

      {hasError && (
        <p className="mt-1.5 text-xs font-medium text-red-500">{error}</p>
      )}
    </div>
  );
}
