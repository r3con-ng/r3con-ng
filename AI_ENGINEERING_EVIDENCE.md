# AI engineering evidence and project boundaries

**Audit snapshot:** 10 December 2026  
**Positioning:** technology generalist using AI transparently during software development. This document records implementation evidence; it does not claim an AI Engineer job title, expert-level ML capability, or that every project is an AI product.

## What AI means in this portfolio

There are two distinct things:

1. **AI-assisted engineering:** AI tools can help with research, requirements, architecture exploration, implementation, debugging, integration, and documentation. The project owner directs the work, evaluates suggestions, makes the final decisions, and validates the resulting code.
2. **AI functionality inside a product:** a project is described as AI-enabled only where the repository contains a real model/provider path. A rules engine, static demo, or planned integration is not presented as AI.

## Project evidence

| Project | Verified implementation | AI boundary and current status |
| --- | --- | --- |
| [TrustLens AI](https://github.com/r3con-ng/Trustlens-AI) | React/TypeScript/Vite frontend and FastAPI backend. Five analysis flows: URL, message, call transcript, email, and QR. Input-specific deterministic checks produce evidence-linked reports. An optional language-model path may help order existing evidence; URLhaus reputation snapshots are optional. | Bundled URL and SMS classifiers run in shadow mode and do not change user-facing assessments. The model card records severe out-of-source URL false positives and poor multilingual SMS results, so the classifiers are not approved as evidence. Optional integrations are configuration-dependent. The app is decision support, not a guarantee that a link or message is safe. |
| [Legal Lite](https://github.com/r3con-ng/Legal-Lite) | Next.js/TypeScript frontend and FastAPI backend. PDF/DOCX extraction, page-aware text, optional OCR, clause segmentation, deterministic review rules, source-grounded retrieval, citation validation, and report generation. Optional Ollama inference supports draft explanations and grounded Q&A. | Deterministic rules remain the fallback. Cloud inference is disabled unless deliberately configured and requires per-analysis consent. The documented small local-model trial did not pass the bilingual output checks (0/6), so it is not evidence of reliable legal understanding. Synthetic evaluation is not a real-world legal accuracy benchmark. Legal Lite is not legal advice. |
| [KisanConnect](https://github.com/r3con-ng/KisanConnect) | React/Vite farmer-to-consumer marketplace prototype with farmer, consumer, and admin flows. | Not presented as an AI product. Authentication, KYC, payment, delivery, and marketplace records are simulated or sample data. |
| [Project Awakened](https://github.com/r3con-ng/Project-Awakened) | Static HTML/CSS/JavaScript fitness and habit-tracking prototype with browser-local persistence. | No AI functionality is claimed. |
| [Guide-Motion](https://github.com/r3con-ng/Guide-Motion) | Static railway travel companion prototype with localization and local sample workflows. | No AI functionality is claimed. |
| [Diet Chart Generator](https://github.com/r3con-ng/Diet-chart), [CraveCart](https://github.com/r3con-ng/Crave-Cart), [Sakura Calc](https://github.com/r3con-ng/Sakura-Calc), [Shape Squad Fitness Centre](https://github.com/r3con-ng/SHAPE-SQUAD-FITNESS-CENTRE) | Browser-based tools, a storefront prototype, a calculator, and a planning/specification repository. | These are software projects, not AI products. Planned features are not described as implemented. |


| [GitHub profile](https://github.com/r3con-ng) | Curated profile README, project index, portfolio links, and transparent AI-assisted-development disclosure. | Presentation/documentation only; no AI product functionality is claimed. |
| [Technical portfolio](https://github.com/r3con-ng/my-technical-portfolio) | React/Vite portfolio with project discovery, interactive terminal-style UI, and browser regression tests. | AI is documented as a development aid; the portfolio itself does not claim AI product functionality. |
| [Professional portfolio](https://github.com/r3con-ng/my-professional-portfolio) | Next.js/React/TypeScript portfolio presenting education, skills, projects, and milestones. | AI is documented as a development aid; the portfolio itself does not claim AI product functionality. |

## Local validation snapshot

Checks run against the local repositories on 10 December 2026. These results cover only the commands and environments listed; skipped tests are not counted as passing.

| Repository | Check | Result |
| --- | --- | --- |
| TrustLens AI | Backend pytest | 121 passed, 6 skipped |
| TrustLens AI | Frontend TypeScript check and production build | Passed |
| TrustLens AI | Playwright browser suite | 20 passed, 1 skipped |
| Legal Lite | Backend pytest | 89 passed, 5 skipped |
| Legal Lite | Frontend ESLint, TypeScript check, and production build | Passed |
| Legal Lite | Playwright browser workflow | 6 passed |
| Legal Lite | Curated synthetic evaluation | 10/10 prepared Q&A cases, 18/18 rule fixtures, and 12/12 retrieval queries passed; this is fixture regression, not an independent accuracy benchmark |
| KisanConnect | Vite production build | Passed |
| Sakura Calc | Vite production build | Passed |
| Technical portfolio | Playwright browser suite | 6 passed |
| Technical portfolio | Vite production build | Passed (non-blocking generated-script warning) |
| Professional portfolio | ESLint and Next.js production build | Passed |
| Guide-Motion, Diet Chart Generator, CraveCart, Project Awakened, KisanConnect | JavaScript syntax checks | Passed |
| Shape Squad Fitness Centre planning repository | Documentation-only inspection | No application build is applicable |

### Skipped checks and limitations

- TrustLens backend skips cover optional external/database conditions. One browser test covering saved-report history was skipped in the local Playwright run.
- Legal Lite skips cover real Tesseract OCR language data and disposable PostgreSQL/pgvector integration. Its six browser E2E tests passed against an isolated local SQLite backend with Ollama and cloud inference disabled.
- Static-project syntax checks do not prove that every user workflow, responsive state, or accessibility behavior works. Those projects still need manual/browser acceptance checks.
- No production deployment, live payment, real customer-data, live cloud-inference, or real-document legal pilot was performed as part of this audit.

## Engineering practices to demonstrate

When discussing these projects, focus on verifiable engineering work:

- Designing deterministic fallbacks and explicit uncertainty states.
- Keeping optional model/provider paths separate from baseline behavior.
- Validating generated model output and document citations before displaying it.
- Testing API behavior, frontend flows, mobile layouts, and failure recovery.
- Documenting privacy boundaries, limitations, synthetic fixtures, and unverified integrations.
- Reviewing AI suggestions rather than treating generated code or explanations as authoritative.

## Public positioning

A defensible summary is:

> I build practical software projects across web development and cybersecurity, and use AI tools as part of a human-directed engineering workflow—from research and architecture exploration to implementation, debugging, integration, and validation. In AI-enabled projects, I distinguish model-assisted features from deterministic logic, document limitations, and test fallback behavior rather than assuming model output is correct.

Do not claim to be an AI Engineer, ML engineer, model trainer, or production AI specialist based on these projects alone. Describe TrustLens and Legal Lite by their implemented architecture and current validation status.
