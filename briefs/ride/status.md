# RIDE — production page

[status.json](status.json) holds the authored scene states, the decisions waiting
on the director and a dated log. Build with
`python3 tools/production/status-page.py ride`; add `--check` to verify freshness.
The generated page stays in the ignored workspace and is published privately for
the director's comments.

Statuses are authored from decisions and reviewed results, never inferred from
files. Frame inspection, technical checks, real-time listening and director
approval remain separate. Accounting and provider operation identifiers stay private.
