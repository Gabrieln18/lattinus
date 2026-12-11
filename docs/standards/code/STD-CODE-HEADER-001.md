# STD-CODE-HEADER-001 — Source File Header Standard

| Metadata | Value |
|---|---|
| Document ID | STD-CODE-HEADER-001 |
| Project | Lattinus |
| Organization | Genesis Corp. |
| Version | 1.0.0 |

## 1. Purpose

Establish a standardized source file header across the Lattinus project, ensuring consistent identification, ownership, and maintenance information.

## 2. Scope

This standard applies to the following languages:

- Python (`.py`)
- Go (`.go`)
- TypeScript (`.ts`, `.tsx`)
- YAML (`.yaml`, `.yml`)

## 3. Header Structure

All applicable files MUST follow the structure below, adapting only the comment syntax to the respective language.

```text
# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       [MODULE_NAME]
# Component:    [COMPONENT_NAME]
#
# File:         [FILE_NAME]
# Description:  [FILE_DESCRIPTION]
#
# Maintainer:   [MAINTAINER_NAME]
#
# License:      See LICENSE in the project root.
# =============================================================================
```

## 4. Metadata Rules

| Field | Requirement |
|---|---|
| Copyright | MUST identify the actual copyright holder. |
| Project | MUST be `Lattinus`. |
| Module | MUST identify the responsible architectural module. |
| Component | SHOULD identify the responsible component. |
| File | MUST match the actual filename. |
| Description | MUST describe the file's primary responsibility. |
| Maintainer | SHOULD identify the responsible maintainer. |
| License | MUST reference the applicable project license. |

## 5. Placeholder Convention

Variable values MUST use uppercase snake case enclosed in square brackets.

Examples:

- `[MODULE_NAME]`
- `[COMPONENT_NAME]`
- `[FILE_NAME]`
- `[FILE_DESCRIPTION]`
- `[MAINTAINER_NAME]`

Placeholders MUST be replaced with actual values before completion.

## 6. Implementation Rules

- New applicable source files MUST include this header.
- Field ordering MUST remain consistent across all supported languages.
- All metadata values MUST be written in English.
- The copyright year MUST NOT be updated automatically with every modification.
- Generated files and third-party dependencies MUST be excluded.
- The `Maintainer` field MAY be omitted when no responsible maintainer is defined.

## 7. Governance

Genesis Corp. is responsible for maintaining this standard.

Changes to the header structure or its requirements MUST be reflected in an updated version of this document.

---

**Document ID:** STD-CODE-HEADER-001  
**Version:** 1.0.0  
**Organization:** Genesis Corp.  
**Project:** Lattinus