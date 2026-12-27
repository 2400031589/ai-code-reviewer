export interface Guide {
  concept: string;
  what_happened: string;
  how_to_fix: string[];
  how_to_avoid: string;
  example_bad: string | null;
  example_good: string | null;
}

export interface Issue {
  id: number;
  file: string;
  line: number;
  column: number;
  severity: "Critical" | "High" | "Medium" | "Low";
  category: "bug" | "security" | "performance" | "quality";
  source: string;
  confidence: "confirmed" | "static";
  code: string;
  title: string;
  explanation: string;
  original_code: string;
  suggestion: string;
  corrected_code: string | null;
  guide: Guide | null;
}

export interface AnalysisSummary {
  total: number;
  critical: number;
  high: number;
  medium: number;
  low: number;
  bugs: number;
  security: number;
  performance: number;
  quality: number;
}

export interface InputFile {
  path: string;
  language: string;
  content: string;
}

export interface RawOutput {
  tool: string;
  command: string;
  stdout: string;
  stderr: string;
}

export interface AnalysisReport {
  review_id: number;
  workspace_id: string;
  files_analyzed: number;
  skipped: string[];
  tools_run: string[];
  notes: string[];
  summary: AnalysisSummary;
  issues: Issue[];
  inputs: InputFile[];
  raw_output: RawOutput[];
}

export async function analyzeWorkspace(workspaceId: string, title?: string): Promise<AnalysisReport> {
  const response = await fetch(`/api/workspaces/${workspaceId}/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title: title ?? null }),
  });
  if (!response.ok) {
    const body = (await response.json().catch(() => ({}))) as { detail?: string };
    throw new Error(body.detail ?? `Analysis failed with status ${response.status}`);
  }
  return (await response.json()) as AnalysisReport;
}