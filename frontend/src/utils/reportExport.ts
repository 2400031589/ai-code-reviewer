import type { AnalysisReport, Issue } from "../api/analysis";

const SEVERITY_ORDER: Record<Issue["severity"], number> = { Critical: 0, High: 1, Medium: 2, Low: 3 };

// Wrap code in a fence. Backticks inside the code are replaced so the fence cannot break.
function codeBlock(text: string): string {
  return "```\n" + text.replace(/```/g, "'''") + "\n```";
}

function issueSection(issue: Issue, number: number): string {
  const lines = [
    `### ${number}. ${issue.title}`,
    "",
    `- **Severity:** ${issue.severity}`,
    `- **Confidence:** ${issue.confidence === "confirmed" ? "Confirmed by compiler" : "Static analysis"}`,
    `- **Source:** ${issue.source} ${issue.code}`,
    `- **Location:** ${issue.file}, line ${issue.line}`,
    "",
    `**Why it is a problem:** ${issue.explanation}`,
    "",
    "**Your code:**",
    codeBlock(issue.original_code || "(empty line)"),
    "",
    `**Suggested fix:** ${issue.suggestion}`,
  ];

  if (issue.corrected_code !== null) {
    lines.push("", "**Corrected code:**", codeBlock(issue.corrected_code));
  }

  if (issue.guide) {
    const g = issue.guide;
    lines.push(
      "",
      "**Beginner guide**",
      "",
      `- **Concept:** ${g.concept}`,
      `- **What happened:** ${g.what_happened}`,
      "- **How to fix, step by step:**"
    );
    g.how_to_fix.forEach((step, i) => lines.push(`  ${i + 1}. ${step}`));
    lines.push(`- **How to avoid it next time:** ${g.how_to_avoid}`);
    if (g.example_bad) lines.push("", "Wrong:", codeBlock(g.example_bad));
    if (g.example_good) lines.push("", "Right:", codeBlock(g.example_good));
  }

  return lines.join("\n");
}

export function buildMarkdownReport(report: AnalysisReport, generatedAt: string): string {
  const s = report.summary;
  const issues = [...report.issues].sort(
    (a, b) =>
      SEVERITY_ORDER[a.severity] - SEVERITY_ORDER[b.severity] ||
      a.file.localeCompare(b.file) ||
      a.line - b.line
  );

  const out: string[] = [];

  out.push(`# Code Analysis Report`);
  out.push("");
  out.push(`- **Review ID:** ${report.review_id}`);
  out.push(`- **Generated:** ${generatedAt}`);
  out.push(`- **Files analyzed:** ${report.files_analyzed}`);
  out.push(`- **Tools run:** ${report.tools_run.length ? report.tools_run.join(", ") : "none"}`);
  out.push("");

  out.push("## Summary");
  out.push("");
  out.push("| Measure | Count |");
  out.push("|---|---|");
  out.push(`| Total issues | ${s.total} |`);
  out.push(`| Critical | ${s.critical} |`);
  out.push(`| High | ${s.high} |`);
  out.push(`| Medium | ${s.medium} |`);
  out.push(`| Low | ${s.low} |`);
  out.push(`| Bugs | ${s.bugs} |`);
  out.push(`| Security | ${s.security} |`);
  out.push(`| Performance | ${s.performance} |`);
  out.push(`| Code quality | ${s.quality} |`);
  out.push("");

  if (report.notes.length > 0) {
    out.push("## Notes");
    out.push("");
    for (const note of report.notes) out.push(`- ${note}`);
    out.push("");
  }

  out.push("## How to read this report");
  out.push("");
  out.push("- **Confirmed by compiler:** the Java compiler reported it. The code cannot build until it is fixed.");
  out.push("- **Static analysis:** a linter rule matched the code. Check it in context before changing anything.");
  out.push("- Suggestions are not applied automatically. Edit the code yourself and review each change.");
  out.push("");

  out.push("## Issues");
  out.push("");
  if (issues.length === 0) {
    out.push("No issues were found by the tools that ran.");
    out.push("");
  } else {
    issues.forEach((issue, i) => {
      out.push(issueSection(issue, i + 1));
      out.push("");
    });
  }

  out.push("## Files analyzed");
  out.push("");
  for (const file of report.inputs) {
    const lineCount = file.content.split("\n").length;
    out.push(`- ${file.path} (${file.language}, ${lineCount} lines)`);
  }
  out.push("");

  if (report.skipped.length > 0) {
    out.push("## Skipped files");
    out.push("");
    out.push("These were not a supported language, so they were not analyzed:");
    out.push("");
    for (const f of report.skipped) out.push(`- ${f}`);
    out.push("");
  }

  out.push("## Tool output");
  out.push("");
  if (report.raw_output.length === 0) {
    out.push("No tool output. No supported files were checked.");
    out.push("");
  } else {
    for (const raw of report.raw_output) {
      out.push(`### ${raw.tool}`);
      out.push("");
      out.push(`Command: \`${raw.command}\``);
      out.push("");
      out.push("**stdout:**");
      out.push(codeBlock(raw.stdout.trim() || "(empty)"));
      out.push("");
      out.push("**stderr:**");
      out.push(codeBlock(raw.stderr.trim() || "(empty)"));
      out.push("");
    }
  }

  return out.join("\n");
}

export function downloadMarkdown(filename: string, content: string): void {
  const blob = new Blob([content], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}