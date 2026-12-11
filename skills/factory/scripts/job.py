#!/usr/bin/env python3
"""The only writer of job state.

  job.py init  <repo>                                   create <repo>/.factory (jobs, repos)
                                                        and keep it out of git through .git/info/exclude
  job.py new   <factory_dir> <job-id> <title>          create jobs/<id>/job.json
  job.py set   <job_dir> <path>=<json> [<path>=<json> ...]
  job.py push  <job_dir> <path>=<json>                  append to a list
  job.py show  <job_dir>                                print job.json

<path> is dotted; a ticket is addressed by id: tickets.t1.stage=\"review\".
A value that is not valid JSON is stored as a string. Every write sets "updated".
"""
import json, os, subprocess, sys, datetime

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def load(job_dir):
    with open(os.path.join(job_dir, "job.json")) as f:
        return json.load(f)

def save(job_dir, job):
    job["updated"] = now()
    path = os.path.join(job_dir, "job.json")
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(job, f, indent=2)
        f.write("\n")
    os.replace(tmp, path)

def parse(value):
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return value

def walk(obj, keys, create=True):
    for k in keys:
        if isinstance(obj, list):
            match = [t for t in obj if isinstance(t, dict) and t.get("id") == k]
            if not match:
                if k.isdigit():
                    obj = obj[int(k)]
                    continue
                raise SystemExit(f"no item with id {k!r}")
            obj = match[0]
        else:
            if k not in obj:
                if not create:
                    raise SystemExit(f"no key {k!r}")
                obj[k] = {}
            obj = obj[k]
    return obj

def assign(job, expr, append=False):
    if "=" not in expr:
        raise SystemExit(f"expected <path>=<json>, got {expr!r}")
    path, value = expr.split("=", 1)
    *parents, last = path.split(".")
    target = walk(job, parents)
    if append:
        target.setdefault(last, []).append(parse(value))
    else:
        target[last] = parse(value)



def init(repo):
    """Create the repo's .factory folder once; never overwrite jobs or profiles."""
    factory = os.path.join(repo, ".factory")
    for sub in ("jobs", "repos"):
        os.makedirs(os.path.join(factory, sub), exist_ok=True)
    found = subprocess.run(["git", "-C", repo, "rev-parse", "--git-common-dir"], capture_output=True, text=True)
    git_dir = found.stdout.strip() if found.returncode == 0 else ""
    if git_dir:
        exclude = os.path.join(git_dir if os.path.isabs(git_dir) else os.path.join(repo, git_dir), "info", "exclude")
        os.makedirs(os.path.dirname(exclude), exist_ok=True)
        lines = open(exclude).read().splitlines() if os.path.exists(exclude) else []
        if ".factory/" not in lines:
            with open(exclude, "a") as f:
                f.write(("" if not lines or lines[-1] == "" else "\n") + ".factory/\n")
    print(factory)


def main(argv):
    if len(argv) < 3:
        raise SystemExit(__doc__)
    cmd, where = argv[1], argv[2]
    if cmd == "init":
        init(where)
        return
    if cmd == "new":
        factory_dir, job_id, title = where, argv[3], " ".join(argv[4:])
        job_dir = os.path.join(factory_dir, "jobs", job_id)
        if os.path.exists(os.path.join(job_dir, "job.json")):
            raise SystemExit(f"job exists: {job_id}")
        os.makedirs(job_dir, exist_ok=True)
        save(job_dir, {"id": job_id, "title": title, "stage": "queued", "stop": None,
                       "path": {}, "choices": [], "gate": [], "repos": [], "tickets": []})
        print(job_dir)
        return
    job = load(where)
    if cmd == "set":
        for expr in argv[3:]:
            assign(job, expr)
    elif cmd == "push":
        for expr in argv[3:]:
            assign(job, expr, append=True)
    elif cmd == "show":
        print(json.dumps(job, indent=2))
        return
    else:
        raise SystemExit(__doc__)
    save(where, job)

if __name__ == "__main__":
    main(sys.argv)
