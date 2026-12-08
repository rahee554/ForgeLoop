---
name: lean-engineering
description: "Apply Ponytail-inspired necessity, reuse, performance and simplicity checks without weakening correctness."
---

Before code ask whether requested behavior needs a new implementation. Check existing functions, standard library, framework primitives, configuration and deletion/simplification before adding a dependency or abstraction. Prefer simple correct implementation with measured performance; do not trade away acceptance, security, accessibility, error handling or tests. Avoid new queues/caches/services without evidence. For CPU/RAM-sensitive work record baseline and compare representative workload, data sizes and failure modes; no invented metrics. If complex option is necessary, record why simpler alternatives fail. Review diff and delete redundant new code only when safe.
