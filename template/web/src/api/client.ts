import createClient from "openapi-fetch";
import type { components, paths } from "./schema";

export type Schemas = components["schemas"];

// Paths, inputs and results are checked against the API: run `make client` after changing it.
export const api = createClient<paths>({
  baseUrl: window.location.origin,
  fetch: (request) => fetch(request), // Looked up on each call, so that tests can replace it.
});

export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

/** Return the data of a call, or throw an ApiError with a message fit to show. */
export async function unwrap<T>(
  call: Promise<{ data?: T; error?: unknown; response: Response }>,
): Promise<T> {
  const { data, error, response } = await call;
  if (!response.ok) {
    throw new ApiError(response.status, describe(error));
  }
  return data as T;
}

function describe(error: unknown): string {
  const detail = (error as { detail?: unknown } | undefined)?.detail;
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    return detail.map((problem: { msg: string }) => problem.msg).join(". ");
  }
  return "Something went wrong. Please try again.";
}
