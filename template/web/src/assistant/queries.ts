import { useMutation, useQuery } from "@tanstack/react-query";
import { api, type Schemas, unwrap } from "../api/client";

export type Answer = Schemas["Answer"];
export type FeedbackIn = Schemas["FeedbackIn"];

export function useConfig() {
  return useQuery({
    queryKey: ["config"],
    queryFn: () => unwrap(api.GET("/api/config")),
    staleTime: Number.POSITIVE_INFINITY,
  });
}

export function useAsk() {
  return useMutation({
    mutationFn: async (question: string) => {
      const answer = await unwrap(api.POST("/api/ask", { body: { question } }));
      return { question, ...answer };
    },
  });
}

export function useFeedback() {
  return useMutation({
    mutationFn: (body: FeedbackIn) => unwrap(api.POST("/api/feedback", { body })),
  });
}
