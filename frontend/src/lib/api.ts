import type { AnalysisResponse } from '@/types/analysis';

const API_BASE = '/api/v1';

export async function analyzeResume(
  file: File,
  targetRole: string,
  jobDescription?: string
): Promise<AnalysisResponse> {
  const form = new FormData();
  form.append('file', file);
  form.append('target_role', targetRole);
  if (jobDescription?.trim()) form.append('job_description', jobDescription.trim());

  const res = await fetch(`${API_BASE}/analysis/analyze`, {
    method: 'POST',
    body: form,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `Request failed: ${res.status}`);
  }
  return res.json();
}
