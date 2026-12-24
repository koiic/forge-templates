import type { SubmitEvent } from "react";
import { Button, ErrorMessage, QuietButton, TextField } from "../ui";
import { useCreateKey, useDeleteKey, useKeys } from "./queries";

export function KeysPage() {
  const keys = useKeys();
  const create = useCreateKey();
  const remove = useDeleteKey();

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    create.mutate(String(new FormData(event.currentTarget).get("name")));
  }

  return (
    <div className="space-y-8">
      <div className="space-y-2">
        <h1 className="font-semibold text-2xl">Connect an assistant</h1>
        <p>
          Assistants that support MCP, such as Claude, can search the documents that you can see.
          They cannot change anything. Give them this address and a key:
        </p>
        <p className="break-all font-mono">{window.location.origin}/mcp</p>
      </div>
      <form key={create.data?.id} onSubmit={submit} className="space-y-4">
        <TextField label="Name of the new key" name="name" maxLength={100} required />
        <ErrorMessage error={create.error} />
        <Button type="submit" disabled={create.isPending}>
          Create key
        </Button>
      </form>
      {create.data && (
        <div role="status" className="space-y-2 rounded-md border border-line bg-card p-4">
          <p>Copy this key now. It is not shown again.</p>
          <p className="break-all font-mono">{create.data.key}</p>
        </div>
      )}
      <section aria-labelledby="keys" className="space-y-4">
        <h2 id="keys" className="font-semibold text-xl">
          Your keys
        </h2>
        {keys.isPending && <p className="text-muted">Loading…</p>}
        <ErrorMessage error={keys.error ?? remove.error} />
        {keys.data?.length === 0 && <p className="text-muted">No keys yet.</p>}
        <ul className="space-y-3">
          {keys.data?.map((key) => (
            <li
              key={key.id}
              className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-line bg-card p-4"
            >
              <div className="min-w-0">
                <p className="break-words font-medium">{key.name}</p>
                <p className="text-muted">
                  Expires on {new Date(key.expires_at).toLocaleDateString()}
                </p>
              </div>
              <QuietButton
                aria-label={`Delete ${key.name}`}
                disabled={remove.isPending}
                onClick={() => remove.mutate(key.id)}
              >
                Delete
              </QuietButton>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
