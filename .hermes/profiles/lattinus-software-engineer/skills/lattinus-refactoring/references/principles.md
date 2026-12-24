# Design principles for refactoring

Use these to justify and review a change. They are lenses, not goals: applying a principle without a
real problem is not a reason to refactor.

## Priority when principles conflict

Behavior preservation and the invariants in SKILL.md come first. Then:

| # | Principle | Question to ask | Watch out |
|---|---|---|---|
| 1 | SRP (single responsibility) | Does this component have more than one reason to change? | Do not split into trivial fragments |
| 2 | SoC (separation of concerns) | Are domain, application, infrastructure and presentation mixed? | A lens, not an order to create these folders |
| 3 | Low coupling | Can an implementation be replaced without touching the rest? Any cycles? | Interfaces with no real need add coupling to concepts |
| 4 | High cohesion | Do these elements serve one purpose? | |
| 5 | DRY | Is the same knowledge or rule represented twice? | Similar code may be different responsibilities |
| 6 | KISS | Is there a simpler solution that is enough? | Vetoes premature layers and abstractions |
| 7 | SOLID | Does the design allow safe extension and substitution? | Apply according to context and complexity |
| 8 | YAGNI | Is there a current, real need? | Vetoes speculative parameters and hooks |

## SOLID

- **S**ingle Responsibility: one well-defined responsibility.
- **O**pen/Closed: open to extension, closed to modification.
- **L**iskov Substitution: subtypes work wherever the base type is expected.
- **I**nterface Segregation: consumers do not depend on methods they do not use.
- **D**ependency Inversion: depend on abstractions, not on concrete details.

## Complementary

- **POLA (least astonishment):** names match behavior; `validate_asset()` must not persist the asset.
- **Composition over inheritance:** when it gives a more flexible structure.
- **Encapsulation:** hide internal details.
- **Explicit over implicit.**
- **Immutability:** avoid unexpected state changes.
- **Fail fast:** expose errors early.

Fail fast, immutability and POLA fixes can change behavior (a new or earlier exception, a removed
side effect, a public rename). When they do, they are not refactoring: report them as a separate
change.

## Example (ingestion)

A large ingestion component may be split into acquisition, validation and persistence
responsibilities. Persistence still goes through the storage adapter contract.
