import { Link } from "react-router";
import { ErrorMessage, QuietButton } from "../ui";
import { NoteForm } from "./NoteForm";
import { useCreateNote, useNotes } from "./queries";

export function NotesPage() {
  const notes = useNotes();
  const createNote = useCreateNote();
  const all = notes.data?.pages.flat();

  return (
    <div className="space-y-8">
      {/* A new key empties the form after each saved note. */}
      <NoteForm key={createNote.data?.id} action="Add note" save={createNote} />
      <section aria-labelledby="notes" className="space-y-4">
        <h1 id="notes" className="font-semibold text-2xl">
          Notes
        </h1>
        {notes.isPending && <p className="text-muted">Loading…</p>}
        <ErrorMessage error={notes.error} />
        {all?.length === 0 && <p className="text-muted">No notes yet. Add your first one above.</p>}
        <ul className="space-y-3">
          {all?.map((note) => (
            <li key={note.id} className="rounded-md border border-line bg-card p-4">
              <Link to={`/notes/${note.id}`} className="break-words font-medium text-accent">
                {note.title}
              </Link>
              <p className="line-clamp-2 break-words text-muted">{note.body}</p>
            </li>
          ))}
        </ul>
        {notes.hasNextPage && (
          <QuietButton onClick={() => notes.fetchNextPage()} disabled={notes.isFetchingNextPage}>
            Load more
          </QuietButton>
        )}
      </section>
    </div>
  );
}
