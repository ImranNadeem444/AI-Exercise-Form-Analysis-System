import React, { useId, useState } from "react";

const W = 560;
const H = 180;
const PAD_X = 8;
const PAD_Y = 16;

function buildPath(points) {
  return points.map((p, i) => `${i === 0 ? "M" : "L"}${p.x},${p.y}`).join(" ");
}

export default function DailyProgressChart({ data }) {
  const gradId = useId();
  const [hover, setHover] = useState(null);

  if (!data || data.length === 0) {
    return (
      <div className="mt-6 flex h-40 items-center justify-center rounded-xl border border-dashed border-line text-sm text-ink-muted">
        No sessions yet — your score trend will show up here.
      </div>
    );
  }

  const max = Math.max(...data.map((d) => d.score), 100);
  const min = Math.min(...data.map((d) => d.score), 0);
  const range = max - min || 1;

  const points = data.map((d, i) => ({
    x: PAD_X + (i / (data.length - 1 || 1)) * (W - PAD_X * 2),
    y: PAD_Y + (1 - (d.score - min) / range) * (H - PAD_Y * 2),
    ...d,
  }));

  const linePath = buildPath(points);
  const areaPath = `${linePath} L${points[points.length - 1].x},${H - PAD_Y} L${points[0].x},${H - PAD_Y} Z`;

  const gridLines = [0.25, 0.5, 0.75];

  return (
    <div className="mt-6">
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label="Daily score trend">
        <defs>
          <linearGradient id={gradId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#1565C0" stopOpacity="0.18" />
            <stop offset="100%" stopColor="#1565C0" stopOpacity="0" />
          </linearGradient>
        </defs>

        {gridLines.map((g) => (
          <line
            key={g}
            x1={PAD_X}
            x2={W - PAD_X}
            y1={PAD_Y + g * (H - PAD_Y * 2)}
            y2={PAD_Y + g * (H - PAD_Y * 2)}
            stroke="#E2E8F0"
            strokeWidth="1"
          />
        ))}

        <path d={areaPath} fill={`url(#${gradId})`} />
        <path d={linePath} fill="none" stroke="#1565C0" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />

        {points.map((p, i) => (
          <g key={i} onMouseEnter={() => setHover(i)} onMouseLeave={() => setHover(null)}>
            <circle cx={p.x} cy={p.y} r="10" fill="transparent" />
            <circle
              cx={p.x}
              cy={p.y}
              r={hover === i ? 5 : 3.5}
              fill="#ffffff"
              stroke="#1565C0"
              strokeWidth="2"
              className="transition-all duration-150"
            />
          </g>
        ))}

        {hover !== null && (
          <g>
            <rect
              x={Math.min(Math.max(points[hover].x - 30, 0), W - 60)}
              y={Math.max(points[hover].y - 34, 0)}
              width="60"
              height="24"
              rx="7"
              fill="#1E293B"
            />
            <text
              x={Math.min(Math.max(points[hover].x, 30), W - 30)}
              y={Math.max(points[hover].y - 18, 16)}
              textAnchor="middle"
              fontSize="11"
              fontWeight="600"
              fill="#ffffff"
              fontFamily="Poppins, sans-serif"
            >
              {points[hover].score}%
            </text>
          </g>
        )}
      </svg>

      <div className="mt-2 flex justify-between text-xs text-ink-muted">
        {data.map((d, i) => (
          <span key={i} className={i === 0 || i === data.length - 1 || i === hover ? "font-semibold text-ink" : ""}>
            {d.label}
          </span>
        ))}
      </div>
    </div>
  );
}
