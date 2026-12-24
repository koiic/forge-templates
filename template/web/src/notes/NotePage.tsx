import { useNavigate, useParams } from "react-router";
import { ErrorMessage, QuietButton } from "../ui";
import { NoteForm } from "./NoteForm";
import { useDeleteNote, useNote, useReplaceNote } from "./queries";

export function NotePage() {
  const { noteId = "" } = useParams();
  const navigate = useNavigate();
  const note = useNote(noteId);
  const replaceNote = useReplaceNote(noteId);
  const deleteNote = useDeleteNote(noteId);

  if (!note.data) {
    return note.error ? (
      <ErrorMessage error={note.error} />
    ) : (
      <p className="text-muted">Loading…</p>
    );
  }
  return (
    <div className="space-y-4">
      <h1 className="font-semibold text-2xl">Edit note</h1>
      <NoteForm key={noteId} action="Save" initial={note.data} save={replaceNote} />
      {replaceNote.isSuccess && <p role="status">Saved.</p>}
      <ErrorMessage error={deleteNote.error} />
      <QuietButton
        disabled={deleteNote.isPending}
        onClick={() => {
          if (window.confirm("Delete this note?")) {
            deleteNote.mutate(undefined, { onSuccess: () => navigate("/") });
          }
        }}
      >
        Delete note
      </QuietButton>
    </div>
  );
}
