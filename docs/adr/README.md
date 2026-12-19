# Architecture Decision Records

Decisions about this repository (the development environment), and every
deviation from a SHOULD rule of the
[architecture guide](https://github.com/FabioTessaro/tcf_platform/blob/main/guide/README.md), are recorded here
(rule `FND-GOV-004`). Proposals that change the guide are ADRs of the platform
repository, where the guide lives (`FND-GOV-010`).

- One file per decision: `NNNN-<slug>.md`, numbered in order, never renumbered.
- Use the [ADR template](https://github.com/FabioTessaro/tcf_platform/blob/main/guide/90-appendices/adr-template.md).
- An ADR cannot override a MUST rule of the guide: change the guide instead.
- A decision that is replaced keeps its file, with status
  `superseded by NNNN`.

## Index

| ADR | Title | Status |
|---|---|---|
| [0001](0001-dev-environment-follows-latest.md) | The development environment follows the latest images and tools | accepted |
| [0002](0002-github-as-interim-host.md) | GitHub is the interim git and CI host | accepted |
| [0003](0003-scaffolding-and-platform-bootstrap.md) | Scaffolded repositories and the platform bootstrap | accepted |
| [0004](0004-single-maintainer-repositories.md) | Single-maintainer repositories merge after self-review | accepted |
| [0005](0005-platform-lock-follows-release-tags.md) | platform.lock follows release tags | accepted |
| [0006](0006-multimodal-semantic-search.md) | Multimodal semantic search with swappable models | moved: platform ADR 0004 |
| [0007](0007-search-options-and-restricted-collections.md) | Search options, bounded results and restricted collections | moved: platform ADR 0005 |
| [0008](0008-release-promotion-and-rollback.md) | Releases promote the tested image; deploys can be rolled back | moved: platform ADR 0006 |
| [0009](0009-core-auth-endpoints.md) | Core's auth endpoints are guest-reachable | moved: platform ADR 0007 |
| [0010](0010-logging-and-guide-candidates.md) | Logging levels and format, the development reset-link log, and the last guide candidates | moved: platform ADR 0008 |
