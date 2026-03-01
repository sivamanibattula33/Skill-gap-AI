'use client';

import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
} from 'chart.js';
import { Doughnut, Bar } from 'react-chartjs-2';
import type { SkillMatch } from '@/types/analysis';

ChartJS.register(
  ArcElement,
  Tooltip,
  Legend,
  CategoryScale,
  LinearScale,
  BarElement,
  Title
);

interface SkillsChartProps {
  skillMatches: SkillMatch[];
}

export function SkillsChart({ skillMatches }: SkillsChartProps) {
  const matched = skillMatches.filter((m) => m.match_status === 'matched').length;
  const gap = skillMatches.filter((m) => m.match_status === 'gap').length;
  const bonus = skillMatches.filter((m) => m.match_status === 'bonus').length;

  const doughnutData = {
    labels: ['Matched', 'Gaps', 'Bonus'],
    datasets: [
      {
        data: [matched, gap, bonus],
        backgroundColor: ['#22c55e', '#ef4444', '#0ea5e9'],
        borderWidth: 0,
      },
    ],
  };

  const topMatches = skillMatches
    .filter((m) => m.match_status === 'matched' && m.similarity != null)
    .sort((a, b) => (b.similarity ?? 0) - (a.similarity ?? 0))
    .slice(0, 8);

  const barData = {
    labels: topMatches.map((m) => m.skill),
    datasets: [
      {
        label: 'Similarity',
        data: topMatches.map((m) => (m.similarity ?? 0) * 100),
        backgroundColor: 'rgba(14, 165, 233, 0.7)',
        borderColor: '#0284c7',
        borderWidth: 1,
      },
    ],
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
      <div className="glass-panel rounded-xl p-4">
        <h3 className="text-sm font-semibold text-slate-200 mb-3">Skill match distribution</h3>
        <div className="h-48 flex items-center justify-center">
          <Doughnut
            data={doughnutData}
            options={{
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                legend: {
                  position: 'bottom',
                  labels: { color: '#e2e8f0' } // slate-200 
                }
              },
            }}
          />
        </div>
      </div>
      <div className="glass-panel rounded-xl p-4">
        <h3 className="text-sm font-semibold text-slate-200 mb-3">Top matched skills (similarity %)</h3>
        <div className="h-48">
          <Bar
            data={barData}
            options={{
              indexAxis: 'y',
              responsive: true,
              maintainAspectRatio: false,
              scales: {
                x: {
                  max: 100,
                  ticks: { stepSize: 20, color: '#94a3b8' }, // slate-400
                  grid: { color: 'rgba(148, 163, 184, 0.1)' }
                },
                y: {
                  ticks: { color: '#e2e8f0' }, // slate-200
                  grid: { display: false }
                }
              },
              plugins: { legend: { display: false } },
            }}
          />
        </div>
      </div>
    </div>
  );
}
