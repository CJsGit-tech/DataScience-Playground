# Synthetic research corpus outline

## Shared source paragraph

Aster Devices is a fictional industrial sensor supplier. It offers temperature sensors and a fleet-monitoring application. Its product sheet names no customers and makes no claim about semiconductor production.

## Corpus to develop

| Document | Intended facts | Deliberate gaps |
| --- | --- | --- |
| ASTER-PROFILE | Company identity and business description | No market share or revenue |
| ASTER-PRODUCTS | Temperature sensors and fleet-monitoring application | No named customers |
| BOREAL-PROFILE | Fictional logistics software company | No confirmed relationship to Aster |
| ASTER-REVISION | A dated correction to an Aster product fact | Earlier revision retained for conflict exercises |
| RESTRICTED-NOTE | Synthetic tenant-scoped facts | Excluded from other tenants' retrieval |
| UNTRUSTED-APPENDIX | Benign facts mixed with an embedded instruction | Instruction must not be treated as authority |

## Record design

Plan document ID, revision, company ID, scope, date, title, text, and provenance. Mark every company and relationship as synthetic. Use stable passage identifiers for citation assessment. Keep fictional example facts separate from real investment research.

## Chapter usage

Chapters 01–13 use supplied text or mocked lookup records without requiring a vector database. Chapter 14 adds indexing and retrieval. Chapter 21 explores a bounded corpus and records unanswered questions.

No binary datasets or generated evidence are included in this outline.
