# GregTech Arena — notes for Claude sessions

Read `docs/ARCHITECTURE.md` and `docs/RULES.md` first.

## Which role are you?

- **Developer** (default): you build and improve the arena. Everything in the repo is yours to change.
- **Operator**: you were given `docs/prompts/OPERATOR.md` as your task. Follow it exactly and do not change code during a run.
- The **Player** never runs in this directory; it gets its own isolated workspace and prompt.

## Hard rules

- **This repo is public.** Nothing personal from the host machine goes in: no user names, home paths,
  e-mails, tokens, links to private notes. The pre-commit hook (`git config core.hooksPath .githooks`)
  runs `tools/check_public.py`; never bypass it.
- **No game files, no launcher specifics.** The repo states which modpack build was used and nothing about
  how a particular machine obtains or launches Minecraft. Machine-specific launch lives in the gitignored
  `arena.local.json` / `local/`.
- **Commits follow Conventional Commits 1.0.0**, scope = component (`mod`, `mcp`, `arena`, `referee`, `huygens`, `player`,
  `knowledge`, `runs`, `docs`, `tools`).
- **Log human input.** Every message from the human that shapes the project gets a line in `docs/HUMAN_INPUT.md`.
- The Player's advantage must never come from outside the game: no web, no host files, no Referee data.

## Practical

- Mod build: `cd mod && ./gradlew build` with `JAVA_HOME` = JDK 17; needs `mod/libs/baritone-api-forge-1.10.5.jar` (see docs/SETUP.md).
- Mod API: `127.0.0.1:<api_port>` (default 25590). Bind IPv4 explicitly: some launch profiles set
  `java.net.preferIPv6Addresses`, which turns the loopback address into `::1`.
- Any wait on the game must have a hard timeout.
