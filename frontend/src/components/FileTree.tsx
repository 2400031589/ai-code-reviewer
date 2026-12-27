import type { TreeNode } from "../api/files";

interface FileTreeProps {
  nodes: TreeNode[];
  selectedPath: string | null;
  onSelect: (path: string) => void;
  depth?: number;
}

export default function FileTree({ nodes, selectedPath, onSelect, depth = 0 }: FileTreeProps) {
  if (nodes.length === 0) {
    return <p className="text-sm text-slate-500">No files yet.</p>;
  }

  return (
    <ul className="space-y-0.5">
      {nodes.map((node) =>
        node.type === "dir" ? (
          <li key={node.path}>
            <div className="py-0.5 text-sm font-medium text-slate-400" style={{ paddingLeft: depth * 12 }}>
              {node.name}/
            </div>
            <FileTree
              nodes={node.children}
              selectedPath={selectedPath}
              onSelect={onSelect}
              depth={depth + 1}
            />
          </li>
        ) : (
          <li key={node.path}>
            <button
              onClick={() => onSelect(node.path)}
              style={{ paddingLeft: depth * 12 + 8 }}
              className={`flex w-full items-center justify-between gap-2 rounded py-0.5 pr-2 text-left text-sm hover:bg-slate-800 ${
                selectedPath === node.path ? "bg-slate-800 text-sky-400" : "text-slate-300"
              }`}
            >
              <span className="truncate">{node.name}</span>
              <span className="shrink-0 text-xs text-slate-500">{node.language}</span>
            </button>
          </li>
        )
      )}
    </ul>
  );
}