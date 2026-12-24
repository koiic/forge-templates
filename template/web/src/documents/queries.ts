import { useInfiniteQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, unwrap } from "../api/client";

const PAGE_SIZE = 20;

export function useDocuments() {
  return useInfiniteQuery({
    queryKey: ["documents"],
    queryFn: ({ pageParam: offset }) =>
      unwrap(api.GET("/api/documents", { params: { query: { limit: PAGE_SIZE, offset } } })),
    initialPageParam: 0,
    getNextPageParam: (lastPage, pages) =>
      lastPage.length === PAGE_SIZE ? pages.length * PAGE_SIZE : undefined,
  });
}

export function useAddDocument() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (file: File) =>
      unwrap(
        api.POST("/api/documents", {
          // The generated type of a file is `string`, because JSON has no files.
          body: { file: file as unknown as string },
          bodySerializer: () => {
            const form = new FormData();
            form.append("file", file);
            return form;
          },
        }),
      ),
    onSuccess: () => client.invalidateQueries({ queryKey: ["documents"] }),
  });
}

export function useDeleteDocument() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (document_id: string) =>
      unwrap(api.DELETE("/api/documents/{document_id}", { params: { path: { document_id } } })),
    onSuccess: () => client.invalidateQueries({ queryKey: ["documents"] }),
  });
}
