import type { AnalysisReport } from "../api/analysis";
import { buildMarkdownReport, downloadMarkdown } from "../utils/reportExport";

interface ExportReportButtonProps {
  report: AnalysisReport;
}

export default function ExportReportButton({ report }: ExportReportButtonProps) {
  const handleDownload = () => {
    const now = new Date();
    const stamp = now.toISOString().slice(0, 16).replace(/[:T]/g, "-");
    const markdown = buildMarkdownReport(report, now.toLocaleString());
    downloadMarkdown(`analysis-report-${report.review_id}-${stamp}.md`, markdown);
  };

  return (
    <button
      onClick={handleDownload}
      className="cursor-pointer rounded-lg border border-slate-700 px-3 py-1.5 text-sm hover:bg-slate-800"
    >
      Download report (.md)
    </button>
  );
}