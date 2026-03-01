'use client';

import type { AnalysisResponse } from '@/types/analysis';
import { ScoreGauge } from './ScoreGauge';
import { SkillsChart } from './SkillsChart';

interface DashboardProps {
  data: AnalysisResponse;
}

export function Dashboard({ data }: DashboardProps) {
  const { readiness_score, target_role, skill_matches, gaps, roadmap, resume_skills_count, job_skills_count } = data;

  return (
    <div className="space-y-8 animate-in fade-in zoom-in-95 duration-500">
      <div className="glass-panel p-6 rounded-2xl flex flex-col md:flex-row items-center md:items-start justify-between gap-6">
        <div className="text-center md:text-left">
          <h1 className="text-3xl font-bold text-white bg-clip-text text-transparent bg-gradient-to-r from-sky-400 to-indigo-400">Analysis: {target_role}</h1>
          <p className="text-sky-200/80 text-sm mt-2 font-medium">
            Resume skills: {resume_skills_count} <span className="mx-2 text-slate-600">•</span> Job skills: {job_skills_count}
          </p>
        </div>
        <div className="bg-slate-900/50 p-4 rounded-xl border border-slate-800 shadow-inner">
          <ScoreGauge score={readiness_score} />
        </div>
      </div>

      <div className="glass-panel p-6 rounded-2xl">
        <SkillsChart skillMatches={skill_matches} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="glass-panel rounded-2xl p-6">
          <h2 className="text-xl font-bold text-white mb-4 flex items-center">
            <span className="bg-green-500/20 text-green-400 p-1.5 rounded-lg mr-3">✓</span>
            Skill matches
          </h2>
          <ul className="space-y-3 max-h-64 overflow-y-auto pr-2 custom-scrollbar">
            {skill_matches.map((m, i) => (
              <li key={i} className="flex items-center justify-between text-sm bg-slate-800/30 p-3 rounded-xl border border-slate-700/30">
                <span className="font-semibold text-slate-200">{m.skill}</span>
                <span
                  className={`px-3 py-1 rounded-full text-xs font-bold tracking-wide ${m.match_status === 'matched'
                      ? 'bg-green-500/10 text-green-400 border border-green-500/20'
                      : m.match_status === 'gap'
                        ? 'bg-red-500/10 text-red-400 border border-red-500/20'
                        : 'bg-sky-500/10 text-sky-400 border border-sky-500/20'
                    }`}
                >
                  {m.match_status.toUpperCase()}
                  {m.similarity != null ? ` ${(m.similarity * 100).toFixed(0)}%` : ''}
                </span>
              </li>
            ))}
          </ul>
        </div>

        <div className="glass-panel rounded-2xl p-6">
          <h2 className="text-xl font-bold text-white mb-4 flex items-center">
            <span className="bg-red-500/20 text-red-400 p-1.5 rounded-lg mr-3">✗</span>
            Gaps to address
          </h2>
          {gaps.length === 0 ? (
            <div className="bg-green-500/10 border border-green-500/20 rounded-xl p-6 text-center">
              <p className="text-green-400 font-medium">No critical gaps identified. You're looking solid!</p>
            </div>
          ) : (
            <ul className="space-y-3 max-h-64 overflow-y-auto pr-2 custom-scrollbar">
              {gaps.map((g, i) => (
                <li key={i} className="text-sm bg-slate-800/30 p-4 rounded-xl border border-slate-700/30">
                  <span className="font-bold text-red-300 text-base">{g.skill}</span>
                  {g.suggestion && <p className="text-slate-400 mt-1 leading-relaxed">{g.suggestion}</p>}
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      <div className="glass-panel rounded-2xl p-6 relative overflow-hidden">
        <div className="absolute top-0 right-0 w-64 h-64 bg-indigo-600/10 rounded-full blur-[80px]" />
        <h2 className="text-xl font-bold text-white mb-6 relative z-10 flex items-center">
          <span className="bg-indigo-500/20 text-indigo-400 p-1.5 rounded-lg mr-3">🚀</span>
          30-day improvement roadmap
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 relative z-10">
          {roadmap.map((r, i) => (
            <div key={i} className="bg-slate-900/50 border border-slate-700/50 rounded-xl p-5 hover:border-sky-500/50 transition-colors">
              <span className="inline-block px-3 py-1 mb-3 text-xs font-bold text-sky-300 bg-sky-900/40 rounded-full border border-sky-700/50">
                {r.day_range}
              </span>
              <p className="font-bold text-white text-lg mb-2">{r.focus_area}</p>
              <ul className="space-y-2 text-sm text-slate-300 mb-4">
                {r.actions.map((a, j) => (
                  <li key={j} className="flex items-start">
                    <span className="text-sky-500 mr-2 mt-0.5">•</span>
                    <span className="leading-relaxed">{a}</span>
                  </li>
                ))}
              </ul>
              {r.success_metric && (
                <div className="mt-auto pt-3 border-t border-slate-700/50 flex items-center text-xs font-semibold text-indigo-300">
                  <span className="mr-2">🎯</span> {r.success_metric}
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
