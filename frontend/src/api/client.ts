export interface RecentReview {
  id: number;
  title: string;
  source_type: string;
  bugs_found: number;
  created_at: string;
}

export interface DashboardStats {
  total_files_analyzed: number;
  total_bugs_detected: number;
  critical_issues: number;
  security_issues: number;
  successful_tests: number;
  recent_reviews: RecentReview[];
}

export interface HealthResponse {
  status: string;
  app: string;
}

async function getJson<T>(url: string): Promise<T> {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Request to ${url} failed with status ${response.status}`);
  }
  return (await response.json()) as T;
}

export function fetchHealth(): Promise<HealthResponse> {
  return getJson<HealthResponse>("/api/health");
}

export function fetchDashboardStats(): Promise<DashboardStats> {
  return getJson<DashboardStats>("/api/dashboard/stats");
}