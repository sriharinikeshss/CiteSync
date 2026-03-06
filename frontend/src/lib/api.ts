export const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface CitationIssue {
  severity: string;
  code: string;
  message: string;
  location?: string;
}

export interface ComplianceReport {
  score: number;
  label: string;
  formatting_issues: string[];
  citation_issues: CitationIssue[];
  structural_issues: string[];
  changes_applied: string[];
}

export interface PipelineResult {
  success: boolean;
  ai_active: boolean;
  result_id?: string;
  original_text: string;
  formatted_text: string;
  compliance: ComplianceReport;
}

export async function formatManuscript(
  file: File,
  style: string,
  customGuidelines = ''
): Promise<PipelineResult> {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('style', style);
  formData.append('custom_guidelines', customGuidelines);

  const res = await fetch(`${API_BASE}/format`, { method: 'POST', body: formData });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  return res.json();
}

export function triggerNativeDownload(url: string) {
  const a = document.createElement('a');
  a.href = url;
  a.style.display = 'none';
  document.body.appendChild(a);
  a.click();
  a.remove();
}

export function downloadFormattedFile(result: PipelineResult) {
  if (!result.result_id) return;
  triggerNativeDownload(`/api/download/${result.result_id}`);
}

export function downloadFormattedMarkdown(result: PipelineResult) {
  if (!result.result_id) return;
  triggerNativeDownload(`/api/download-md/${result.result_id}`);
}
