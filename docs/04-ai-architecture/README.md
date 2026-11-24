# AI Architecture

Source-preserved import of the standalone AI Architecture documentation (`Ai docs.zip`). It includes:

- the AI Foundation;
- MVP vs target boundaries;
- the architecture draft;
- the experiments and evaluation plan;
- the functional baseline;
- the AI implementation plan;
- the AI team guides;
- the trade-file data review;
- the NLP/OCR workstream reports;
- historical references and UI reference screenshots.

- [Source navigation](SOURCE_INDEX.md)
- [Migration status and authority](MIGRATION_STATUS.md)
- [Original source package](source-package/)

**Status:** imported into the draft pull-request branch, not merged into `main`. The package describes a functional architecture baseline **candidate for review**, not a production-approved architecture. The AI implementation plan is not executed. Experiments, technology choices and OCR/NLP model or provider selection remain open.

NLP evaluation results under `ragab_nlp_docs/` concern generated or template-labeled data. They are **not** proof of production performance on real customer documents.

Keep the boundary explicit: AI provides candidate data with evidence/uncertainty; business authorities and authorized humans approve consequential actions.

Some historical files in this package predate the current MVP direction and still mention Search. The current MVP plan is Browse-Only with no Search, chatbot or autonomous Agentic Workflow; see [MVP Implementation](../08-mvp-implementation/README.md). The original wording is preserved unchanged.
