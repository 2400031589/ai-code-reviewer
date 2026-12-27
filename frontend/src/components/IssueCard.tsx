import type { Issue } from "../api/analysis";

const SEVERITY_STYLE: Record<Issue["severity"], string> = {
  Critical: "border-red-700 bg-red-900 text-red-200",
  High: "border-orange-700 bg-orange-900 text-orange-200",
  Medium: "border-amber-700 bg-amber-900 text-amber-200",
  Low: "border-slate-600 bg-slate-800 text-slate-300",
};

interface IssueCardProps {
  issue: Issue;
  onGoTo: (file: string, line: number) => void;
}

export default function IssueCard({ issue, onGoTo }: IssueCardProps) {
  const guide = issue.guide;

  return (
    <article className="space-y-3 rounded-xl border border-slate-800 bg-slate-900 p-4">
      <header className="flex flex-wrap items-start justify-between gap-3">
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <span className={`rounded border px-2 py-0.5 text-xs font-medium ${SEVERITY_STYLE[issue.severity]}`}>
              {issue.severity}
            </span>
            <span className="text-xs text-slate-400">
              {issue.confidence === "confirmed" ? "Confirmed by compiler" : "Static analysis"}
            </span>
            <span className="text-xs text-slate-500">
              {issue.source} {issue.code}
            </span>
          </div>
          <h3 className="font-medium text-slate-100">{issue.title}</h3>
          <p className="text-xs text-slate-400">
            {issue.file}, line {issue.line}
          </p>
        </div>
        <button
          onClick={() => onGoTo(issue.file, issue.line)}
          className="cursor-pointer rounded-lg border border-slate-700 px-3 py-1 text-xs hover:bg-slate-800"
        >
          Go to line
        </button>
      </header>

      <p className="text-sm text-slate-300">{issue.explanation}</p>

      <div>
        <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-500">Your code</p>
        <pre className="overflow-x-auto rounded bg-slate-950 p-3 text-sm text-red-300">
          {issue.original_code || "(empty line)"}
        </pre>
      </div>

      <div className="rounded-lg border border-emerald-900 bg-emerald-950/40 p-3">
        <p className="text-sm text-emerald-200">
          <span className="font-semibold">Suggested fix:</span> {issue.suggestion}
        </p>
      </div>

      {issue.corrected_code !== null && (
        <div>
          <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-500">Corrected code</p>
          <pre className="overflow-x-auto rounded bg-slate-950 p-3 text-sm text-emerald-300">
            {issue.corrected_code}
          </pre>
        </div>
      )}

      {guide && (
        <details open className="rounded-lg border border-sky-900 bg-sky-950/30 p-3">
          <summary className="cursor-pointer text-sm font-semibold text-sky-200">
            Beginner guide: what this means and how to fix it
          </summary>

          <div className="mt-3 space-y-3 text-sm text-slate-300">
            <p>
              <span className="font-semibold text-sky-300">Concept:</span> {guide.concept}
            </p>
            <p>
              <span className="font-semibold text-sky-300">What happened:</span> {guide.what_happened}
            </p>

            <div>
              <p className="font-semibold text-sky-300">How to fix, step by step:</p>
              <ol className="ml-5 list-decimal space-y-1">
                {guide.how_to_fix.map((step, i) => (
                  <li key={i}>{step}</li>
                ))}
              </ol>
            </div>

            <p>
              <span className="font-semibold text-sky-300">How to avoid it next time:</span> {guide.how_to_avoid}
            </p>

            {guide.example_bad && (
              <div>
                <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-red-400">Wrong</p>
                <pre className="overflow-x-auto rounded bg-slate-950 p-3 text-xs text-red-300">{guide.example_bad}</pre>
              </div>
            )}
            {guide.example_good && (
              <div>
                <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-emerald-400">Right</p>
                <pre className="overflow-x-auto rounded bg-slate-950 p-3 text-xs text-emerald-300">{guide.example_good}</pre>
              </div>
            )}
          </div>
        </details>
      )}

      <p className="text-xs text-slate-500">
        This is a suggestion only. Your code is not changed until you edit it and click Save.
      </p>
    </article>
  );
}