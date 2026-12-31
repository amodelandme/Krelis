---
name: slopwatch
description: Slopwatch catches LLM shortcuts in .NET changes - disabled tests, suppressed warnings, empty catches, test delays, NoWarn, CPM bypass, dynamic. Use after changing any .cs, .csproj or .props file, and whenever a Slopwatch finding appears.
user-invocable: false
---

# Slopwatch

Slopwatch is a Roslyn-based CLI (`Slopwatch.Cmd`, github.com/Aaronontheweb/dotnet-slopwatch). It flags changes that make a build or test pass without fixing the problem.

## Rules

| Rule | Severity | Catches |
|------|----------|---------|
| SW001 | Error | Disabled tests: `Skip=`, `Ignore`, `#if false` |
| SW002 | Warning | `#pragma warning disable`, `SuppressMessage` |
| SW003 | Error | Empty catch blocks |
| SW004 | Warning | `Task.Delay` / `Thread.Sleep` in tests |
| SW005 | Warning | `NoWarn`, `TreatWarningsAsErrors=false` in project files |
| SW006 | Error | `VersionOverride` or inline `Version` (CPM bypass) |
| SW021 | Error | The `dynamic` keyword |

## Setup (once)

1. Install it as a local tool: `dotnet tool install --local Slopwatch.Cmd --version 0.5.0`.
2. Run `dotnet slopwatch init` right after scaffolding, so the committed `.slopwatch/baseline.json` starts empty.
3. In CI (GitHub Actions), run `dotnet tool restore` then `dotnet slopwatch analyze -d . --fail-on warning`. CI is the gate: it holds whichever agent or human wrote the change.
4. Run `dotnet tool restore` in a fresh checkout. Both project hooks use `dotnet slopwatch analyze -d . --hook` to check Git changes after edits. The owner reviews and approves hooks in each client.

   - **Codex** uses [`.codex/hooks.json`](../../../.codex/hooks.json) for `Edit|Write`. Check `/hooks` in a trusted project. Exit code 2 sends findings on stderr to the agent.
   - **Antigravity CLI** reads `AGENTS.md` and `.agents/skills/` directly. Start `agy` at the repository root and inspect `/hooks` for [Slopwatch](../../hooks.json). After `write_file` or `edit_file` on a .cs, .csproj or .props file, the [Python 3 adapter](../../slopwatch.py) appends findings to the tool result. Antigravity ignores nonzero hook exits.

   Shell edits can bypass both matchers. Run the full CI command before reporting a clean scan.

## When a finding appears

1. Fix the cause. Common real fixes in this codebase:
   - **Flaky concurrency test:** synchronize with a `Barrier` or `TaskCompletionSource`, never `Task.Delay`.
   - **Time-dependent logic** (hold TTL, sweeper): inject the clock and advance it in the test. Do not sleep.
   - **Nullable warning:** fix the type or the flow. Do not use `#pragma` or `!`.
   - **Empty catch:** catch the specific exception and handle or log it, or let it propagate.
2. Suppress only when the pattern is genuinely required, and say so in your report to the owner. The justification must be at least 20 characters, or the suppression is silently ignored:

   ```csharp
   // slopwatch-ignore: SW004 Verifies real lock_timeout expiry against Postgres
   await Task.Delay(TimeSpan.FromSeconds(3), ct);
   ```

   The comment covers its own line and the next one, and it must sit above the reported line: for SW003 that is the `catch` line, for SW001 the attribute line. For a whole method, use `[SlopwatchSuppress("SW0xx", "justification", "category")]` on that method.
3. Never edit `.slopwatch/baseline.json`, never run `--update-baseline` and never change `.slopwatch/config.json` to make a check pass. Those are the owner's decisions.
