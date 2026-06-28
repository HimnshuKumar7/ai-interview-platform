import { useEffect, useRef, useState, useCallback } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { getSession } from "../api.js";
import { socket } from "../socket.js";
import Timer from "../components/Timer.jsx";
import CodeEditor from "../components/CodeEditor.jsx";
import ChatPanel from "../components/ChatPanel.jsx";
import QuestionPanel from "../components/QuestionPanel.jsx";

const CODE_SYNC_DEBOUNCE_MS = 400;

export default function Interview() {
  const { sessionId } = useParams();
  const navigate = useNavigate();

  const [question, setQuestion] = useState(null);
  const [status, setStatus] = useState("loading"); // loading | in_progress | completed | expired | error
  const [remainingSeconds, setRemainingSeconds] = useState(0);
  const [totalSeconds, setTotalSeconds] = useState(0);

  const [code, setCode] = useState("");
  const [language, setLanguage] = useState("python");
  const [messages, setMessages] = useState([]);
  const [hintsUsed, setHintsUsed] = useState(0);
  const [hintLevel, setHintLevel] = useState(1);

  const [reviewResult, setReviewResult] = useState(null);
  const [loadError, setLoadError] = useState("");

  const codeSyncTimeout = useRef(null);
  const codeRef = useRef("");
  const languageRef = useRef("python");

  // 1. Load session state over REST first (works even after a refresh).
  useEffect(() => {
    getSession(sessionId)
      .then((data) => {
        setQuestion(data.question);
        setStatus(data.status);
        setRemainingSeconds(data.remaining_seconds);
        setTotalSeconds(data.duration_seconds);
        setLanguage(data.language);
        languageRef.current = data.language;
        if (data.status === "completed") {
          setReviewResult({ score: data.score, feedback: data.feedback, passed: data.score >= 60, test_results: [] });
        }
      })
      .catch((err) => {
        console.error(err);
        setLoadError("Couldn't load this interview session. The link may be invalid.");
        setStatus("error");
      });
  }, [sessionId]);

  // 2. Connect the socket and wire up all live events.
  useEffect(() => {
    if (!socket.connected) socket.connect();
    socket.emit("join_interview", { session_id: Number(sessionId) });

    const onJoined = (data) => {
      setQuestion(data.question);
      setStatus(data.status);
      setRemainingSeconds(data.remaining_seconds);
      setHintsUsed(data.hints_used || 0);
      setMessages(data.chat_history || []);

      const initialLang = data.language || "python";
      setLanguage(initialLang);
      languageRef.current = initialLang;

      const initialCode =
        data.code && data.code.length > 0
          ? data.code
          : (data.question?.starter_code && data.question.starter_code[initialLang]) || "";
      setCode(initialCode);
      codeRef.current = initialCode;
    };

    const onTimerUpdate = (data) => setRemainingSeconds(data.remaining_seconds);

    const onCodeSync = (data) => {
      // Update from another tab/observer watching the same session.
      codeRef.current = data.code;
      languageRef.current = data.language;
      setCode(data.code);
      setLanguage(data.language);
    };

    const onChatMessage = (data) => setMessages((prev) => [...prev, data]);

    const onTimeUp = () => setStatus("expired");

    const onReviewResult = (data) => {
      setReviewResult(data);
      setStatus("completed");
    };

    const onError = (data) => setLoadError(data.message || "Something went wrong.");

    socket.on("joined", onJoined);
    socket.on("timer_update", onTimerUpdate);
    socket.on("code_sync", onCodeSync);
    socket.on("chat_message", onChatMessage);
    socket.on("time_up", onTimeUp);
    socket.on("review_result", onReviewResult);
    socket.on("error_message", onError);

    return () => {
      socket.off("joined", onJoined);
      socket.off("timer_update", onTimerUpdate);
      socket.off("code_sync", onCodeSync);
      socket.off("chat_message", onChatMessage);
      socket.off("time_up", onTimeUp);
      socket.off("review_result", onReviewResult);
      socket.off("error_message", onError);
      if (codeSyncTimeout.current) clearTimeout(codeSyncTimeout.current);
    };
  }, [sessionId]);

  const emitCodeChange = useCallback(
    (nextCode, nextLanguage) => {
      if (codeSyncTimeout.current) clearTimeout(codeSyncTimeout.current);
      codeSyncTimeout.current = setTimeout(() => {
        socket.emit("code_change", {
          session_id: Number(sessionId),
          code: nextCode,
          language: nextLanguage,
        });
      }, CODE_SYNC_DEBOUNCE_MS);
    },
    [sessionId]
  );

  const handleChangeCode = (value) => {
    setCode(value);
    codeRef.current = value;
    emitCodeChange(value, languageRef.current);
  };

  const handleChangeLanguage = (value) => {
    setLanguage(value);
    languageRef.current = value;
    emitCodeChange(codeRef.current, value);
  };

  const handleRequestHint = () => {
    const nextLevel = Math.min(hintLevel + 1, 3);
    socket.emit("request_hint", {
      session_id: Number(sessionId),
      code: codeRef.current,
      hint_level: hintLevel,
    });
    setHintLevel(nextLevel);
    setHintsUsed((n) => n + 1);
  };

  const handleSendChat = (text) => {
    socket.emit("chat_message", {
      session_id: Number(sessionId),
      message: text,
      code: codeRef.current,
    });
  };

  const handleSubmit = () => {
    if (status !== "in_progress") return;
    socket.emit("submit_code", {
      session_id: Number(sessionId),
      code: codeRef.current,
      language: languageRef.current,
    });
  };

  const isActive = status === "in_progress";

  if (status === "error") {
    return (
      <div className="max-w-md mx-auto px-5 py-20 text-center">
        <p className="font-mono text-danger">{loadError}</p>
      </div>
    );
  }

  if (status === "loading" || !question) {
    return (
      <div className="max-w-md mx-auto px-5 py-20 text-center">
        <p className="font-mono text-ash">Loading your interview…</p>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-5 py-6 flex flex-col h-[calc(100vh-65px)]">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <span className="font-mono text-xs uppercase tracking-wider text-ash">Session #{sessionId}</span>
          {status === "expired" && (
            <span className="font-mono text-xs uppercase tracking-wider text-danger">time's up — submitted</span>
          )}
          {status === "completed" && (
            <span className="font-mono text-xs uppercase tracking-wider text-signal">submitted</span>
          )}
        </div>
        <Timer remainingSeconds={remainingSeconds} totalSeconds={totalSeconds} />
      </div>

      {reviewResult && (
        <div className="mb-4 border border-signal/30 bg-signal/5 rounded-lg px-5 py-4 flex items-start justify-between gap-6">
          <div>
            <div className="font-mono text-xs uppercase tracking-wider text-ash mb-1">
              {reviewResult.auto_submitted ? "Auto-submitted when time ran out" : "Review complete"}
            </div>
            <p className="font-body text-sm text-[#D7DAE4] max-w-2xl">{reviewResult.feedback}</p>
          </div>
          <div className="flex items-center gap-4 shrink-0">
            <div className="text-right">
              <div className="font-mono text-3xl text-signal leading-none">{reviewResult.score}</div>
              <div className="font-mono text-[10px] uppercase tracking-wider text-ash">score</div>
            </div>
            <button
              onClick={() => navigate("/leaderboard")}
              className="font-mono text-xs uppercase tracking-wider px-3 py-2 rounded border border-signal/40 text-signal hover:bg-signal/10 transition"
            >
              View leaderboard
            </button>
          </div>
        </div>
      )}

      <div className="flex-1 min-h-0 grid grid-cols-12 gap-4">
        <div className="col-span-3 border border-line rounded-lg bg-surface min-h-0">
          <QuestionPanel question={question} />
        </div>

        <div className="col-span-6 flex flex-col gap-3 min-h-0">
          <div className="flex-1 min-h-0">
            <CodeEditor
              code={code}
              language={language}
              onChangeCode={handleChangeCode}
              onChangeLanguage={handleChangeLanguage}
              readOnly={!isActive}
            />
          </div>
          <button
            onClick={handleSubmit}
            disabled={!isActive}
            className="font-mono text-sm uppercase tracking-wider px-4 py-3 rounded bg-signal/15 border border-signal/40 text-signal hover:bg-signal/25 disabled:opacity-40 disabled:cursor-not-allowed transition"
          >
            Submit solution
          </button>
        </div>

        <div className="col-span-3 min-h-0">
          <ChatPanel
            messages={messages}
            onSend={handleSendChat}
            onRequestHint={handleRequestHint}
            hintsUsed={hintsUsed}
            disabled={!isActive}
          />
        </div>
      </div>
    </div>
  );
}
