# PowerShell E2E Lifecycle Patterns for wslc.exe

## Table of Contents

1. [Single-Container E2E Template](#1-single-container-e2e-template)
2. [Multi-Service E2E Orchestration (Without Compose)](#2-multi-service-e2e-orchestration-without-compose)
3. [Readiness & Health Check Helpers](#3-readiness--health-check-helpers)
4. [Failure Diagnostics Sequence](#4-failure-diagnostics-sequence)
5. [Safe Cleanup & Resource Reclamation](#5-safe-cleanup--resource-reclamation)

---

## 1. Single-Container E2E Template

Basic pattern for starting a clean container per test run and guaranteeing stop/removal on success, failure, or interruption.

```powershell
$ErrorActionPreference = "Stop"

$ImageTag = "myapp:e2e"
$RunId = [guid]::NewGuid().ToString("N").Substring(0, 8)
$ContainerName = "myapp-e2e-$RunId"
$HostPort = 8080
$started = $false

try {
    wslc version | Out-Null
    if ($LASTEXITCODE -ne 0) {
        throw "wslc is unavailable or returned a non-zero exit code."
    }

    wslc build -t $ImageTag .
    if ($LASTEXITCODE -ne 0) {
        throw "Image build failed for '$ImageTag'."
    }

    wslc run -d --rm -p "${HostPort}:8080" -e "APP_ENV=test" --name $ContainerName $ImageTag
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to start container '$ContainerName'."
    }
    $started = $true

    # Add readiness check and test execution here (e.g., Wait-HttpReady, npm run test:e2e, pytest)
    # Check $LASTEXITCODE -ne 0 after native test runner invocations.
} finally {
    if ($started) {
        $prevEap = $ErrorActionPreference
        $ErrorActionPreference = "Continue"
        try {
            wslc container stop $ContainerName 2>$null | Out-Null
        } finally {
            $ErrorActionPreference = $prevEap
        }
    }
}
```

### Design Notes

- Always include `--rm` so the container is removed automatically when stopped.
- Append a short GUID suffix (`[guid]::NewGuid().ToString("N").Substring(0, 8)`) to `--name` to avoid collisions with parallel runs or stale containers.
- Check host port availability before launch (for example, `Get-NetTCPConnection -LocalPort $HostPort -State Listen -ErrorAction SilentlyContinue`) to catch port conflicts early.
- Guard teardown with `$started` and wrap `wslc container stop ... 2>$null` with `$ErrorActionPreference = "Continue"` inside `try / finally` so PowerShell 5.1 and strict PowerShell 7.3+ never abort cleanup on native stderr.
- Never hardcode secrets passed with `-e`; inject them from runtime environment variables (for example, `-e "API_KEY=$env:TEST_API_KEY"`) and redact exposed values as `<REDACTED>` in logs or output.

---

## 2. Multi-Service E2E Orchestration (Without Compose)

Use this PowerShell pattern when `wslc compose` is not officially implemented and E2E tests need dependencies such as a database, cache, or mock server alongside the application.

```powershell
$ErrorActionPreference = "Stop"

$StartedContainers = [System.Collections.Generic.List[string]]::new()

function Start-ManagedContainer {
    param(
        [Parameter(Mandatory)] [string]$Name,
        [Parameter(Mandatory)] [string[]]$RunArgs
    )
    $allArgs = @("run", "-d", "--rm", "--name", $Name) + $RunArgs
    & wslc @allArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to start container: $Name"
    }
    $StartedContainers.Add($Name)
}

function Wait-TcpPort {
    param(
        [string]$TargetHost = "localhost",
        [Parameter(Mandatory)] [int]$Port,
        [int]$TimeoutSeconds = 30
    )
    $deadline = [datetime]::UtcNow.AddSeconds($TimeoutSeconds)
    while ([datetime]::UtcNow -lt $deadline) {
        $client = [System.Net.Sockets.TcpClient]::new()
        try {
            $remainingMs = [int][Math]::Max(1, ($deadline - [datetime]::UtcNow).TotalMilliseconds)
            $attemptMs = [Math]::Min(2000, $remainingMs)
            $connectTask = $client.ConnectAsync($TargetHost, $Port)
            if ($connectTask.Wait($attemptMs) -and $client.Connected) {
                return
            }
        } catch {
            # Retry until deadline expires
        } finally {
            $client.Dispose()
        }
        Start-Sleep -Seconds 1
    }
    throw "Port ${TargetHost}:${Port} did not open within ${TimeoutSeconds}s."
}

try {
    wslc version | Out-Null
    if ($LASTEXITCODE -ne 0) {
        throw "wslc is unavailable or returned a non-zero exit code."
    }

    $runId = [guid]::NewGuid().ToString("N").Substring(0, 8)

    # 1. Start dependency services first (e.g., Redis / DB)
    $redisName = "e2e-redis-$runId"
    Start-ManagedContainer -Name $redisName -RunArgs @("-p", "6379:6379", "redis:7-alpine")
    Wait-TcpPort -Port 6379 -TimeoutSeconds 20

    # 2. Build and start the target application (use host.wslc.internal to reach host-exposed ports)
    wslc build -t "app:e2e" .
    if ($LASTEXITCODE -ne 0) {
        throw "Image build failed for 'app:e2e'."
    }

    $appName = "e2e-app-$runId"
    Start-ManagedContainer -Name $appName -RunArgs @(
        "-p", "8000:8000",
        "-e", "REDIS_HOST=host.wslc.internal",
        "-e", "REDIS_PORT=6379",
        "app:e2e"
    )
    Wait-TcpPort -Port 8000 -TimeoutSeconds 30

    # 3. Run E2E tests
    npm run test:e2e
    if ($LASTEXITCODE -ne 0) {
        throw "E2E tests failed with exit code $LASTEXITCODE."
    }
} catch {
    Write-Warning "E2E run failed. Dumping container logs (redact secrets/PII with <REDACTED> before sharing)..."
    $prevEap = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        foreach ($name in $StartedContainers) {
            Write-Host "=== Logs: $name ==="
            wslc container logs $name 2>&1 | Select-Object -Last 50
        }
    } finally {
        $ErrorActionPreference = $prevEap
    }
    throw
} finally {
    # Stop containers in reverse startup order; isolate stderr so dependency containers are never orphaned
    $prevEap = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        for ($i = $StartedContainers.Count - 1; $i -ge 0; $i--) {
            wslc container stop $StartedContainers[$i] 2>$null | Out-Null
        }
    } finally {
        $ErrorActionPreference = $prevEap
    }
}
```

### Design Notes

- **Host port conflicts**: Verify required host ports (e.g., `6379`, `8000`) are free before calling `wslc run -p`.
- **Avoid exposing unauthenticated services on `0.0.0.0`**: Do not bind unauthenticated E2E containers (such as `redis:7-alpine`) on `0.0.0.0` on shared or untrusted networks. Check `wslc run --help` for host-IP binding syntax (e.g., `127.0.0.1:6379:6379`) when supported, or enable authentication via environment variables.
- **Windows Firewall**: If the application container cannot reach host-exposed services via `host.wslc.internal`, check Windows Firewall rules for the target port.
- **Log redaction**: Always redact tokens, credentials, and PII with `<REDACTED>` before pasting or summarizing dumped container logs.

---

## 3. Readiness & Health Check Helpers

When verifying an HTTP endpoint, check for a `2xx` status code instead of relying on TCP reachability alone.

```powershell
function Wait-HttpReady {
    param(
        [Parameter(Mandatory)] [string]$Url,
        [int]$TimeoutSeconds = 30
    )
    # -UseBasicParsing is included for PowerShell 5.1 compatibility
    $deadline = [datetime]::UtcNow.AddSeconds($TimeoutSeconds)
    while ([datetime]::UtcNow -lt $deadline) {
        try {
            $res = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2
            if ($res.StatusCode -ge 200 -and $res.StatusCode -lt 300) {
                return
            }
        } catch {
            # Retry until deadline expires
        }
        Start-Sleep -Seconds 1
    }
    throw "Endpoint $Url did not return 2xx within ${TimeoutSeconds}s."
}
```

---

## 4. Failure Diagnostics Sequence

When an E2E test fails, diagnose in the following fixed order (stop after at most 3 cycles and summarize findings):

```powershell
# 1. Inspect running and exited containers
wslc container list --all

# 2. Check stdout/stderr logs (redact secrets, tokens, or PII with <REDACTED> before sharing)
wslc container logs <container-name>

# 3. Inspect configuration, port mappings, and exit code
wslc container inspect <container-name>

# 4. Run checks inside a running container
wslc exec <container-name> uname -a
wslc exec <container-name> cat /etc/os-release
```

---

## 5. Safe Cleanup & Resource Reclamation

### Read-Only Resource Inspection

```powershell
# Take a single resource-usage snapshot (read-only, non-streaming)
wslc stats
```

### Destructive Prune Commands

Repeated local E2E runs accumulate stopped containers, build cache, and unused images. The prune commands below are destructive; state their scope and ask the user to confirm before running them manually.

```powershell
# Remove all stopped containers (destructive)
wslc container prune

# Remove unused images (destructive)
wslc image prune
```
