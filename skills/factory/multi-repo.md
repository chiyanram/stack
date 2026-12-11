# Multi-repo

The factory runs in the repo the session started in (`HOME`) and builds there. A job that also touches other repos builds in each of them through its own worktree; the job's files stay in `HOME/.factory`.

## The repo list

`FACTORY/repo-list.md` lists the other repos (`HOME` itself is never listed). When an input names a repo that is not on it, ask for its path and one line on what it holds, then add it:

```markdown
# Work repos

- `../export-func`: Azure Function app that exports orders (C#, GitHub)
- `../export-infra`: Terraform for the export resources (GitHub)
- `../observability`: alerts and dashboards as code (GitHub)
```

Paths are relative to `HOME`. One line each: what the repo holds. When the input names a repo not on the list, ask the human to add it first.

## Tickets across repos

- Each Ticket names one repo. Work in two repos is at least two Tickets.
- `after:` names the Tickets that must be **merged** before this one starts. Infra before the code that uses it; the producer before the consumer.
- Check `after:` with the forge: `gh pr view <n> --repo <owner/name> --json state` must say `MERGED`. A ticket that waits has stage `waiting`.
- When merged is not enough (the change must be deployed first), the spec says so on the ticket, and the factory stops at `needs-human` until the human confirms the deploy.
- Each PR body lists its sibling PRs by link.

## Profiles

One profile per repo: `HOME/.factory/repos/<repo>.md`. Every agent that works on a ticket reads the profile of that ticket's repo.
