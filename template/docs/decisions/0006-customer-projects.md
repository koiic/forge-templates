# 6. Customer projects

**Single sign-on replaces passwords.** Two ways to sign in would let people who left the company keep
one. People are recognised by the provider's ID for them, not by email, because emails change hands.

**Connectors copy documents.** Search needs its own index, and most sources are too slow to ask live. A
sync reads everything, saves what changed and deletes what is gone. It deletes only after a complete
read, and never everything at once. **Revisit if** a source has more than about 100,000 documents: ask it
only for changes.

**Synced documents are shared with everyone.** Copying permissions is different for each source, and
mistakes there leak data. **Revisit if** a customer has sources with mixed permissions: store the allowed
groups with each document, and extend `visible_to`, which every query uses.

**An MCP server that only reads.** Customers want the documents in the assistants they already use. Each
person makes their own key, which can search and nothing else. **Revisit if** the customer's assistants
require OAuth.

**A demo mode without a model.** The first meeting should not depend on an API key or a network. It
quotes the best passage and says so on every page, so nobody mistakes it for the real thing.

**Feedback becomes evals.** Unhelpful answers are the best source of test questions.
