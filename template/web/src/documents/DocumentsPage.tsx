import type { SubmitEvent } from "react";
import { Button, ErrorMessage, QuietButton, TextField } from "../ui";
import { useAddDocument, useDeleteDocument, useDocuments } from "./queries";

export function DocumentsPage() {
  const documents = useDocuments();
  const add = useAddDocument();
  const remove = useDeleteDocument();
  const all = documents.data?.pages.flat();

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const file = new FormData(event.currentTarget).get("file");
    if (file instanceof File) {
      add.mutate(file);
    }
  }

  return (
    <div className="space-y-8">
      {/* A new key empties the form after each upload. */}
      <form key={add.data?.id} onSubmit={submit} className="space-y-4">
        <TextField
          label="Add a private document (.md, .txt or .pdf, up to 10 MB)"
          name="file"
          type="file"
          accept=".md,.txt,.pdf"
          required
        />
        <ErrorMessage error={add.error} />
        <Button type="submit" disabled={add.isPending}>
          {add.isPending ? "Adding…" : "Add document"}
        </Button>
      </form>
      <section aria-labelledby="documents" className="space-y-4">
        <h1 id="documents" className="font-semibold text-2xl">
          Documents
        </h1>
        {documents.isPending && <p className="text-muted">Loading…</p>}
        <ErrorMessage error={documents.error ?? remove.error} />
        {all?.length === 0 && <p className="text-muted">No documents yet.</p>}
        <ul className="space-y-3">
          {all?.map((document) => (
            <li
              key={document.id}
              className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-line bg-card p-4"
            >
              <div className="min-w-0">
                {document.url ? (
                  <a
                    href={document.url}
                    target="_blank"
                    rel="noreferrer"
                    className="break-words font-medium text-accent"
                  >
                    {document.title}
                  </a>
                ) : (
                  <p className="break-words font-medium">{document.title}</p>
                )}
                <p className="text-muted">
                  {document.source ? `Shared, from ${document.source}` : "Only visible to you"}
                </p>
              </div>
              {!document.source && (
                <QuietButton
                  aria-label={`Delete ${document.title}`}
                  disabled={remove.isPending}
                  onClick={() => {
                    if (window.confirm(`Delete ${document.title}?`)) {
                      remove.mutate(document.id);
                    }
                  }}
                >
                  Delete
                </QuietButton>
              )}
            </li>
          ))}
        </ul>
        {documents.hasNextPage && (
          <QuietButton
            onClick={() => documents.fetchNextPage()}
            disabled={documents.isFetchingNextPage}
          >
            Load more
          </QuietButton>
        )}
      </section>
    </div>
  );
}
