import Editor, { type OnMount } from "@monaco-editor/react";
import type { editor } from "monaco-editor";
import { useEffect, useRef } from "react";

export interface RevealRequest {
  line: number;
  token: number; // changes each time, so clicking the same issue twice still works
}

interface CodeEditorProps {
  value: string;
  language: string;
  onChange: (value: string) => void;
  reveal: RevealRequest | null;
}

export default function CodeEditor({ value, language, onChange, reveal }: CodeEditorProps) {
  const editorRef = useRef<editor.IStandaloneCodeEditor | null>(null);

  useEffect(() => {
    const instance = editorRef.current;
    if (!reveal || !instance) return;
    instance.revealLineInCenter(reveal.line);
    instance.setPosition({ lineNumber: reveal.line, column: 1 });
    instance.focus();
  }, [reveal]);

  const handleMount: OnMount = (instance) => {
    editorRef.current = instance;
  };

  return (
    <Editor
      height="100%"
      theme="vs-dark"
      language={language}
      value={value}
      onChange={(next) => onChange(next ?? "")}
      onMount={handleMount}
      options={{ minimap: { enabled: false }, fontSize: 14, automaticLayout: true }}
    />
  );
}