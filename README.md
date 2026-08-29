# noticeproof-genlayer
GenLayer powered verifier for public notices, circulars, and official announcements.
## NoticeProof Verification

NoticeProof verifies public notices against trusted source pages and preserves an auditable record of each verification.

Each verification records:
- the canonical source URL
- the trusted source domain
- the notice content
- a content hash
- the verification result
- the historical verification record

A new verification does not silently overwrite an earlier result. Historical records remain available for audit and comparison across revisions.

## Verification Flow

1. Fetch the canonical notice source.
2. Validate that the source belongs to a trusted domain.
3. Extract and normalize the notice content.
4. Generate a content hash for the notice.
5. Store the verification result as an immutable per-notice record.
6. Allow historical lookup of previous verification results.

## Goal

The goal is to make public notices independently verifiable, traceable, and auditable across revisions.
