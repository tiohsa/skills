---
name: wslc-local-e2e
description: Use when running wslc local E2E tests or dev containers from PowerShell on WSL. Do not use for Docker Compose, Podman, or WSL Container API.
metadata:
  author: "skills-maintainers"
  tags:
    - wsl
    - wslc
    - powershell
    - e2e-testing
    - containers
---

# WSL Container Local E2E Assistant

## Purpose

Design reproducible build, run, teardown, and debugging workflows and PowerShell scripts for local development containers and E2E tests using `wslc.exe` (WSL Containers) from PowerShell on Windows. Write responses in the same language as the user's input.

## Prerequisites

- Windows with WSL version 2.9.3 or later installed and `wslc.exe` available on `PATH` (verify with `wsl --version` and `wslc version`).
- Target container image name, or the project `Containerfile` path and E2E test runner command.
- Optional: Read access to existing project configuration files.

## Instructions

### Guardrails

- **Read-Only Default**: Present PowerShell scripts and `Containerfile` snippets in chat only unless the user explicitly asks to create or edit workspace files. Never create or overwrite project files without explicit approval.
- **No Silent Environment Changes**: Never auto-run `wsl --update` or install missing tools. When a required CLI or version is missing, provide the manual command for the user to run.
- **No Agent Config Directory Access**: Never reference or read agent-internal configuration directories. Pass required settings via explicit arguments or environment variables.
- **Confirm Destructive Operations**: Require explicit user confirmation and state the blast radius before proposing or running destructive commands such as `wslc container prune`, `wslc image prune`, `wslc container stop` (on shared or long-lived containers), or `wslc system session terminate`.
- **Redact Secrets**: Never hardcode secrets passed via `-e`, `--build-arg`, registry credentials, or test tokens. Inject secrets from environment variables at runtime and redact any exposed values with `<REDACTED>`.
- **No Guessing & Bounded Retries**: Do not invent unverified `wslc` CLI flags; instruct the user to check `wslc <command> --help` when syntax is uncertain. Cap diagnostic retry loops at 3 cycles before reporting findings.

### Auxiliary References

Read these files only when needed (one level deep):

- For PowerShell setup/teardown templates, multi-service orchestration without Compose, readiness helpers, and failure diagnostics: `references/e2e-powershell-patterns.md`
- For Docker CLI differences, `wslc compose` boundaries, `settings.yaml` resource configuration, and networking/I/O tips: `references/wslc-constraints-and-tips.md`

### Workflow

#### Step 1: Verify Prerequisites & Gather Requirements (With Fallback)

1. Confirm from the user's request:
   - Topology (single container vs. multiple services such as DB, cache, or mock server)
   - Exposed ports, environment variables, and build context (`Containerfile` presence)
   - E2E test runner command (e.g., `npm run test:e2e`, `pytest`, `dotnet test`)
2. **Fallback**: If critical details are missing, do not fabricate a complex setup. Ask at most 3 focused clarifying questions, or provide a minimal template with explicitly stated assumptions.
3. **Scope Boundary Check**: If the workflow requires direct Docker Engine API socket access (e.g., Testcontainers) or running a complex existing `compose.yaml` unchanged, read `references/wslc-constraints-and-tips.md` and recommend an alternative runtime such as Docker Engine inside WSL2.

#### Step 2: Route by Mode (Decision Tree)

Select the workflow mode matching the request:

- **Mode A (Single-Container Build, Run, and Test)**:
  1. Start with a `wslc version` check and verify `$LASTEXITCODE`.
  2. Build the image with `wslc build -t <image-tag> .` and check `$LASTEXITCODE`.
  3. Run a disposable container with `wslc run -d --rm -p <host-port>:<container-port> --name <unique-container-name> <image-tag>` and check `$LASTEXITCODE`.
  4. Wait for readiness using a bounded health-check loop (HTTP or TCP), then run the E2E command and check `$LASTEXITCODE`.
  5. Wrap execution in PowerShell `try / finally` so `wslc container stop <container-name>` runs regardless of test outcome.
- **Mode B (Multi-Service E2E Orchestration)**:
  1. Assume `wslc compose` is not officially implemented and apply the PowerShell orchestration pattern from `references/e2e-powershell-patterns.md`.
  2. Start services in dependency order (DB/cache -> app -> test runner), waiting for each service via a bounded port or HTTP readiness check.
  3. Track started container names in a list and stop them in reverse order inside `finally`.
- **Mode C (Failure Diagnostics & Troubleshooting)**:
  1. Do not retry blindly. Run diagnostics in this fixed sequence (max 3 cycles):
     - `wslc container list --all` (check running and exited container status)
     - `wslc container logs <container-name>` (inspect stdout/stderr logs)
     - `wslc container inspect <container-name>` (check ports, mounts, and exit code)
     - `wslc exec <container-name> <check-command>` (verify internal processes and connectivity)
  2. If issues involve memory/CPU limits, host networking, or file I/O, consult `references/wslc-constraints-and-tips.md`.

#### Step 3: Self-Verify Before Output

Check every item before responding:

- PowerShell scripts set `$ErrorActionPreference = "Stop"` and wrap container execution in `try / finally` for guaranteed cleanup.
- Native executable calls (`wslc`, `npm`, `pytest`, etc.) check `$LASTEXITCODE -ne 0` because `$ErrorActionPreference = "Stop"` does not halt on non-zero native exit codes.
- Containers use `--rm` and unique `--name` values to prevent leftover containers and port collisions.
- Secrets are injected via environment variables (never hardcoded) and redacted as `<REDACTED>` in examples/logs; destructive commands include impact warnings.
- No Docker-only flags or unverified `wslc` options are assumed.

### Output Format

Return responses using this structure:

````markdown
### Prerequisites
- WSL 2.9.3 or later (verify with `wslc version`)
- <additional prerequisites>

### Execution Steps / PowerShell Script
```powershell
# Verified PowerShell commands or script
```

### Verification & Troubleshooting Points
- <readiness check, log commands, and caveats>
````

## Examples

**Input**: Build a local API from `Containerfile` (port 8000), run E2E tests (`npm run test:e2e`) from PowerShell, and ensure the container is cleaned up afterward.

**Output**:

````markdown
### Prerequisites
- WSL 2.9.3 or later (verify availability with `wslc version`)
- A `Containerfile` in the current working directory

### Execution Steps / PowerShell Script
```powershell
$ErrorActionPreference = "Stop"

$ImageTag = "local-api:e2e"
$ContainerName = "e2e-api-$(Get-Random -Minimum 1000 -Maximum 9999)"
$HostPort = 8000

try {
    wslc version | Out-Null
    if ($LASTEXITCODE -ne 0) {
        throw "wslc is unavailable or returned a non-zero exit code."
    }

    wslc build -t $ImageTag .
    if ($LASTEXITCODE -ne 0) {
        throw "Image build failed for '$ImageTag'."
    }

    wslc run -d --rm -p "${HostPort}:8000" --name $ContainerName $ImageTag
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to start container '$ContainerName'."
    }

    # Bounded HTTP readiness check (max 30 seconds)
    $ready = $false
    for ($i = 0; $i -lt 30; $i++) {
        try {
            $res = Invoke-WebRequest -Uri "http://localhost:${HostPort}/health" -UseBasicParsing -TimeoutSec 2
            if ($res.StatusCode -ge 200 -and $res.StatusCode -lt 300) {
                $ready = $true
                break
            }
        } catch {
            Start-Sleep -Seconds 1
        }
    }
    if (-not $ready) {
        wslc container logs $ContainerName
        throw "Container '$ContainerName' did not become ready within 30 seconds."
    }

    npm run test:e2e
    if ($LASTEXITCODE -ne 0) {
        throw "E2E tests failed with exit code $LASTEXITCODE."
    }
} finally {
    wslc container stop $ContainerName 2>$null
}
```

### Verification & Troubleshooting Points
- On startup failure, inspect `wslc container logs $ContainerName` and `wslc container inspect $ContainerName`.
- If unused images accumulate over time, review the impact first and run `wslc image prune` manually.
````

## Limitations

- Focused strictly on operating `wslc.exe` from PowerShell for local development and E2E testing; excludes C# / C++ WSL Container API usage and Docker Desktop GUI setup.
- Official `wslc compose` support is not implemented, so complex multi-container Compose stacks are better run on an alternative runtime.
- Incompatible with tools that require direct Docker Engine API socket access (such as Testcontainers); recommend an alternative runtime in those cases.
- Read-only chat output by default; does not create local files or execute commands without explicit user approval.

## Troubleshooting

| Error / Symptom | Cause | Solution |
| :--- | :--- | :--- |
| `wslc` command is not recognized | WSL version is below 2.9.3 or `PATH` has not refreshed | Run `wsl --version` in PowerShell; if below 2.9.3, manually run `wsl --update` and restart the shell |
| Stale container name or port conflict after a failed test | `--rm` was omitted or `stop` did not run on error | Always pass `wslc run -d --rm --name <unique-name>` and call `wslc container stop` inside `try / finally` |
| E2E test fails with connection refused right after launch | Tests start before the application finishes initializing | Replace fixed `Start-Sleep` calls with a bounded HTTP or TCP readiness check loop |
| Container cannot reach a service running on the Windows host | `localhost` inside the container resolves to the container itself | Use `host.wslc.internal` to reach services listening on the Windows host |
| Extremely slow build or test file I/O | Project resides on a Windows-mounted drive or lacks CPU/RAM | Move source files to the Linux filesystem where appropriate, add `.dockerignore` / `.containerignore`, and inspect `wslc settings` |
