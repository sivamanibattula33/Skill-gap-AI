'use client';

import { useState } from 'react';
import { analyzeResume } from '@/lib/api';
import type { AnalysisResponse } from '@/types/analysis';
import { Dashboard } from '@/components/Dashboard';
import { UploadForm } from '@/components/UploadForm';

export default function Home() {
  const [result, setResult] = useState<AnalysisResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleAnalyze = async (file: File, targetRole: string, jobDescription: string) => {
    setLoading(true);
    setError(null);
    try {
      const data = await analyzeResume(file, targetRole, jobDescription);
      setResult(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Analysis failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen font-sans text-slate-100 relative overflow-hidden">
      {/* Subtle modern glowing effect */}
      <div className="absolute top-[-10%] left-[-10%] w-[50%] h-[50%] bg-sky-600/20 rounded-full blur-[120px] pointer-events-none" />
      <div className="absolute bottom-[-10%] right-[-10%] w-[50%] h-[50%] bg-indigo-600/20 rounded-full blur-[120px] pointer-events-none" />

      <header className="glass-panel sticky top-0 z-50 border-b-0 border-slate-800/50">
        <div className="max-w-5xl mx-auto px-6 py-5 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-black tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-sky-400 to-indigo-500">
              SkillGap AI
            </h1>
            <p className="text-sm font-medium text-slate-400 mt-1">Resume & readiness analyzer</p>
          </div>
        </div>
      </header>

      <div className="max-w-5xl mx-auto px-6 py-12 relative z-10">
        {!result ? (
          <div className="glass-panel rounded-2xl p-8 max-w-2xl mx-auto">
            <h2 className="text-xl font-bold text-white mb-6">Analyze your career gap</h2>
            {error && (
              <div className="mb-6 p-4 rounded-xl border border-red-900/50 bg-red-950/30 text-red-400 text-sm font-medium">{error}</div>
            )}
            <UploadForm onSuccess={handleAnalyze} onError={setError} loading={loading} />
          </div>
        ) : (
          <div className="animate-in fade-in slide-in-from-bottom-4 duration-500">
            <button
              type="button"
              onClick={() => setResult(null)}
              className="mb-6 group flex items-center text-sm font-medium text-sky-400 hover:text-sky-300 transition-colors"
            >
              <span className="mr-2 group-hover:-translate-x-1 transition-transform">←</span>
              Start New Analysis
            </button>
            <Dashboard data={result} />
          </div>
        )}
      </div>
    </main>
  );
}
