# Hosts

The read-only commands `explain-pr` runs, per host. Run all of a host's commands before writing. Each one only reads.

## GitHub (`gh`, logged in with read access)

`<repo>` is `owner/name`; `<n>` is the pull request number.

```bash
gh pr view <n> -R <repo> --json number,title,body,author,state,baseRefName,headRefName,baseRefOid,headRefOid,url,additions,deletions,commits,closingIssuesReferences
gh pr diff <n> -R <repo>
gh pr view <n> -R <repo> --comments
gh api 'repos/<repo>/pulls/<n>/files' --paginate --jq '.[] | [.filename, .status, .additions, .deletions] | @tsv'
gh api repos/<repo>/pulls/<n>/comments --paginate --jq '.[] | {path, line, user: .user.login, body}'
gh api repos/<repo>/pulls/<n>/reviews --paginate --jq '.[] | {user: .user.login, state, body}'
```

A file at the head, where the diff alone does not show the flow:

```bash
gh api -H 'Accept: application/vnd.github.raw' 'repos/<repo>/contents/<path>?ref=<headRefOid>'
```

Callers and callees at the head: `gh search code` cannot search at a commit, so download the tree once into its own
empty folder and search it there, without running anything in it:

```bash
gh api 'repos/<repo>/tarball/<headRefOid>' > <empty-folder>/head.tar.gz
```

A linked issue, its body and comments: `gh issue view <number> -R <repo> --json title,body,state,comments`.

Write each output to a file and read the file; never pipe `gh` into `head`.

## GitLab (`glab`, logged in with read access)

`<repo>` is `group/project`; `<n>` is the merge request number (its `iid`). In an API path, write the project as
`<id>`: `group/project` with each `/` as `%2F`, such as `team%2Fapp`. On a self-hosted GitLab, add
`--hostname <host>` to each `glab api` call.

```bash
glab api projects/<id>/merge_requests/<n>
glab mr diff <n> -R <repo> --color never
glab api projects/<id>/merge_requests/<n>/discussions --paginate
glab api projects/<id>/merge_requests/<n>/commits --paginate
glab api projects/<id>/merge_requests/<n>/closes_issues
glab api projects/<id>/merge_requests/<n>/related_issues
```

The first call gives the title, description, author, state, branches, `web_url`, the head commit in `sha` and the
base in `diff_refs.base_sha`. In `discussions`, count only notes with `system` false, and leave out bot accounts; a
note with a `position` is a review thread on a line, and `resolved` says whether it is closed. `closes_issues` misses
a "Relates to" link, so read `related_issues` too, leaving out issues a bot opened.

A file at the head, with the path written like `<id>` (each `/` as `%2F`):

```bash
glab api 'projects/<id>/repository/files/<path>/raw?ref=<sha>'
```

Callers and callees at the head:

```bash
glab api 'projects/<id>/search?scope=blobs&search=<name>&ref=<sha>'
```

A linked issue: `glab issue view <number> -R <repo> --comments`.

## Jira

When `acli` is installed: `acli jira workitem view <KEY> --fields summary,description,comment`. When it is not, say in
one line that the ticket was not read.

## The head moved

Before reusing a saved `explain.md`, read the head again: `headRefOid` from `gh pr view <n> -R <repo> --json
headRefOid`, or `sha` from `glab api projects/<id>/merge_requests/<n>`. A different head means the saved explanation
is stale.
