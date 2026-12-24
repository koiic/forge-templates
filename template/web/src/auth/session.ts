import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ApiError, api, type Schemas, unwrap } from "../api/client";

export type Credentials = Schemas["Credentials"];

/** The signed-in user, or null. The session cookie itself is invisible to scripts. */
export function useMe() {
  return useQuery({
    queryKey: ["me"],
    queryFn: async () => {
      try {
        return await unwrap(api.GET("/api/auth/me"));
      } catch (error) {
        if (error instanceof ApiError && error.status === 401) {
          return null;
        }
        throw error;
      }
    },
  });
}

export function useSignIn() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: async ({ isNew, ...body }: Credentials & { isNew: boolean }) => {
      if (isNew) {
        await unwrap(api.POST("/api/auth/register", { body }));
      }
      return unwrap(api.POST("/api/auth/session", { body }));
    },
    onSuccess: (user) => {
      client.removeQueries({ predicate: (query) => query.queryKey[0] !== "me" });
      client.setQueryData(["me"], user);
    },
  });
}

export function useSignOut() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: () => unwrap(api.DELETE("/api/auth/session")),
    onSuccess: () => {
      client.setQueryData(["me"], null);
      // The next person to sign in here must not see this person's data.
      client.removeQueries({ predicate: (query) => query.queryKey[0] !== "me" });
    },
  });
}
