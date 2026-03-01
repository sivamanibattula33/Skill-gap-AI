'use client';

import { useMemo } from 'react';

interface ScoreGaugeProps {
  score: number;
  label?: string;
  size?: number;
}

export function ScoreGauge({ score, label = 'Readiness', size = 160 }: ScoreGaugeProps) {
  const { strokeDash, color } = useMemo(() => {
    const circumference = 2 * Math.PI * 42;
    const pct = Math.min(100, Math.max(0, score)) / 100;
    const strokeDash = `${pct * circumference} ${circumference}`;
    const color = score >= 70 ? '#22c55e' : score >= 40 ? '#eab308' : '#ef4444';
    return { strokeDash, color };
  }, [score]);

  return (
    <div className="flex flex-col items-center">
      <svg width={size} height={size} className="transform -rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r="42"
          fill="none"
          stroke="#e2e8f0"
          strokeWidth="10"
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r="42"
          fill="none"
          stroke={color}
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={strokeDash}
          className="transition-all duration-700"
        />
      </svg>
      <span className="text-3xl font-bold mt-2" style={{ color }}>{Math.round(score)}</span>
      <span className="text-sm text-slate-500">{label}</span>
    </div>
  );
}
