import Editor from "@monaco-editor/react";

const LANGUAGES = [
  { value: "python", label: "Python" },
  { value: "javascript", label: "JavaScript" },
];

export default function CodeEditor({ code, language, onChangeCode, onChangeLanguage, readOnly }) {
  return (
    <div className="flex flex-col h-full border border-line rounded-lg overflow-hidden bg-[#0E1016]">
      <div className="flex items-center justify-between px-3 py-2 border-b border-line bg-surface">
        <span className="font-mono text-xs text-ash uppercase tracking-wider">solution.{language === "python" ? "py" : "js"}</span>
        <select
          value={language}
          onChange={(e) => onChangeLanguage(e.target.value)}
          disabled={readOnly}
          className="bg-raised border border-line rounded px-2 py-1 text-xs font-mono text-[#E7E9F0] focus:outline-none focus:ring-1 focus:ring-signal disabled:opacity-50"
        >
          {LANGUAGES.map((l) => (
            <option key={l.value} value={l.value}>
              {l.label}
            </option>
          ))}
        </select>
      </div>
      <div className="flex-1 min-h-0">
        <Editor
          height="100%"
          language={language}
          value={code}
          theme="vs-dark"
          onChange={(value) => onChangeCode(value ?? "")}
          options={{
            fontFamily: "'IBM Plex Mono', monospace",
            fontSize: 14,
            minimap: { enabled: false },
            readOnly: !!readOnly,
            scrollBeyondLastLine: false,
            automaticLayout: true,
            padding: { top: 12 },
          }}
        />
      </div>
    </div>
  );
}
