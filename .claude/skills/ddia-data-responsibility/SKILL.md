---
name: ddia-data-responsibility
description: Ethics, privacy and responsibility in data systems (DDIA 2nd ed., ch. 14 and part of ch. 1). Use when collecting data from producers, plots, location or sensors, defining retention, sharing data, or shipping models and alerts that influence decisions.
---
# Doing the right thing (ch. 14)

- **Predictive analytics** affects people's lives; bias in the data becomes automated bias.
- **Responsibility**: who answers for the error? Is there an explanation, a challenge and a correction?
- **Feedback loops**: the prediction changes the behaviour that later trains the model.
- **Privacy and tracking**: collection becomes surveillance; consent without real choice is fragile.
- **Data as an asset and power**: it is also a liability (leak, sale, change of control).
- The analogy with the Industrial Revolution: social costs need practice and regulation, not only the
  market.
- Law (the book discusses the GDPR) and self-regulation: collect what is necessary, for a declared
  purpose, and delete it.

## Questions
What data is personal? For what purpose? For how long? How do you delete it also from derivatives,
backups and immutable logs? Who may see it? What is the harm of a wrong or missing alert?

## In Lattinus [Inference]
- A plot boundary tied to a producer can identify a person: assess it under the LGPD with legal support.
- Every alert must carry `confidence_score`, `model_version` and the date of the data.
- Measure error by producer size and crop; a family farmer must not get the worst model.
- Harvest ground truth needs consent and a defined purpose.
- Plan deletion (e.g. keys per data subject) before writing personal data to immutable storage.
