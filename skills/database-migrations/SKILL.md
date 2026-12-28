---
name: database-migrations
description: Plan and execute database schema migrations safely — expand/contract changes, backfills, locking behavior, and rollback — without downtime or data loss. Use when adding/altering columns or tables, backfilling data, or changing constraints on a live database.
---

# Database Migrations

Schema changes on a live database are surgery on a running system. The
question is never just "is the SQL correct?" but "what locks, for how long,
and how do we get back?"

## When to use

- Adding, renaming, retyping, or dropping columns/tables.
- Backfilling or transforming existing rows.
- Adding indexes, unique constraints, or foreign keys to populated tables.
- Not for: throwaway dev databases with no data worth keeping — just
  recreate those.

## Workflow

1. **Know your table before touching it.** Row count, size, write rate,
   longest-running queries, current indexes. A migration that is instant
   on 1k rows can lock a 50M-row table for minutes.
2. **Use expand → migrate → contract.** (1) Expand: add the new
   column/table/index in a backward-compatible way; deploy code that
   writes both old and new. (2) Migrate: backfill in batches; switch reads
   to the new shape. (3) Contract: only after old code is gone, drop the
   old column/constraint. Never rename in place on a live system.
3. **Check locking behavior for your engine/version.** Adding a column
   with a constant default, creating an index (`CONCURRENTLY` in Postgres),
   adding a FK/unique constraint — each has different lock levels. Look it
   up for your exact database; don't assume.
4. **Backfill in small, resumable batches.** `WHERE id BETWEEN …` chunks
   with commits between, throttling if replication lag grows, idempotent
   updates so a re-run is safe. Never one giant `UPDATE` over the table.
5. **Add constraints in two steps where supported.** Create the constraint
   `NOT VALID` (or equivalent), then validate separately, so the long scan
   doesn't hold a strong lock.
6. **Make the migration idempotent and ordered.** `IF NOT EXISTS` guards
   where appropriate, one logical change per migration file, migrations
   committed with the code that needs them, applied by one tool/path only.
7. **Write the rollback before running the forward path.** Down-migration
   or restore plan, tested. For destructive steps (drop column), the
   rollback is a backup — verify the backup exists and restores.
8. **Test on production-like data.** Restore a snapshot (or generate
   realistic volume) in staging; time the migration; watch locks and
   replication lag while it runs.
9. **Deploy in the safe order.** Schema expand before code that needs it;
   contract after code that used the old shape is fully retired. During
   rolling deploys, old and new code must both work against the schema.

## Checklist

- [ ] Table size, write rate, and lock behavior known for this change
- [ ] Expand/migrate/contract phases separated across deploys
- [ ] Indexes built concurrently (or engine equivalent)
- [ ] Backfill batched, throttled, idempotent, resumable
- [ ] Constraints added without long strong locks where possible
- [ ] Rollback/down path written and tested; backup verified
- [ ] Timed on production-like data volume in staging
- [ ] Old and new app versions both work during the transition

## Anti-patterns

- **Rename/drop in the same deploy as the code change** — old instances
  still running will error the moment the schema moves.
- **The one-shot backfill** — a single huge `UPDATE` that locks rows,
  bloats WAL/undo, and stalls replication.
- **Adding a unique index to dirty data** — deduplicate first, or the
  migration fails halfway through a deploy window.
- **Editing an already-applied migration** — environments diverge silently;
  write a new migration instead.
- **Testing migrations only on an empty database** — every migration is
  fast and correct on zero rows.

## Verification

- Migration applied and rolled back cleanly on a staging copy with
  realistic data; timings recorded.
- Row counts and spot-checked values match before/after backfill;
  checksums or aggregate comparisons for transformed columns.
- Application tests pass against both the pre- and post-migration schema
  during the transition window.
