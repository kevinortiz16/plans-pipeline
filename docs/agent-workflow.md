# Agent workflow

The CLI does the deterministic work. Around it, each monthly step is written as an **agent skill**: a short Markdown file of instructions that an AI assistant loads when the user asks for that step in plain language ("find January's plans for Miami", "publish week 2 for D.C."). The assistant does the parts that need judgment and calls the CLI for the parts that must be exact.

| Step | What the agent does | What the code guarantees |
|---|---|---|
| 1. Research | Searches the web for 10 plans per week (Monday to Sunday) per city, prioritizing categories in a fixed order and writing in the brand's voice | n/a |
| 2. Image prompts | Writes one photorealistic prompt per plan and size, one clear subject, no text | `plans image-prompts --check`: numbering, ratios, required clauses, length |
| 3. Guide | Fills the guide JSON from the 24 plans the team picked | `plans guide --check` and `--order`: fields, dates, categories, limits, image numbers |
| 4. Video scripts | Picks 5 plans per week (strongest first and last) and writes 10–12 s of narration plus a video prompt per plan | `plans scripts --check`: plan count, timing, sign-off phrase, prompt length |
| 5. Website | Inserts that week's 5 plans hidden, shows the rows to the user for approval before writing | `plans publish-sql`: one city, one week, seven days, no deletes |

## Guardrails written into the skills

- The agent shows database rows and waits for approval before inserting anything, never deletes rows, and never changes the schema.
- Secrets are never typed into the chat: uploads and SQL run with the user's own CLI session.
- Only the plans said in that week's video go on the website, and only for that week.
- Text for the audience is in Spanish, in a warm human tone, without em dashes.

## Why split it this way

Language models are good at research, selection and writing, and unreliable at counting seconds, keeping numbering consistent across files or computing dates across time zones. Putting every countable rule in tested code, and letting the agent call `--check` until it passes, gives the speed of the agent with the reliability of the code.
