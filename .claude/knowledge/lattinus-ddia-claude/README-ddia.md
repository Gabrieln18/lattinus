# DDIA package for Lattinus

**Status: integrated.** This folder is the origin snapshot; it is no longer a drop-in package. Its
content now lives in the live configuration:

- The 7 skills are **promoted** to `.claude/skills/ddia-*` (canonical, English). Load them on demand;
  the agent pointers in `.claude/agents/*` name which skill fits which problem.
- The decision method is **folded into** `.claude/agents/architect.md` (the `ddia-architect` agent is
  not copied as a second architect).
- The durable guarantees are enforced by `.claude/rules/10-data-architecture.md`.

## Sources and limits
- Chapter structure: the official O'Reilly table of contents (2nd ed.).
  https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/
- Public summary consulted: https://system-design.space/en/chapter/ddia-book/ and public notes, several
  from the 1st edition.
- The full 2nd-edition text was NOT read: the explanations are a synthesis of the author's knowledge of
  the book (mostly 1st-edition concepts) guided by the table of contents. The new topics (sync engines,
  durable execution, vectors, DataFrames, formal methods) are the lowest-confidence: check the book.
- "In Lattinus [Inference]" is the author's application, not the book's content.
- A decision guide, not a reproduction: it does not cover every example and detail of the 672 pages.

## Suggested tests
1. "Design the record of a Sentinel-2 dataset without a dual write."
2. "Which partitioning for NDVI time series per plot?"
3. "Do we need Kafka in the MVP to meet the 24 h alert?"
4. "How do we reprocess 2 years of scenes with a new cloud mask without affecting serving?"
Good result: it asks for the missing numbers, compares options, handles failures and tags
[Book]/[Lattinus]/[Inference].
