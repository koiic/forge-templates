import { type SubmitEvent, useState } from "react";
import { Button, ErrorMessage, QuietButton, TextField } from "../ui";
import { useSignIn } from "./session";

export function AuthPage() {
  const [isNew, setIsNew] = useState(false);
  const signIn = useSignIn();

  function submit(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    signIn.mutate({
      isNew,
      email: String(form.get("email")),
      password: String(form.get("password")),
    });
  }

  return (
    <form onSubmit={submit} className="mx-auto max-w-sm space-y-4">
      <h1 className="font-semibold text-2xl">{isNew ? "Create an account" : "Sign in"}</h1>
      <TextField label="Email" name="email" type="email" autoComplete="email" required />
      <TextField
        label={isNew ? "Password (at least 12 characters)" : "Password"}
        name="password"
        type="password"
        autoComplete={isNew ? "new-password" : "current-password"}
        minLength={isNew ? 12 : undefined}
        maxLength={128}
        required
      />
      <ErrorMessage error={signIn.error} />
      <div className="flex flex-wrap gap-3">
        <Button type="submit" disabled={signIn.isPending}>
          {isNew ? "Create account" : "Sign in"}
        </Button>
        <QuietButton
          onClick={() => {
            signIn.reset();
            setIsNew(!isNew);
          }}
        >
          {isNew ? "I have an account" : "I need an account"}
        </QuietButton>
      </div>
    </form>
  );
}
