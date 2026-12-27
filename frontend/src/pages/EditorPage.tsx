import { useState } from "react";
import { analyzeWorkspace, type AnalysisReport } from "../api/analysis";
import {
  pasteCode,
  readFile,
  saveFile,
  uploadFiles,
  uploadZip,
  type TreeNode,
  type WorkspaceCreated,
} from "../api/files";
import AnalysisPanel from "../components/AnalysisPanel";
import CodeEditor, { type RevealRequest } from "../components/CodeEditor";
import FileTree from "../components/FileTree";

const LANGUAGES = ["plaintext", "python", "c", "cpp", "java", "javascript", "typescript", "sql"];

const button =
  "cursor-pointer rounded-lg border border-slate-700 px-3 py-2 text-sm hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-50";

export default function EditorPage() {
  const [workspaceId, setWorkspaceId] = useState<string | null>(null);
  const [tree, setTree] = useState<TreeNode[]>([]);
  const [selectedPath, setSelectedPath] = useState<string | null>(null);
  const [filename, setFilename] = useState("snippet.py");
  const [content, setContent] = useState("");
  const [savedContent, setSavedContent] = useState("");
  const [language, setLanguage] = useState("python");
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [report, setReport] = useState<AnalysisReport | null>(null);
  const [reveal, setReveal] = useState<RevealRequest | null>(null);

  const dirty = selectedPath !== null && content !== savedContent;

  async function run(action: () => Promise<void>) {
    setBusy(true);
    setError(null);
    setMessage(null);
    try {
      await action();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  function applyWorkspace(result: WorkspaceCreated) {
    setWorkspaceId(result.workspace_id);
    setTree(result.tree);
    setSelectedPath(null);
    setReport(null);
    const skippedNote = result.skipped.length ? `, ${result.skipped.length} skipped` : "";
    setMessage(`${result.files_saved} file(s) saved${skippedNote}. Click a file in the tree to open it.`);
  }

  // Returns false if the user cancelled because of unsaved changes.
  async function openFile(wsId: string, path: string): Promise<boolean> {
    if (dirty && !window.confirm("Discard unsaved changes?")) return false;
    const file = await readFile(wsId, path);
    setSelectedPath(file.path);
    setContent(file.content);
    setSavedContent(file.content);
    setLanguage(file.language);
    setMessage(null);
    return true;
  }

  function handleCreateFromEditor() {
    run(async () => {
      const result = await pasteCode(filename, content);
      applyWorkspace(result);
      await openFile(result.workspace_id, filename);
    });
  }

  function handleFiles(files: FileList | null) {
    if (!files || files.length === 0) return;
    run(async () => applyWorkspace(await uploadFiles(Array.from(files))));
  }

  function handleZip(files: FileList | null) {
    if (!files || files.length === 0) return;
    run(async () => applyWorkspace(await uploadZip(files[0])));
  }

  function handleSave() {
    if (!workspaceId || !selectedPath) return;
    run(async () => {
      const saved = await saveFile(workspaceId, selectedPath, content);
      setSavedContent(saved.content);
      setMessage(`Saved ${saved.path} in the workspace copy.`);
    });
  }

  function handleAnalyze() {
    if (!workspaceId) return;
    run(async () => {
      const result = await analyzeWorkspace(workspaceId);
      setReport(result);
      setMessage(
        dirty
          ? "Analysis used the last saved copy. Save your edits to include them."
          : `Analysis finished: ${result.summary.total} issue(s) found.`
      );
    });
  }

  function handleGoTo(file: string, line: number) {
    if (!workspaceId) return;
    run(async () => {
      if (file !== selectedPath) {
        const opened = await openFile(workspaceId, file);
        if (!opened) return;
      }
      setReveal({ line, token: Date.now() });
    });
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center gap-3 rounded-xl border border-slate-800 bg-slate-900 p-4">
        <input
          value={filename}
          onChange={(e) => setFilename(e.target.value)}
          placeholder="filename.py"
          className="w-48 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm"
        />
        <button onClick={handleCreateFromEditor} disabled={busy || !filename.trim()} className={button}>
          Create workspace from editor
        </button>

        <label className={`${button} ${busy ? "pointer-events-none opacity-50" : ""}`}>
          Upload files
          <input type="file" multiple className="hidden" onChange={(e) => handleFiles(e.target.files)} />
        </label>
        <label className={`${button} ${busy ? "pointer-events-none opacity-50" : ""}`}>
          Upload folder
          <input
            type="file"
            multiple
            // @ts-expect-error webkitdirectory is a non-standard attribute
            webkitdirectory=""
            className="hidden"
            onChange={(e) => handleFiles(e.target.files)}
          />
        </label>
        <label className={`${button} ${busy ? "pointer-events-none opacity-50" : ""}`}>
          Upload ZIP
          <input type="file" accept=".zip" className="hidden" onChange={(e) => handleZip(e.target.files)} />
        </label>

        <button
          onClick={handleAnalyze}
          disabled={busy || !workspaceId}
          className="cursor-pointer rounded-lg bg-sky-600 px-4 py-2 text-sm font-medium text-white hover:bg-sky-500 disabled:cursor-not-allowed disabled:opacity-40"
        >
          Analyze code
        </button>
      </div>

      {error && (
        <div className="rounded-lg border border-red-800 bg-red-950 p-3 text-sm text-red-300">{error}</div>
      )}
      {message && (
        <div className="rounded-lg border border-slate-800 bg-slate-900 p-3 text-sm text-slate-300">{message}</div>
      )}

      <div className="grid grid-cols-[260px_1fr] gap-4" style={{ height: "70vh" }}>
        <div className="overflow-auto rounded-xl border border-slate-800 bg-slate-900 p-3">
          <h2 className="mb-2 text-sm font-semibold text-slate-200">Project files</h2>
          <FileTree nodes={tree} selectedPath={selectedPath} onSelect={(p) => handleGoTo(p, 1)} />
        </div>

        <div className="flex min-h-0 flex-col overflow-hidden rounded-xl border border-slate-800 bg-slate-900">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 p-3">
            <div className="text-sm text-slate-400">
              {selectedPath ? (
                <>
                  <span className="text-slate-200">{selectedPath}</span>
                  {dirty && <span className="ml-2 text-amber-400">unsaved</span>}
                </>
              ) : (
                "Paste code above, or open a file from the tree"
              )}
            </div>
            <div className="flex items-center gap-2">
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-950 px-2 py-2 text-sm"
                title="Highlighting language (display only)"
              >
                {LANGUAGES.map((lang) => (
                  <option key={lang} value={lang}>
                    {lang}
                  </option>
                ))}
              </select>
              <button onClick={handleSave} disabled={busy || !selectedPath || !dirty} className={button}>
                Save
              </button>
            </div>
          </div>
          <div className="min-h-0 flex-1">
            <CodeEditor
              value={content}
              language={language}
              onChange={setContent}
              reveal={reveal}
            />
          </div>
        </div>
      </div>

      {report && <AnalysisPanel report={report} onGoTo={handleGoTo} />}
    </div>
  );
}