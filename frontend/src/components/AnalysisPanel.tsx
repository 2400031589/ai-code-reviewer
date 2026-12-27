import { useState } from "react";
import type { AnalysisReport, InputFile, Issue, RawOutput } from "../api/analysis";
import IssueCard from "./IssueCard";
import ExportReportButton from "./ExportReportButton";

type Tab =
  | "overview"
  | "input"
  | "output"
  | "bugs"
  | "security"
  | "performance"
  | "quality"
  | "tests"
  | "fixes";

const TABS: { key: Tab; label: string }[] = [
  { key: "overview", label: "Overview" },
  { key: "input", label: "Input" },
  { key: "output", label: "Output" },
  { key: "bugs", label: "Bugs" },
  { key: "security", label: "Security" },
  { key: "performance", label: "Performance" },
  { key: "quality", label: "Code Quality" },
  { key: "tests", label: "Test Results" },
  { key: "fixes", label: "Suggested Fixes" },
];

const SEVERITY_ORDER: Record<Issue["severity"], number> = { Critical: 0, High: 1, Medium: 2, Low: 3 };

const CATEGORY_FOR_TAB: Partial<Record<Tab, Issue["category"]>> = {
  bugs: "bug",
  security: "security",
  performance: "performance",
  quality: "quality",
};

const PHASE_NOTE: Partial<Record<Tab, string>> = {
  security: "Java security checks arrive in Phase 6. Python security checks use Ruff's S rules.",
  tests: "Test generation and isolated test runs arrive in Phase 7.",
};

interface AnalysisPanelProps {
  report: AnalysisReport;
  onGoTo: (file: string, line: number) => void;
}

export default function AnalysisPanel({ report, onGoTo }: AnalysisPanelProps) {
  const [tab, setTab] = useState<Tab>("overview");

  const sorted = [...report.issues].sort(
    (a, b) =>
      SEVERITY_ORDER[a.severity] - SEVERITY_ORDER[b.severity] ||
      a.file.localeCompare(b.file) ||
      a.line - b.line
  );

  const categoryFilter = CATEGORY_FOR_TAB[tab];
  const visible = categoryFilter ? sorted.filter((i) => i.category === categoryFilter) : sorted;

  return (
    <section className="space-y-4 rounded-xl border border-slate-800 bg-slate-900 p-5">
      <header className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold">Analysis report</h2>
          <p className="text-xs text-slate-500">
            Review #{report.review_id} · {report.files_analyzed} file(s) analyzed · saved to history
          </p>
        </div>
        <ExportReportButton report={report} />
      </header>

      <nav className="flex flex-wrap gap-1 border-b border-slate-800 pb-2">
        {TABS.map((t) => {
          const category = CATEGORY_FOR_TAB[t.key];
          const count = category ? sorted.filter((i) => i.category === category).length : null;
          return (
            <button
              key={t.key}
              onClick={() => setTab(t.key)}
              className={`cursor-pointer rounded-lg px-3 py-1.5 text-sm ${
                tab === t.key ? "bg-slate-800 text-white" : "text-slate-400 hover:bg-slate-800/60"
              }`}
            >
              {t.label}
              {count !== null && <span className="ml-1.5 text-xs text-slate-500">{count}</span>}
            </button>
          );
        })}
      </nav>

      {tab === "overview" && <Overview report={report} />}

      {tab === "input" && <InputView inputs={report.inputs} />}

      {tab === "output" && <OutputView outputs={report.raw_output} issueCount={report.issues.length} />}

      {tab === "tests" && <Empty text={PHASE_NOTE.tests!} />}

      {tab === "fixes" && (
        <IssueList
          issues={sorted.filter((i) => i.suggestion)}
          onGoTo={onGoTo}
          emptyText="No suggestions. Either no issues were found or the tools did not run."
        />
      )}

      {(tab === "bugs" || tab === "security" || tab === "performance" || tab === "quality") && (
        <>
          {PHASE_NOTE[tab] && <p className="text-xs text-slate-500">{PHASE_NOTE[tab]}</p>}
          <IssueList issues={visible} onGoTo={onGoTo} emptyText="No issues in this category." />
        </>
      )}
    </section>
  );
}

function Overview({ report }: { report: AnalysisReport }) {
  const s = report.summary;
  const stats: { label: string; value: number; color: string }[] = [
    { label: "Total issues", value: s.total, color: "text-slate-100" },
    { label: "Critical", value: s.critical, color: "text-red-400" },
    { label: "High", value: s.high, color: "text-orange-400" },
    { label: "Medium", value: s.medium, color: "text-amber-400" },
    { label: "Low", value: s.low, color: "text-slate-300" },
  ];

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
        {stats.map((stat) => (
          <div key={stat.label} className="rounded-lg border border-slate-800 bg-slate-950 p-3">
            <p className="text-xs text-slate-400">{stat.label}</p>
            <p className={`mt-1 text-2xl font-semibold ${stat.color}`}>{stat.value}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-2 gap-3 text-sm text-slate-300 sm:grid-cols-4">
        <p>Bugs: {s.bugs}</p>
        <p>Security: {s.security}</p>
        <p>Performance: {s.performance}</p>
        <p>Code quality: {s.quality}</p>
      </div>

      <div className="space-y-1 text-sm text-slate-400">
        <p>Tools run: {report.tools_run.length ? report.tools_run.join(", ") : "none"}</p>
        {report.notes.map((note) => (
          <p key={note} className="text-amber-300">
            {note}
          </p>
        ))}
        {report.skipped.length > 0 && (
          <details>
            <summary className="cursor-pointer">
              Skipped {report.skipped.length} file(s), not a supported language
            </summary>
            <ul className="mt-1 list-inside list-disc text-xs text-slate-500">
              {report.skipped.map((f) => (
                <li key={f}>{f}</li>
              ))}
            </ul>
          </details>
        )}
      </div>

      <p className="text-xs text-slate-500">
        Confirmed issues come from the compiler and always need fixing. Static issues come from linter rules and
        should be checked in context.
      </p>
    </div>
  );
}

function InputView({ inputs }: { inputs: InputFile[] }) {
  if (inputs.length === 0) return <Empty text="No files were analyzed." />;

  return (
    <div className="space-y-4">
      <p className="text-xs text-slate-500">
        These are the exact files the tools read, from the saved workspace copy. Unsaved editor changes are not
        included.
      </p>
      {inputs.map((file) => {
        const lines = file.content.split("\n");
        return (
          <div key={file.path} className="overflow-hidden rounded-lg border border-slate-800 bg-slate-950">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800 px-3 py-2 text-sm">
              <span className="text-slate-200">{file.path}</span>
              <span className="text-xs text-slate-500">
                {file.language} · {lines.length} line(s)
              </span>
            </div>
            <pre className="max-h-96 overflow-auto p-3 font-mono text-xs text-slate-300">
              {lines.map((line, i) => (
                <div key={i} className="whitespace-pre">
                  <span className="mr-4 inline-block w-8 select-none text-right text-slate-600">{i + 1}</span>
                  {line}
                </div>
              ))}
            </pre>
          </div>
        );
      })}
    </div>
  );
}

function OutputView({ outputs, issueCount }: { outputs: RawOutput[]; issueCount: number }) {
  if (outputs.length === 0) return <Empty text="No tool output. No supported files were checked." />;

  return (
    <div className="space-y-4">
      <p className="text-xs text-slate-500">
        Exactly what each tool printed. The report shows {issueCount} issue(s), parsed from this output. Ruff prints
        JSON, so its stdout is raw data.
      </p>
      {outputs.map((out, i) => (
        <div key={i} className="space-y-2 rounded-lg border border-slate-800 bg-slate-950 p-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="text-sm font-medium text-slate-200">{out.tool}</span>
            <code className="text-xs text-slate-500">{out.command}</code>
          </div>
          <OutputBlock label="stdout" text={out.stdout} />
          <OutputBlock label="stderr" text={out.stderr} />
        </div>
      ))}
    </div>
  );
}

function OutputBlock({ label, text }: { label: string; text: string }) {
  return (
    <div>
      <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-500">{label}</p>
      <pre className="max-h-72 overflow-auto rounded bg-slate-900 p-3 font-mono text-xs text-slate-300">
        {text.trim() ? text : "(empty)"}
      </pre>
    </div>
  );
}

function IssueList({
  issues,
  onGoTo,
  emptyText,
}: {
  issues: Issue[];
  onGoTo: (file: string, line: number) => void;
  emptyText: string;
}) {
  if (issues.length === 0) return <Empty text={emptyText} />;
  return (
    <div className="space-y-3">
      {issues.map((issue) => (
        <IssueCard key={issue.id} issue={issue} onGoTo={onGoTo} />
      ))}
    </div>
  );
}

function Empty({ text }: { text: string }) {
  return <p className="text-sm text-slate-400">{text}</p>;
}