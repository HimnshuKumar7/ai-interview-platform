import { DifficultyBadge, Badge } from "./Badge.jsx";

export default function QuestionPanel({ question }) {
  if (!question) return null;

  return (
    <div className="h-full overflow-y-auto px-5 py-5">
      <div className="flex items-center gap-2 mb-3">
        <DifficultyBadge difficulty={question.difficulty} />
        {question.topic && <Badge>{question.topic}</Badge>}
      </div>

      <h1 className="font-display text-2xl font-semibold mb-4">{question.title}</h1>

      <p className="font-body text-[15px] leading-relaxed text-[#D7DAE4] whitespace-pre-line mb-6">
        {question.description}
      </p>

      {Array.isArray(question.examples) && question.examples.length > 0 && (
        <div className="mb-6">
          <h2 className="font-mono text-xs uppercase tracking-wider text-ash mb-2">Examples</h2>
          <div className="space-y-2">
            {question.examples.map((ex, i) => (
              <div key={i} className="rounded-md border border-line bg-surface px-3 py-2 text-sm font-mono">
                <div>
                  <span className="text-ash">input </span>
                  <span className="text-[#E7E9F0]">{ex.input}</span>
                </div>
                <div>
                  <span className="text-ash">output </span>
                  <span className="text-signal">{ex.output}</span>
                </div>
                {ex.explanation && (
                  <div className="text-ash text-xs mt-1 font-body">{ex.explanation}</div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {Array.isArray(question.constraints) && question.constraints.length > 0 && (
        <div>
          <h2 className="font-mono text-xs uppercase tracking-wider text-ash mb-2">Constraints</h2>
          <ul className="space-y-1">
            {question.constraints.map((c, i) => (
              <li key={i} className="font-mono text-xs text-[#D7DAE4] before:content-['—_'] before:text-ash">
                {c}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
