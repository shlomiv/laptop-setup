# Global Instructions
## PR Reviews — ALWAYS PENDING
When posting PR reviews via `gh api`, ALWAYS use `"event": "PENDING"`. NEVER use `"event": "COMMENT"`, `"APPROVE"`, or `"REQUEST_CHANGES"`. Pending reviews are invisible to PR author — user will reword and submit manually on GitHub. Submitted reviews cannot be deleted.
## Branch Naming
Branches MUST follow: `<user>/<work-item>_<short-summary>`
Example: `shlomi/FDE-38_zendesk-brand-filtering`
## Git Push to Private `shlomiv` Repos
global gitconfig has `url.git@github.com:.insteadOf=https://github.com/` which forces SSH for all GitHub repos. SSH key loaded by default (`shlomi-dr`) doesn't have access to personal `shlomiv` repos.
To push to `shlomiv` private repos, temporarily unset global insteadOf, push via HTTPS (gh credential helper authenticates as `shlomiv`), then restore:
```
git config --global --unset url.git@github.com:.insteadOf && git push 2>&1; PUSH_EXIT=$?; git config --global url.git@github.com:.insteadOf https://github.com/; exit $PUSH_EXIT
```
Prerequisites:
- `gh auth switch --user shlomiv` (if not already active)
- `gh auth setup-git` (one-time, sets gh as credential helper)
- Remote must be HTTPS: `git remote set-url origin https://github.com/shlomiv/<repo>.git`
## DevRev SQL API (internal/tables.*)
Validate SQL queries against DevRev org before implementing in workflow or skill.
All endpoints: POST, same auth header `$(devrev-pat get <pat-name>)`.
### tables.query.execute — Run SQL
```
curl -qX POST "https://api.devrev.ai/internal/tables.query.execute" \
  -H "Authorization: $(devrev-pat get <pat-name>)" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -d '{
    "query": "SELECT count(*) FROM devrev.ticket",
    "response_format": "JSON"
  }' | jq -r .data | base64 -d | jq .
```
### tables.schemas.get — Single table schema
```
curl -sX POST "https://api.devrev.ai/internal/tables.schemas.get" \
  -H "Authorization: $(devrev-pat get <pat-name>)" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -d '{"table_name": "configuration_item"}' | jq .
```
### tables.schemas.list — All tables + fields
```
curl -sX POST "https://api.devrev.ai/internal/tables.schemas.list" \
  -H "Authorization: $(devrev-pat get <pat-name>)" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -d '{"include": ["fields"]}' | jq .
```
