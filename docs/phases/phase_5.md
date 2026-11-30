# **ALIBI — Phase 5: Case Management**

Overall project progress

# **4 / 14 phases**

28.6% complete

Phase 5 — Ready for development

## **1. Objective**

Build a secure, reusable and version-controlled case management system that serves as the authoritative source of truth for Alibi's future game engine, AI memory, investigation engine and intelligent detective.

Every investigation must operate on predefined, validated case facts rather than AI-generated assumptions.

**Dependencies:** Phases 1–4.

**Architecture:** Existing feature-based modular monolith, FastAPI, PostgreSQL, async SQLAlchemy, Pydantic and Alembic.

## **2. Functional and technical requirements**

### **P5-01 — Existing backend integration**

- Review existing models, migrations and module structure.
- Extend `app/modules/cases/`.
- Reuse existing database sessions and transaction management.
- Reuse Phase 4 authentication and authorization dependencies.
- Follow existing repository, service, router and schema conventions.
- Reuse centralized error handling and structured logging.
- Avoid duplicating previously implemented functionality.

### **P5-02 — Database models**

Implement or extend the seven case-domain tables specified in the Phase 2 ERD.

| Table                 | Responsibility                           |
| --------------------- | ---------------------------------------- |
| `cases`               | Main case information                    |
| `case_variations`     | Versioned investigation scenarios        |
| `canonical_facts`     | Established case truth                   |
| `evidence`            | Investigation material                   |
| `evidence_fact_links` | Relationships between evidence and facts |
| `case_packs`          | Collections of cases                     |
| `case_pack_cases`     | Case-to-pack relationships               |

Database requirements:

- Server-generated UUIDs.
- Foreign keys and appropriate indexes.
- Unique case slugs.
- Unique variation keys and versions.
- Unique fact and evidence codes within each variation.
- Composite foreign keys preventing cross-variation evidence links.
- Database-level published-content protection.
- Reviewed Alembic migrations.
- Restricted deletion of historical published content.

### **P5-03 — Case catalog**

Each case must support:

- Unique identifier and slug.
- Title and description.
- Multiple categories.
- Recommended difficulty.
- Active/inactive status.
- Published variations.
- Case-pack associations.
- Spoiler-free public information.

**Crime Mysteries**

Murder, theft, fraud and disappearances.

**Social Mysteries**

Relationships, scandals and everyday accusations.

**Psychological Thrillers**

Betrayal, manipulation and hidden motives.

### **P5-04 — Case variation system**

Every case must support multiple independently validated variations.

Variations may change witness statements, timelines, available evidence and relevant circumstances while preserving the recognizable core mystery.

Each variation must contain:

- Parent case ID.
- Variation key.
- Version number.
- Publication status.
- Player role: `GUILTY` or `INNOCENT`.
- Cinematic introduction.
- Public briefing.
- Player-private briefing.
- Detective investigation briefing.
- Publication timestamp.
- Content checksum.

Difficulty remains a session-level selection. Changing difficulty must not rewrite canonical facts.

### **P5-05 — Publication and version management**

Proposed publication lifecycle

- Draft variations can be edited.
- Only validated variations can be published.
- Published truth-bearing content cannot be modified.
- Corrections require a new version.
- Retired variations cannot be selected for new sessions.
- Existing sessions must retain access to their original version.
- Publication must be atomic.
- Immutability must be enforced at both service and database levels.
- Protect against concurrent publication conflicts.

### **P5-06 — Canonical facts system**

Canonical facts represent what actually happened in an investigation.

Support structured information about:

- Characters and suspects.
- Locations.
- Events and timelines.
- Motives.
- Relationships.
- Actual incident details.
- Player actions before interrogation.
- Relevant objects and circumstances.
- Hidden information.

Each fact must contain:

| Field                | Purpose                       |
| -------------------- | ----------------------------- |
| `id`                 | Unique identifier             |
| `case_variation_id`  | Owning variation              |
| `fact_code`          | Stable reference              |
| `fact_type`          | Fact classification           |
| `fact_statement`     | Established truth             |
| `structured_details` | Typed contextual information  |
| `visibility_class`   | Authorized knowledge boundary |

Do not create a separate timeline table. Case timelines should be derived from structured canonical facts, with player-claim timelines introduced in later phases.

### **P5-07 — Evidence management**

Support evidence formats such as witness statements, CCTV records, photographs, documents, call records, messages, transaction records and forensic reports.

Each evidence record must support:

- Unique identifier and stable evidence code.
- Owning variation.
- Evidence type.
- Description.
- Content metadata.
- Initial visibility.
- Reliability classification.
- Relationships to canonical facts.

Evidence relationships must support material that:

- Supports a fact.
- Contradicts a fact.
- Provides contextual information.

Evidence may be inculpatory, exculpatory, inconclusive or unreliable.

**A witness making an allegation does not establish that the allegation is true.**

Media metadata should be supported without prematurely committing to a particular object-storage provider.

### **P5-08 — Knowledge separation and security**

This is one of the most important requirements for Alibi.

**Canonical truth**

Complete actual events, hidden facts and investigation ground truth. Server only.

**Detective knowledge**

Authorized investigative facts, witness reports, evidence and leads.

Cannot automatically access all hidden truth.

**Player knowledge**

Character background, role, private information and authorized evidence.

Session-specific access.

All knowledge access is controlled by backend authorization and explicit response schemas.

Requirements:

- Separate internal and player-facing Pydantic schemas.
- Never expose hidden evidence through catalog endpoints.
- Never expose the detective-only briefing to players.
- Never give the detective omniscient knowledge of the case.
- Never expose a player's role before authorized briefing.
- Prevent access through guessed UUIDs.
- Prevent hidden information leaking through logs, errors or metadata.
- Provide authorization foundations for future evidence disclosure.
- Prevent unauthorized case-content modification.

### **P5-09 — Case authoring and import system**

Provide a repeatable workflow for creating and publishing handcrafted cases.

Recommended approach: version-controlled, structured JSON content with a developer-only CLI.

The authoring system should support creating cases, importing variations, validating facts and evidence, publishing versions, retiring versions and reporting validation errors.

Additional requirements:

- Typed Pydantic content validation.
- Repeatable and idempotent imports.
- Stable content references.
- Content checksum generation.
- Transaction rollback on invalid imports.
- No ordinary player access to authoring operations.
- No production dependency on test fixtures.

A graphical admin dashboard is not required for Phase 5.

### **P5-10 — Case repositories and services**

Implement internal services for:

| Service responsibility   | Purpose                                          |
| ------------------------ | ------------------------------------------------ |
| Case catalog             | Retrieve available cases                         |
| Variation management     | Manage draft and published versions              |
| Variation selection      | Select eligible published variations server-side |
| Canonical fact retrieval | Supply scoped investigation truth                |
| Evidence retrieval       | Retrieve evidence for a specific variation       |
| Reference validation     | Verify evidence and fact IDs                     |
| Knowledge access         | Return authorized information                    |
| Publication              | Validate and freeze case content                 |
| Case access              | Support future entitlement integration           |

These services must be reusable by the game engine and AI modules without requiring internal HTTP calls.

The exact replay variation-selection algorithm remains a design decision; clients must not control authoritative variation selection.

### **P5-11 — Case REST APIs**

Implement the following authenticated endpoints using the existing `/api/v1` convention.

GET

`/api/v1/cases`

List published cases with safe catalog information.

GET

`/api/v1/cases/{case_id}`

Retrieve spoiler-free case details and access requirements.

API requirements:

- Guest and registered user authentication.
- Category filtering.
- Recommended difficulty filtering.
- Access and availability filtering.
- Pagination.
- Explicit response schemas.
- Consistent error responses.
- OpenAPI documentation.
- Exclusion of unpublished and inactive cases from normal playable listings.
- No hidden facts, private briefings or undisclosed evidence.

Full entitlement enforcement will be integrated during Phase 12. Until then, access behavior must be explicit and must not grant unauthorized premium access.

### **P5-12 — Case pack foundation**

Prepare the content catalog for future monetization.

- Create case-pack models and associations.
- Support multiple cases per pack.
- Support cases belonging to multiple packs.
- Support active/inactive packs.
- Provide safe case-pack metadata.
- Prepare case access service interfaces.

Do not implement RevenueCat, purchase verification, payments or credit consumption in this phase.

### **P5-13 — Case content validation engine**

Before publication, validate:

- Required fields and supported enums.
- Unique identifiers and codes.
- Valid player roles.
- Existing fact and evidence references.
- Same-variation relationships.
- Knowledge visibility rules.
- Structured timeline consistency where deterministically checkable.
- Complete player and detective briefings.
- Valid content metadata.
- Publication version integrity.
- Content checksum consistency.

Human review must additionally verify narrative consistency, evidence interpretation, spoiler prevention and gameplay fairness.

Automated schema validation alone cannot guarantee that a mystery is logically sound or enjoyable.

### **P5-14 — First handcrafted case**

Create one complete, production-intended case containing:

- Case title and story.
- Cinematic introduction.
- Character backgrounds.
- Incident details.
- Canonical timeline.
- Motives and relationships.
- Player role and objective.
- Private player briefing.
- Detective investigation briefing.
- Witness statements.
- Supporting and opposing evidence.
- Hidden facts and evidence.
- Plausible alternative explanations.
- Opportunities for successful and unsuccessful defenses.

The case must not have a predetermined gameplay verdict.

Create additional variation fixtures to verify replayability, version management and support for both guilty and innocent roles.

**The remaining four launch cases should be expanded after validating the first playable experience.**

### **P5-15 — Future phase compatibility**

### **Phase 5 — Case Management**

Authoritative investigation content

**P6**

Game Engine

**P7**

AI Memory

**P8–9**

Investigation & Detective

**P10**

Referee

Phase 5 must provide the interfaces needed for:

- Session-level variation pinning.
- Authorized case context assembly.
- Evidence and fact reference verification.
- Structured timeline retrieval.
- Detective-specific knowledge retrieval.
- Evidence disclosure authorization.
- Evidence reliability assessment inputs.
- Evidence grouping for future scoring.
- Daily challenge variation selection.
- Case-pack entitlement checks.

Implement the case-domain foundations, not the downstream gameplay systems themselves.

### **P5-16 — Testing and quality assurance**

| Test category     | Required coverage                            |
| ----------------- | -------------------------------------------- |
| Unit tests        | Validation, selection and publication rules  |
| Repository tests  | Database queries and persistence             |
| API tests         | Authentication, filters and response schemas |
| Security tests    | Hidden evidence and private briefing leaks   |
| Database tests    | Foreign keys and uniqueness                  |
| Migration tests   | Fresh database and existing schema upgrades  |
| Version tests     | Published immutability and retirement        |
| Concurrency tests | Simultaneous publication and imports         |
| Import tests      | Idempotency and rollback                     |
| Content tests     | Fact, evidence and timeline consistency      |
| Regression tests  | Existing Phase 3 and 4 functionality         |

Use the existing dedicated `alibi_test` PostgreSQL database and disposable migration test databases.

### **P5-17 — Documentation**

Deliver documentation covering:

- Case module architecture.
- Database schema and relationships.
- Case content format.
- Authoring guide.
- Import and publication commands.
- Version-management rules.
- Visibility and authorization policies.
- API contracts.
- Testing instructions.
- First handcrafted case.
- Known limitations and outstanding decisions.
- Phase 6 integration handoff.

## **3. Proposed module structure**

```
app/modules/cases/
├── __init__.py
├── models.py
├── schemas.py
├── enums.py
├── repository.py
├── service.py
├── router.py
├── dependencies.py
├── exceptions.py
├── validation.py
├── publication.py
├── selection.py
├── visibility.py
├── authoring.py
└── access.py
```

```
content/
└── cases/
    └── first_case/
        ├── case.json
        └── variations/
            └── variation_01_v1.json

scripts/
└── cases/
    └── import_cases.py

tests/
├── unit/
├── integration/
└── fixtures/

docs/
├── case_management.md
└── case_authoring.md
```

This structure is recommended, not a mandatory replacement for existing repository conventions.

## **4. Implementation order**

1. Audit the existing backend and authentication implementation.
2. Finalize case schemas, enums and content contracts.
3. Implement database models and Alembic migrations.
4. Implement repositories and domain services.
5. Implement knowledge separation and access policies.
6. Implement content authoring, import and validation.
7. Implement publication, immutability and version management.
8. Implement case selection and case-pack foundations.
9. Implement authenticated REST APIs.
10. Author and validate the first complete case.
11. Run security, integration and regression tests.
12. Complete documentation and Phase 6 handoff.

## **5. Out of scope**

The following must not unnecessarily expand Phase 5.

| Feature                                    | Assigned phase |
| ------------------------------------------ | -------------- |
| Game session lifecycle                     | Phase 6        |
| Session-level evidence interactions        | Phase 6        |
| Turn processing and gameplay orchestration | Phase 6        |
| AI memory and claim extraction             | Phase 7        |
| AI contradiction detection                 | Phase 8        |
| AI evidence reasoning                      | Phase 8        |
| LangGraph detective workflow               | Phase 9        |
| Detective personalities and strategies     | Phase 9        |
| Suspicion and verdict calculations         | Phase 10       |
| Mobile UI and cinematic presentation       | Phase 11       |
| Payments and real entitlements             | Phase 12       |
| Daily challenge scheduling                 | Phase 12       |
| Full gameplay optimization                 | Phase 13       |
| Production launch                          | Phase 14       |

Also excluded are autonomous AI-generated cases, a separate case microservice and a vector database.

## **6. Final definition of done**

## **Phase 5 acceptance checklist**

## **0/30**

0% completed

Existing Phase 3 and 4 functionality remains unaffected

Case-domain database models implemented

Alembic migrations reviewed and tested

Pydantic schemas and enums implemented

Case repositories and services implemented

Case catalog APIs operational

Guest and registered authentication enforced

Content authoring and import operational

Imports are idempotent and transactional

Case validation engine operational

Publication and retirement workflow operational

Published case content is immutable at database level

Version history is preserved

Multiple variations are supported

Guilty and innocent roles are supported

Canonical facts and evidence are correctly linked

Cross-variation references are rejected

Player and detective knowledge boundaries enforced

Hidden content cannot leak through APIs or logs

Case-pack foundations implemented

Server-side variation selection implemented

Future game engine interfaces prepared

First complete handcrafted case published

Replayability and version fixtures validated

Unit, integration and security tests pass

Migration and regression tests pass

Linting and type checks pass

Documentation completed

Outstanding decisions and deferred work documented

Phase 6 handoff ready

&#x20;Copy checklist

## **7. Previous phase alignment and remaining decisions**

This specification incorporates the Phase 1 PRD, all seven Phase 2 architecture documents, the backend architecture documentation, configuration guide, development guide and deployment handoff.

The following implementation decisions are recommendations rather than previously approved requirements:

- JSON-based case authoring with a CLI importer.
- Draft, published and retired publication states.
- Proposed case module file structure.
- Exact content validation and test organization.

The first case storyline, final variation count, detailed visibility and reliability enums, and replay selection policy still need to be finalized.

I am treating Phases 3 and 4 as completed based on your confirmation. Their latest source code has not been independently audited, and the available backend documentation indicates that durable RabbitMQ worker execution was deferred. That deferred work should remain tracked.

## **Final Phase 5 deliverables**

# **17**

Requirement workstreams

# **7**

Case-domain tables

# **2**

REST endpoints

# **1**

Complete handcrafted case

# **30**

Acceptance criteria

# **0**

Required LLM integrations

**Final exit criterion:** Phase 5 is complete when Alibi can securely author, validate, publish, retrieve and select immutable case variations containing internally consistent facts and evidence, ready for consumption by the game engine.

**Next phase: Phase 6 — Core Game Engine.**