# Notion Source Map

Root page: **Lattinus** (Genesis Corp.). Use this map to know where authoritative content lives.
Status: Notion documents marked *Proposed* stay Proposed until M06. The "Hermes Agent / AI Context Engineering"
section is marked "ignore" by the owner — do not use it.

| Need | Notion page |
|------|-------------|
| Repo bootstrap, milestones M00–M06, dependency policy, governance | Lattinus \| Getting Started Repo · v2.1 (supersedes v2.0) |
| 14 layers and per-layer document families | Arquitetura da Plataforma |
| Layer → workspace member mapping, module playbook | Lattinus \| Guias de Desenvolvimento · Template — Playbook de Módulo |
| Canonical document templates | Templates Markdown \| Padrão Documental Lattinus |
| Python workspace manual | Manual de Workspace Python \| Lattinus |
| Repo meta files (CHANGELOG, CONTRIBUTING, CODE_OF_CONDUCT, .gitignore, issue templates, CI) | Project Metadata section |
| Orbital platforms, spectral indices | Plataformas Orbitais · Catálogo de Índices Espectrais (Spyndex) |
| Edge hardware (hypothesis) | Lattinus Omnilink Edge (+ v2 proposal) |
| Strategy, personas, positioning, market gap | Strategic Foundation + Relatórios sections |
| Design/brand | Lattinus Design System & Media Checklist · Genesis Brand System |

Known source issues:
- CONTRIBUTING.MD in Notion is a generic npm/pip template; the real workflow is `uv`.
- Colab (1.7) and Edge (1.8) are explicitly hypotheses.

Refresh when the owner publishes a new **Getting Started Repo** version (current: v2.1) or when an
ADR changes the architecture. The domain docs (ARQ/STK/ADR/DEV/IF/INT) stay **Proposed** until M06
proves them — mirror any change into `../rules/` in the same PR (no rule hidden in code).
