import { useInfiniteQuery, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, type Schemas, unwrap } from "../api/client";

export type NoteIn = Schemas["NoteIn"];

const PAGE_SIZE = 20;

export function useNotes() {
  return useInfiniteQuery({
    queryKey: ["notes", "list"],
    queryFn: ({ pageParam: offset }) =>
      unwrap(api.GET("/api/notes", { params: { query: { limit: PAGE_SIZE, offset } } })),
    initialPageParam: 0,
    getNextPageParam: (lastPage, pages) =>
      lastPage.length === PAGE_SIZE ? pages.length * PAGE_SIZE : undefined,
  });
}

export function useNote(noteId: string) {
  return useQuery({
    queryKey: ["notes", "one", noteId],
    queryFn: () =>
      unwrap(api.GET("/api/notes/{note_id}", { params: { path: { note_id: noteId } } })),
  });
}

export function useCreateNote() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (body: NoteIn) => unwrap(api.POST("/api/notes", { body })),
    onSuccess: () => client.invalidateQueries({ queryKey: ["notes"] }),
  });
}

export function useReplaceNote(noteId: string) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (body: NoteIn) =>
      unwrap(api.PUT("/api/notes/{note_id}", { params: { path: { note_id: noteId } }, body })),
    onSuccess: () => client.invalidateQueries({ queryKey: ["notes"] }),
  });
}

export function useDeleteNote(noteId: string) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: () =>
      unwrap(api.DELETE("/api/notes/{note_id}", { params: { path: { note_id: noteId } } })),
    // Only the list: loading the deleted note again would fail.
    onSuccess: () => client.invalidateQueries({ queryKey: ["notes", "list"] }),
  });
}
