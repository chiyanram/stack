Interview the user until you share an understanding of every decision the spec needs. Map this as a **design tree**: every decision branches into the decisions that hang off it.

The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask one frontier question per message, with your recommended answer, then wait for the answer before the next.

Format a question like so:

```
❓ **Q3** - **<question title>**: <question body, might be multiple paragraphs, including multiple choices>

➡️ <your recommended answer>
```

Word each question so "yes" accepts your recommended answer.

Each answer reshapes the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier before the next question.

Finding _facts_ is your job, never the user's. When a question needs a fact from the environment (the repo, the research, the machine), look it up; don't ask the user for anything you could look up yourself. The _decisions_ are the user's: put each to them and wait.

The session is done when the frontier is empty: each decision is answered by the user or written as a Default with its source, and nothing is silently assumed. Do not act on it until the user confirms you have reached a shared understanding.
