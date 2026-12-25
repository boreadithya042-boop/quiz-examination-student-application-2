import React from 'react';

/**
 * Stacked 3D-style colorful books logo matching Screenshots 1–4.
 */
export function BrandBooksLogo({ size = 32 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 36 36" fill="none" aria-hidden="true">
      {/* Green back book */}
      <rect
        x="4"
        y="7"
        width="16"
        height="21"
        rx="2.5"
        transform="rotate(-12 4 7)"
        fill="#6BD968"
        stroke="#3FA343"
        strokeWidth="1"
      />
      <rect
        x="6.5"
        y="24"
        width="13"
        height="2.5"
        rx="1"
        transform="rotate(-12 6.5 24)"
        fill="#E9FBE8"
      />
      {/* Pink middle book */}
      <rect
        x="11"
        y="8"
        width="15"
        height="21"
        rx="2.5"
        transform="rotate(4 11 8)"
        fill="#F26F8D"
        stroke="#C94B6A"
        strokeWidth="1"
      />
      {/* Blue front book */}
      <rect
        x="16"
        y="10"
        width="15"
        height="21"
        rx="2.5"
        transform="rotate(14 16 10)"
        fill="#4A9FF5"
        stroke="#2E74C4"
        strokeWidth="1"
      />
      <rect
        x="17"
        y="27"
        width="12"
        height="2.4"
        rx="1"
        transform="rotate(14 17 27)"
        fill="#E5F2FF"
      />
    </svg>
  );
}

/**
 * Individual flat pastel-spine book icon for Semester cards (exact green/blue/orange/pink pattern of Screenshot 3).
 */
const BOOK_PALETTES = {
  green: { cover: '#7AD96E', spine: '#4EB145', page: '#F0FCEF' },
  blue: { cover: '#67B7EE', spine: '#3E8EC7', page: '#EEF7FE' },
  orange: { cover: '#EBA078', spine: '#C8784E', page: '#FDF3ED' },
  pink: { cover: '#E97C98', spine: '#C25371', page: '#FCEFF3' },
};

export function SemesterBookIcon({ colorKey = 'green', size = 26 }) {
  const p = BOOK_PALETTES[colorKey] || BOOK_PALETTES.green;
  return (
    <svg width={size} height={size} viewBox="0 0 28 28" fill="none" aria-hidden="true">
      <rect x="6" y="3" width="16" height="22" rx="2.5" fill={p.cover} />
      <rect x="6" y="3" width="3.5" height="22" rx="1.5" fill={p.spine} />
      <rect x="9.5" y="21" width="11.5" height="2.4" rx="1" fill={p.page} />
      <rect x="12" y="7" width="7.5" height="1.8" rx="0.9" fill="rgba(255,255,255,0.65)" />
    </svg>
  );
}

export function ChartIcon({ size = 15 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 20 20" fill="none" aria-hidden="true">
      <rect x="2" y="10" width="3.5" height="7" rx="1" fill="currentColor" opacity="0.7" />
      <rect x="8.25" y="5" width="3.5" height="12" rx="1" fill="currentColor" />
      <rect x="14.5" y="8" width="3.5" height="9" rx="1" fill="currentColor" opacity="0.85" />
    </svg>
  );
}

export function SparkleIcon({ size = 15 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
      <path d="M10 1.5l1.9 5.6L17.5 9l-5.6 1.9L10 16.5l-1.9-5.6L2.5 9l5.6-1.9L10 1.5z" />
    </svg>
  );
}

export function UserIcon({ size = 14 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.9" aria-hidden="true">
      <circle cx="10" cy="6.5" r="3.2" />
      <path d="M3.8 16.5c1-3.2 3.3-4.8 6.2-4.8s5.2 1.6 6.2 4.8" strokeLinecap="round" />
    </svg>
  );
}
