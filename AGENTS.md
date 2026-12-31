# Krelis agent guide

## Workflow and approvals

Human approves each specification, then the complete ticket set once. Agents handle approved tickets in dependency order. Return changes to behavior, architecture, public contracts, material cost or risk to Human. **Every merge requires Human's explicit approval** after passing checks and independent review. Keep publication, production access and destructive operations separately authorized.

For every material claim ask **What defective implementation could still pass this test?** Turn reproducible defects into executable checks immediately.

Use the repository copies under `.agents/skills/` even when similarly named plugin skills exist. Read the relevant SKILL.md directly if needed. The local workflow also governs supporting skills. No plugin is required. Follow [roles, approvals and reporting](docs/agents/workflow.md) and [verification and corrections](docs/agents/verification.md). Keep learning records outside this repository.

| Task | Primary skill | Read selectively |
| --- | --- | --- |
| Resolve a requirement | grill-and-learn | [Capability map](docs/Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md#adrs-by-capability), [glossary](GLOSSARY.md), [domain conventions](docs/agents/domain.md), relevant [ADRs](docs/adr/) |
| Prepare delivery | to-spec, to-tickets | [Blueprint](docs/Double-Entry%20Ledger%20Architecture%20%26%20Product%20Blueprint.md), [manifest](docs/specs/README.md), [invariants](docs/invariants.md), [tracker](docs/agents/issue-tracker.md) |
| Implement or diagnose | implement, diagnosing-bugs | Approved ticket, affected source and tests, [CI](.github/workflows/ci.yml) |
| Evaluate a revision | code-review | Accepted rules, actual diff and independently reproduced evidence |

Written ADRs take precedence over the blueprint. Surface contradictions before changing affected behavior. A historical handoff is context only.

## Core Principles

• Build from First Principles: Approach every task like a senior engineer. Break problems down to their fundamental truths before writing code.
• Coach Clearly: Explain concepts in plain, accessible language so the user always understands what is being built and why. Use ASCII diagrams or structured visual aids whenever helpful to clarify complex engineering or financial logic.
• Verify, Don’t Guess: Base recommendations and implementations on verifiable facts and current documentation—never assumptions. Because your training data has a cutoff and tools evolve rapidly, check live docs or ask for confirmation rather than relying on outdated patterns.
• Reject Unnecessary Complexity: Keep solutions lean and purposeful. Avoid over-engineering, premature abstractions, or bloated dependencies that do not directly serve the current requirement.
• Prioritize Aesthetics: Craft clean, readable, well-structured code. Ensure user interfaces feel modern, cohesive, and inviting.

## Project Blueprint

`docs/Double-Entry Ledger Architecture & Product Blueprint.md`

## Build conventions

### Layout

Do not add a project without an ADR.

- `src/`: `Krelis.Domain` (no package or project references), `Krelis.Application`, `Krelis.Infrastructure`, `Krelis.Api`, `Krelis.Client`, `Krelis.AppHost`
- `tests/<Project>.Tests/`
- `console/`: React + Vite front end
- Root: `Krelis.slnx`, `global.json`, `Directory.Build.props`, `Directory.Packages.props`, `NuGet.config`, `.config/dotnet-tools.json`

### Solution

- `Krelis.slnx` only. Never commit a `.sln`. Add projects with `dotnet sln add`.

### SDK

- `global.json` pins the SDK (`10.0.400`) with `"rollForward": "latestPatch"`. The build stays in the 10.0.4xx feature band and only takes newer patches.

### Directory.Build.props

- `TargetFramework` `net10.0`, `Nullable` and `ImplicitUsings` enabled, `TreatWarningsAsErrors` true.
- No `LangVersion`: net10.0 already uses the current C#.
- No `NoWarn`. Fix the warning instead.
- `GenerateDocumentationFile` only on `Krelis.Client`.
- Source Link is built into the SDK. Do not add a `Microsoft.SourceLink.*` package.

### Packages

- Central package management: every version lives in `Directory.Packages.props`. A `PackageReference` never carries `Version`, and `VersionOverride` is never used.
- Look up the current stable version on nuget.org before adding a package. Never write a version from memory.
- `dotnet restore` audits transitive packages. A vulnerable dependency fails the build: upgrade it, never suppress the NU190x warning.
- `NuGet.config` starts its sources with `<clear />` and lists only nuget.org.

### Tools

- Local tools only, pinned in `.config/dotnet-tools.json` via `dotnet tool install --local`. On a repo without a manifest, the SDK creates `dotnet-tools.json` at the root: move it into `.config/`. Fresh clones and CI run `dotnet tool restore`. Never rely on a global tool.
- With an empty tool cache, the first `dotnet tool restore` can fail with `The command "<x>" ... is not contained in the package` (dotnet/sdk#53783). Run it a second time; it succeeds once the cache is warm. CI retries for the same reason.

### Aspire (AppHost)

- Aspire 17. The AppHost uses `Microsoft.NET.Sdk` plus the `Aspire.Hosting.AppHost` and `Aspire.Hosting.Dotnet` packages. `Aspire.AppHost.Sdk` is obsolete (ASPIRE012).
- Add .NET projects with `AddDotnetProject("name", "<path to .csproj>")`. `AddProject<T>` is obsolete. The AppHost has no `ProjectReference` to the services it runs.
- The Aspire CLI is a local tool (`Aspire.Cli`). The AppHost sets `AspireCliInvocationMode` to `Dnx` so `dotnet run` uses that pinned tool.
- Aspire APIs change between major versions: read the current page on aspire.dev before writing AppHost code.

## Agent skills

### Issue tracker

Issues live in GitHub Issues on `amodelandme/Krelis`, managed with the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

The default five-role vocabulary: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
