import type { SubmitEvent } from "react";
import { Link } from "react-router";
import { Button, ErrorMessage, QuietButton, TextArea } from "../ui";
import { type Answer, useAsk, useFeedback } from "./queries";

export function AskPage() {
  const ask = useAsk();

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    ask.mutate(String(new FormData(event.currentTarget).get("question")));
  }

  return (
    <div className="space-y-8">
      <form onSubmit={submit} className="space-y-4">
        <h1 className="font-semibold text-2xl">Ask your documents</h1>
        <TextArea label="Question" name="question" maxLength={2_000} rows={3} required />
        <Button type="submit" disabled={ask.isPending}>
          Ask
        </Button>
      </form>
      <div aria-live="polite">
        {ask.isPending && <p className="text-muted">Searching and answering…</p>}
      </div>
      <ErrorMessage error={ask.error} />
      {ask.data && <AnswerView key={ask.submittedAt} {...ask.data} />}
      {ask.isIdle && (
        <p className="text-muted">
          Answers come only from <Link to="/documents">the documents</Link>, with their sources.
          Each question stands on its own.
        </p>
      )}
    </div>
  );
}

function AnswerView({ question, answer, sources }: Answer & { question: string }) {
  const feedback = useFeedback();
  return (
    <section aria-labelledby="answer" className="space-y-4">
      <h2 id="answer" className="break-words font-semibold text-xl">
        {question}
      </h2>
      <p className="whitespace-pre-wrap break-words">{answer}</p>
      {sources.length > 0 && (
        <ul aria-label="Sources" className="space-y-3">
          {sources.map((source) => (
            <li key={source.number} className="rounded-md border border-line bg-card p-4">
              <details>
                <summary className="cursor-pointer break-words font-medium">
                  [{source.number}] {source.title}
                </summary>
                <p className="mt-2 whitespace-pre-wrap break-words text-muted">{source.text}</p>
              </details>
              {source.url && (
                <a href={source.url} target="_blank" rel="noreferrer" className="text-accent">
                  Open the original
                </a>
              )}
            </li>
          ))}
        </ul>
      )}
      <ErrorMessage error={feedback.error} />
      {feedback.isSuccess ? (
        <p role="status">Thank you. This helps to improve the answers.</p>
      ) : (
        <div className="flex flex-wrap items-center gap-3">
          <span>Was this helpful?</span>
          {[true, false].map((helpful) => (
            <QuietButton
              key={String(helpful)}
              disabled={feedback.isPending}
              onClick={() => feedback.mutate({ question, answer, helpful })}
            >
              {helpful ? "Yes" : "No"}
            </QuietButton>
          ))}
        </div>
      )}
    </section>
  );
}
