export interface TreeNode {
  name: string;
  path: string;
  type: "file" | "dir";
  language?: string | null;
  children: TreeNode[];
}

export interface WorkspaceCreated {
  workspace_id: string;
  files_saved: number;
  skipped: string[];
  tree: TreeNode[];
}

export interface FileContent {
  path: string;
  language: string;
  content: string;
}

async function parse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const body = (await response.json().catch(() => ({}))) as { detail?: string };
    throw new Error(body.detail ?? `Request failed with status ${response.status}`);
  }
  return (await response.json()) as T;
}

export async function pasteCode(filename: string, content: string): Promise<WorkspaceCreated> {
  return parse<WorkspaceCreated>(
    await fetch("/api/workspaces/paste", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ filename, content }),
    })
  );
}

export async function uploadFiles(files: File[]): Promise<WorkspaceCreated> {
  const form = new FormData();
  for (const file of files) {
    // webkitRelativePath keeps folder structure when a folder is selected
    form.append("files", file, file.webkitRelativePath || file.name);
  }
  return parse<WorkspaceCreated>(await fetch("/api/workspaces/upload", { method: "POST", body: form }));
}

export async function uploadZip(file: File): Promise<WorkspaceCreated> {
  const form = new FormData();
  form.append("file", file);
  return parse<WorkspaceCreated>(await fetch("/api/workspaces/zip", { method: "POST", body: form }));
}

export async function readFile(workspaceId: string, path: string): Promise<FileContent> {
  const url = `/api/workspaces/${workspaceId}/file?path=${encodeURIComponent(path)}`;
  return parse<FileContent>(await fetch(url));
}

export async function saveFile(workspaceId: string, path: string, content: string): Promise<FileContent> {
  return parse<FileContent>(
    await fetch(`/api/workspaces/${workspaceId}/file`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path, content }),
    })
  );
}