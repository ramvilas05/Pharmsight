# Database schema

PostgreSQL 16 with the `vector` extension. Tenant-owned tables require `tenant_id`.

| Table | Purpose | Tenant key |
|---|---|---|
| tenants | Customer boundary | root |
| roles | Shared Admin / Business User names | none |
| users | Login identities | `tenant_id` |
| documents | Source metadata, hash, status, raw text | `tenant_id` |
| chunks | Overlapping text passages | `tenant_id`, `document_id` |
| embeddings | pgvector vectors (1536) | `tenant_id`, `chunk_id` |
| ingestion_jobs | Processing attempts and failures | `tenant_id`, `document_id` |
| sales_records | Synthetic commercial facts | `tenant_id` |
| conversations | Chat sessions | `tenant_id`, `user_id` |
| messages | User and assistant turns plus evidence JSON | `tenant_id`, `conversation_id` |

Migrations:

- `001_foundation` — core tables and pgvector
- `002_raw_text_messages` — `documents.raw_text` and `messages`

Unique constraint `documents (tenant_id, content_hash)` prevents duplicate indexing inside a tenant.
