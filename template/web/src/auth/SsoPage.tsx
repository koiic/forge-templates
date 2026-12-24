export function SsoPage() {
  return (
    <div className="mx-auto max-w-sm space-y-4">
      <h1 className="font-semibold text-2xl">Sign in</h1>
      {/* A normal link, because the browser has to leave for the company's sign-in page. */}
      <a
        href="/api/auth/sso/login"
        className="inline-block rounded-md bg-accent px-4 py-2 font-medium text-on-accent"
      >
        Sign in with your company account
      </a>
    </div>
  );
}
