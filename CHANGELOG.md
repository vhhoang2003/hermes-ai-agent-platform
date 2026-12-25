# Changelog
## [1.0.0] - unreleased (content approved; publication pending)

Owner approved, for this release: employer/ownership clearance, the AI-assisted
authorship statement, MIT licensing for the 13 hardware-engineering skills
(front-matter still reads `LicenseRef-Local`; the repository LICENSE governs),
and publication of the sanitized LLM routing topology.
### Added
- Browser execution router (7 tiers), UIA/vision bridges, Playwright workflows, regression tests (31).
- Desktop security gateway (readable refactor of the production design) with 24 unit tests.
- Architecture diagrams (Mermaid), ADRs, threat model, benchmarks, skill catalog, hardware-lab excerpt.
### Changed (vs. the private originals)
- Removed machine-specific paths and the environment-variable name containing a local port hash; credentials are read from the environment only.
- Fixed a regex validation flaw found during refactor (`$` vs trailing newline; Unicode digits).
