# Multi-repo

Ship runs in the repo the session started in (`HOME_REPO`) and builds there. A job that also touches other repos builds in each of them through its own worktree; the job's files stay in `HOME_REPO/.ship`.

## The repo list

`SHIP/repo-list.md` lists the other repos (`HOME_REPO` itself is never listed). When an input names a repo that is not on it, look for a git repo of that name beside `HOME_REPO` (in its parent folder). Found once → add it, with one line on what it holds from its README or build file, and say so. Not found, or more than one match → ask for its path. Then add it:

```markdown
# Work repos

- `../export-func`: Azure Function app that exports orders (C#, GitHub)
- `../export-infra`: Terraform for the export resources (GitHub)
- `../observability`: alerts and dashboards as code (GitHub)
```

Paths are relative to `HOME_REPO`. One line each: what the repo holds.

## Tickets across repos

- Each Ticket names one repo. Work in two repos is at least two Tickets.
- Check `after:` with the forge: `gh pr view <n> --repo <owner/name> --json state` must say `MERGED`. A ticket that waits has stage `waiting`.
- When merged is not enough (the change must be deployed first), the spec says so on the ticket, and Ship stops at `needs-human` until the human confirms the deploy.
