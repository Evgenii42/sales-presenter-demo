# Design

The legacy `.company-evidence article:first-child .scene-label` selector is more specific than the generic brand scene-label rule. A scoped P01 card-label selector in brand-system.css must win that cascade and use the existing black token. No !important declaration, content cleanup or author JSON change is needed. Both manager and client entry points receive a stylesheet cache-key bump.
