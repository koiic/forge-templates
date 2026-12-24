import type { ComponentProps } from "react";

const BUTTON = "cursor-pointer rounded-md px-4 py-2 font-medium disabled:opacity-60";

export function Button(props: ComponentProps<"button">) {
  return <button type="button" className={`${BUTTON} bg-accent text-on-accent`} {...props} />;
}

export function QuietButton(props: ComponentProps<"button">) {
  return <button type="button" className={`${BUTTON} border border-line`} {...props} />;
}

const FIELD = "mt-1 block w-full rounded-md border border-line bg-card px-3 py-2";

export function TextField({ label, ...props }: { label: string } & ComponentProps<"input">) {
  return (
    <label className="block">
      {label}
      <input className={FIELD} {...props} />
    </label>
  );
}

export function TextArea({ label, ...props }: { label: string } & ComponentProps<"textarea">) {
  return (
    <label className="block">
      {label}
      <textarea className={FIELD} {...props} />
    </label>
  );
}

export function ErrorMessage({ error }: { error: Error | null }) {
  return error ? (
    <p role="alert" className="text-danger">
      {error.message}
    </p>
  ) : null;
}
