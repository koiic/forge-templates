import type { SubmitEvent } from "react";
import { Button, ErrorMessage, TextArea, TextField } from "../ui";
import type { NoteIn } from "./queries";

type Props = {
  action: string;
  initial?: NoteIn;
  save: { mutate: (note: NoteIn) => void; isPending: boolean; error: Error | null };
};

export function NoteForm({ action, initial, save }: Props) {
  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    save.mutate({ title: String(data.get("title")), body: String(data.get("body")) });
  }

  return (
    <form onSubmit={submit} className="space-y-4">
      <TextField
        label="Title"
        name="title"
        defaultValue={initial?.title}
        maxLength={200}
        required
      />
      <TextArea
        label="Text"
        name="body"
        defaultValue={initial?.body}
        maxLength={10_000}
        rows={initial ? 10 : 3}
      />
      <ErrorMessage error={save.error} />
      <Button type="submit" disabled={save.isPending}>
        {action}
      </Button>
    </form>
  );
}
