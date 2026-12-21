# Current CEA source snapshot — supersedes earlier pre-upload inventory

**Snapshot date:** 2026-12-21  
**Source repository:** \`vitoldsvisvaldis-bit/formulas\`  
**Source commit:** \`183b0fa0d2682a255d57d5df6eed115ed4e18834\`

The earlier inventory in this document's §2.2 described the pre-upload \`formulas\` tree (35 entries) and stated that the local CEA archive had not yet been published. That description is historical and is no longer the current repository state.

Verified post-upload state:
- recursive remote tree: 1,623 entries, not truncated;
- \`CEA\` subtree: 1,587 entries;
- \`CEA\` files: 1,295;
- \`CEA\` directories: 292;
- three Git LFS objects uploaded successfully (511 MB total transfer);
- \`symbols.tsv\` and \`mechanism_candidates.tsv\` were accepted as regular Git blobs, with GitHub large-file warnings.

The uploaded corpus is now available in \`formulas/main\`. The prior note that historical Arduino source was absent from the **SW_Station** tree remains true: source presence in \`formulas\` does not mean it is integrated into the SW_Station firmware baseline.

See [CEA Source-Code Audit and Reusable Calculations](CEA_SOURCE_CODE_AUDIT_2026-12-21.md) for the targeted content review, identified defects, and safe integration disposition.

---

The sections below preserve the pre-upload reconciliation record for historical reference; consult the current snapshot above before relying on repository inventory statements.
