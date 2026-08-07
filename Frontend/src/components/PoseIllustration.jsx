import React from "react";


export default function PoseIllustration() {
  return (
    <div className="relative mx-auto w-full max-w-sm animate-float">
      <svg viewBox="0 0 320 300" fill="none" xmlns="http://www.w3.org/2000/svg" className="w-full">
        {/* soft ground shadow */}
        <ellipse cx="160" cy="272" rx="90" ry="10" fill="#1565C0" opacity="0.06" />

        {/* body silhouette, athletic squat pose */}
        <path
          d="M150 60c0-11 9-20 20-20s20 9 20 20-9 20-20 20-20-9-20-20z
             M140 88c8-6 20-9 30-9s22 3 30 9c10 8 14 20 14 34v46c0 8-6 14-13 14h-4l-3 50c0 6-5 10-10 10h-8c-5 0-9-4-10-9l-7-51h-8l-7 51c-1 5-5 9-10 9h-8c-5 0-10-4-10-10l-3-50h-4c-7 0-13-6-13-14v-46c0-14 4-26 14-34z"
          fill="#1565C0"
          opacity="0.10"
        />

        {/* skeleton connections (drawn on load) */}
        <g stroke="#00BFA5" strokeWidth="2.5" strokeLinecap="round" opacity="0.9">
          <line x1="160" y1="52" x2="160" y2="90" pathLength="300" className="animate-drawLine" strokeDasharray="300" />
          <line x1="160" y1="90" x2="120" y2="115" pathLength="300" className="animate-drawLine" strokeDasharray="300" />
          <line x1="160" y1="90" x2="200" y2="115" pathLength="300" className="animate-drawLine" strokeDasharray="300" />
          <line x1="160" y1="90" x2="160" y2="150" pathLength="300" className="animate-drawLine" strokeDasharray="300" />
          <line x1="160" y1="150" x2="122" y2="180" pathLength="300" className="animate-drawLine" strokeDasharray="300" />
          <line x1="160" y1="150" x2="198" y2="180" pathLength="300" className="animate-drawLine" strokeDasharray="300" />
          <line x1="122" y1="180" x2="128" y2="235" pathLength="300" className="animate-drawLine" strokeDasharray="300" />
          <line x1="198" y1="180" x2="192" y2="235" pathLength="300" className="animate-drawLine" strokeDasharray="300" />
        </g>

        {/* joint keypoints */}
        <g fill="#1565C0">
          <circle cx="160" cy="45" r="9" />
          <circle cx="160" cy="90" r="5" className="animate-pulseDot" />
          <circle cx="120" cy="115" r="5" className="animate-pulseDot" style={{ animationDelay: "0.2s" }} />
          <circle cx="200" cy="115" r="5" className="animate-pulseDot" style={{ animationDelay: "0.4s" }} />
          <circle cx="160" cy="150" r="5" className="animate-pulseDot" style={{ animationDelay: "0.6s" }} />
          <circle cx="122" cy="180" r="5" fill="#00BFA5" className="animate-pulseDot" style={{ animationDelay: "0.8s" }} />
          <circle cx="198" cy="180" r="5" fill="#00BFA5" className="animate-pulseDot" style={{ animationDelay: "1s" }} />
          <circle cx="128" cy="235" r="5" className="animate-pulseDot" style={{ animationDelay: "1.2s" }} />
          <circle cx="192" cy="235" r="5" className="animate-pulseDot" style={{ animationDelay: "1.4s" }} />
        </g>

        {/* confidence badge, like a model output overlay */}
        <g>
          <rect x="196" y="60" width="80" height="26" rx="13" fill="white" stroke="#E2E8F0" />
          <circle cx="212" cy="73" r="4" fill="#00BFA5" />
          <text x="222" y="77" fontSize="11" fontFamily="Poppins, sans-serif" fontWeight="600" fill="#1E293B">
            97% form
          </text>
        </g>
      </svg>
    </div>
  );
}
