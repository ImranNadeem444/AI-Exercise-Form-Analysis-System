import React, { useId } from "react";


export default function Checkbox({ label, checked, onChange, ...rest }) {
  const id = useId();

  return (
    <label
      htmlFor={id}
      className="flex cursor-pointer select-none items-center gap-2.5 text-sm text-ink-muted"
    >
      <span className="relative inline-flex h-5 w-5 flex-shrink-0 items-center justify-center">
        <input
          id={id}
          type="checkbox"
          checked={checked}
          onChange={onChange}
          className="peer absolute h-5 w-5 cursor-pointer opacity-0"
          {...rest}
        />
        <span
          className="pointer-events-none absolute inset-0 rounded-md border border-line bg-white transition-all duration-150 peer-checked:border-brand-primary peer-checked:bg-brand-primary peer-focus-visible:ring-2 peer-focus-visible:ring-brand-primary/30 peer-focus-visible:ring-offset-2"
          aria-hidden="true"
        />
        <svg
          className="pointer-events-none absolute h-3.5 w-3.5 scale-0 text-white transition-transform duration-150 peer-checked:scale-100"
          viewBox="0 0 20 20"
          fill="currentColor"
          aria-hidden="true"
        >
          <path
            fillRule="evenodd"
            d="M16.704 5.153a.75.75 0 01.143 1.052l-8 10.5a.75.75 0 01-1.127.075l-4.5-4.5a.75.75 0 011.06-1.06l3.894 3.893 7.48-9.817a.75.75 0 011.05-.143z"
            clipRule="evenodd"
          />
        </svg>
      </span>
      {label}
    </label>
  );
}
