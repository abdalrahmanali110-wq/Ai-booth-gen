import { useEffect, useState } from "react";
import {
  FIELD_LABELS,
  FIELD_ORDER,
  FIELD_QUESTIONS,
  fromEditableRequirementValue,
  toEditableRequirementValue,
} from "../utils/intake";

const FADE_MS = 280;

export default function SummaryConfirmPopup({
  open,
  requirements = {},
  generating = false,
  saving = false,
  hasExistingImage = false,
  onGenerate,
  onDismiss,
}) {
  const [draft, setDraft] = useState({});
  const [mounted, setMounted] = useState(open);
  const [exiting, setExiting] = useState(false);

  useEffect(() => {
    if (open) {
      setMounted(true);
      setExiting(false);
      return undefined;
    }
    if (!mounted) return undefined;
    setExiting(true);
    const timer = setTimeout(() => {
      setMounted(false);
      setExiting(false);
    }, FADE_MS);
    return () => clearTimeout(timer);
  }, [open, mounted]);

  useEffect(() => {
    if (!open) return;
    const next = {};
    FIELD_ORDER.forEach((field) => {
      next[field] = toEditableRequirementValue(field, requirements[field]);
    });
    setDraft(next);
  }, [open, requirements]);

  if (!mounted) return null;

  const busy = generating || saving;

  function handleGenerate(event) {
    event.preventDefault();
    if (busy) return;
    const payload = {};
    FIELD_ORDER.forEach((field) => {
      payload[field] = fromEditableRequirementValue(field, draft[field]);
    });
    onGenerate(payload);
  }

  return (
    <div
      className={`question-popup-backdrop${exiting ? " is-exiting" : ""}`}
      role="presentation"
    >
      <div
        className={`question-popup summary-confirm-popup${
          exiting ? " is-exiting" : ""
        }`}
        role="dialog"
        aria-modal="true"
        aria-labelledby="summary-confirm-title"
      >
        <header className="question-popup-header">
          <p className="question-popup-kicker">Project summary</p>
          <button
            type="button"
            className="icon-btn"
            onClick={onDismiss}
            aria-label="Close summary"
            disabled={busy}
          >
            ×
          </button>
        </header>

        <h3 id="summary-confirm-title">
          {hasExistingImage ? "Update your booth brief" : "Review your booth brief"}
        </h3>
        <p className="summary-confirm-copy">
          {hasExistingImage
            ? "Edit any answer below, then regenerate your booth concept."
            : "Edit any answer below, then start generating your booth concept."}
        </p>

        <form className="summary-confirm-form" onSubmit={handleGenerate}>
          <div className="summary-confirm-list">
            {FIELD_ORDER.map((field) => (
              <label key={field} className="project-brief-qa-row">
                <span className="project-brief-qa-question">
                  {FIELD_QUESTIONS[field] || FIELD_LABELS[field]}
                </span>
                <input
                  type="text"
                  value={draft[field] || ""}
                  onChange={(e) =>
                    setDraft((prev) => ({ ...prev, [field]: e.target.value }))
                  }
                  placeholder="Not set"
                  disabled={busy}
                />
              </label>
            ))}
          </div>

          <div className="summary-confirm-actions">
            <button
              type="button"
              className="workspace-secondary-btn pressable"
              onClick={onDismiss}
              disabled={busy}
            >
              Keep chatting
            </button>
            <button
              type="submit"
              className="workspace-primary-btn pressable summary-generate-btn"
              disabled={busy}
            >
              {hasExistingImage ? "Regenerate concept" : "Generate concept"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
