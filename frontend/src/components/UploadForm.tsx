'use client';

import { useState } from 'react';

interface UploadFormProps {
  onSuccess: (file: File, targetRole: string, jobDescription: string) => void;
  onError: (message: string) => void;
  loading: boolean;
}

export function UploadForm({ onSuccess, onError, loading }: UploadFormProps) {
  const [file, setFile] = useState<File | null>(null);
  const [targetRole, setTargetRole] = useState('');
  const [jobDescription, setJobDescription] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) {
      onError('Please select a PDF resume.');
      return;
    }
    if (!targetRole.trim()) {
      onError('Please enter the target job role.');
      return;
    }
    if (file.type !== 'application/pdf') {
      onError('Only PDF files are allowed.');
      return;
    }
    onSuccess(file, targetRole.trim(), jobDescription);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6 max-w-xl">
      <div>
        <label className="block text-sm font-semibold text-slate-200 mb-2">Resume (PDF)</label>
        <div className="relative">
          <input
            type="file"
            accept="application/pdf"
            onChange={(e) => setFile(e.target.files?.[0] ?? null)}
            className="block w-full text-sm text-slate-400 
              file:mr-4 file:py-2.5 file:px-4 file:rounded-xl file:border file:border-sky-500/20 
              file:bg-sky-500/10 file:text-sky-400 file:font-semibold
              hover:file:bg-sky-500/20 file:transition-colors cursor-pointer"
          />
        </div>
      </div>
      <div>
        <label className="block text-sm font-semibold text-slate-200 mb-2">Target job role <span className="text-sky-400">*</span></label>
        <input
          type="text"
          value={targetRole}
          onChange={(e) => setTargetRole(e.target.value)}
          placeholder="e.g. Senior Data Engineer"
          className="w-full rounded-xl border border-slate-700/50 bg-slate-900/50 px-4 py-3 text-white placeholder-slate-500 
            focus:outline-none focus:ring-2 focus:ring-sky-500/50 focus:border-sky-500/50 transition-all"
        />
      </div>
      <div>
        <label className="block text-sm font-semibold text-slate-200 mb-2">Job description (optional)</label>
        <textarea
          value={jobDescription}
          onChange={(e) => setJobDescription(e.target.value)}
          placeholder="Paste the full job description for better skill matching..."
          rows={4}
          className="w-full rounded-xl border border-slate-700/50 bg-slate-900/50 px-4 py-3 text-white placeholder-slate-500 
            focus:outline-none focus:ring-2 focus:ring-sky-500/50 focus:border-sky-500/50 transition-all resize-none"
        />
      </div>
      <button
        type="submit"
        disabled={loading}
        className="w-full py-3 px-4 rounded-xl bg-gradient-to-r from-sky-500 to-indigo-600 text-white font-bold 
          hover:from-sky-400 hover:to-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 
          disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg shadow-sky-900/20"
      >
        {loading ? (
          <span className="flex items-center justify-center">
            <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            Analyzing profile...
          </span>
        ) : 'Analyze readiness'}
      </button>
    </form>
  );
}
