# Improve a RAG app

Measure first. Without your own questions you cannot tell whether a change helped.

1. Replace `evals/corpus/` with real documents and `evals/cases.yaml` with 20 to 50 real questions. Include
   some that the documents cannot answer.
2. Run `make eval`, and write down the result.
3. Find out which half fails:
   - **Search misses the document:** fix search. The model cannot use what it never sees.
   - **Search finds it, but the answer is wrong:** fix the instructions or the model. Check with
     `make eval-answers`, which costs money.
4. Change one thing, measure again, and keep it only if the numbers improve.

## Changes worth trying, cheapest first

| Problem | Try | Where |
|---|---|---|
| Passages lack context | Split at different points, or change the size | `documents/text.py` |
| The right passage ranks too low | Return more passages, or add a reranker | `documents/search.py` |
| Other languages, or many misses | A larger or multilingual embedding model | `embeddings.py`, plus a migration |
| Answers are too long or too careful | Edit the instructions | `assistant/agent.py` |
| Answers cost too much | A cheaper model or lower effort | `MODEL`, `assistant/agent.py` |

## Add a tool

Add a function with `@agent.tool` in `assistant/agent.py`. Its docstring tells the model when to use it.
Take identity from `context.deps`, never from the model's arguments: otherwise a document could talk the
model into reading someone else's data.
