import React, { useId } from 'react';

interface FikihEmblemProps {
  size?: number;
  className?: string;
  spinning?: boolean;
}

/**
 * Crisp SVG Islamic geometric octagram (Rub el Hizb) framing an open kitab mark.
 * Replaces generic sci-fi orbs with a domain-authentic, sharp-edged literary emblem.
 */
export const FikihEmblem: React.FC<FikihEmblemProps> = ({
  size = 58,
  className = '',
  spinning = false,
}) => {
  const uid = useId().replace(/:/g, '');
  const strokeId = `fikihStroke-${uid}`;
  const fillId = `fikihFill-${uid}`;

  return (
    <div
      data-testid="fikih-emblem"
      className={`relative inline-flex items-center justify-center select-none ${className}`}
      style={{ width: size, height: size }}
      aria-hidden="true"
    >
      <svg
        width={size}
        height={size}
        viewBox="0 0 64 64"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className={spinning ? 'animate-[spin_12s_linear_infinite]' : ''}
      >
        <defs>
          <linearGradient id={strokeId} x1="8" y1="8" x2="56" y2="56" gradientUnits="userSpaceOnUse">
            <stop offset="0%" stopColor="#7DD3FC" />
            <stop offset="55%" stopColor="#22A7E0" />
            <stop offset="100%" stopColor="#38BDF8" stopOpacity="0.65" />
          </linearGradient>
          <radialGradient id={fillId} cx="50%" cy="45%" r="55%">
            <stop offset="0%" stopColor="#14293D" />
            <stop offset="100%" stopColor="#0B111A" />
          </radialGradient>
        </defs>

        {/* Rub el Hizb octagram (two crisp rotated squares) */}
        <rect
          x="14"
          y="14"
          width="36"
          height="36"
          rx="4"
          fill={`url(#${fillId})`}
          stroke={`url(#${strokeId})`}
          strokeWidth="1.6"
        />
        <rect
          x="14"
          y="14"
          width="36"
          height="36"
          rx="4"
          transform="rotate(45 32 32)"
          fill={`url(#${fillId})`}
          fillOpacity="0.72"
          stroke={`url(#${strokeId})`}
          strokeWidth="1.6"
        />

        {/* Minimalist open kitab (book) inside center */}
        <path
          d="M21 27.5C21 26.4 21.9 25.5 23 25.5H27.8C29.8 25.5 31.4 26.6 32 28.1C32.6 26.6 34.2 25.5 36.2 25.5H41C42.1 25.5 43 26.4 43 27.5V38.2C43 39.2 42.2 40 41.2 40H36C34.2 40 32.8 40.7 32 41.8C31.2 40.7 29.8 40 28 40H22.8C21.8 40 21 39.2 21 38.2V27.5Z"
          stroke="#E2E8F0"
          strokeWidth="1.65"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <path
          d="M32 28.2V41.5"
          stroke="#7DD3FC"
          strokeWidth="1.5"
          strokeLinecap="round"
        />
        <circle cx="32" cy="21" r="1.5" fill="#7DD3FC" />
      </svg>
    </div>
  );
};
