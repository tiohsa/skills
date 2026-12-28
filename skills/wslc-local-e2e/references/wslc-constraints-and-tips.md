# wslc Constraints, Docker Differences & Optimization Tips

## Table of Contents

1. [Docker CLI Differences](#1-docker-cli-differences)
2. [When Not to Use wslc (Tool Boundaries)](#2-when-not-to-use-wslc-tool-boundaries)
3. [Resource Configuration (`settings.yaml`)](#3-resource-configuration-settingsyaml)
4. [Networking & Filesystem Behavior](#4-networking--filesystem-behavior)

---

## 1. Docker CLI Differences

`wslc.exe` provides a Docker-like CLI, but keep these differences in mind during local E2E workflows:

| Item | Docker CLI | `wslc.exe` Behavior |
| :--- | :--- | :--- |
| File copy | `docker cp` | Use `wslc container cp` rather than a top-level `cp` command |
| Resource stats | `docker stats` (continuous stream) | `wslc stats` outputs a single snapshot |
| Container list | `docker ps -a` | `wslc container list --all` (or `wslc container ps`) |
| Image list | `docker images` | `wslc image list` (or `wslc image ls`) |
| Compose | `docker compose up` | Official `wslc compose` is not implemented; orchestrate start/stop in PowerShell |
| Unverified flags | Do not guess | Verify local version syntax with `wslc --help` and `wslc <command> --help` |

---

## 2. When Not to Use wslc (Tool Boundaries)

Avoid forcing workarounds in `wslc` when the task hits these boundaries; recommend an appropriate alternative instead:

- **Docker Engine API socket required**: Tools such as Testcontainers or Docker SDKs that depend on a Docker socket should run against Docker Engine inside a WSL2 Linux distribution (`systemd=true`).
- **Complex existing `compose.yaml` files**: Stacks with many services, custom networks, or complex volume definitions are better served by Docker Engine or Podman Desktop.
- **Programmatic embedding in Windows apps**: Applications controlling containers from code instead of the CLI should use the `Microsoft.WSL.Containers` NuGet package (WSL Container API) documentation or a dedicated skill.

---

## 3. Resource Configuration (`settings.yaml`)

- CPU cores, memory limits, and storage location for `wslc` are managed via the per-user `settings.yaml` file rather than `.wslconfig`.
- Open the configuration file with:

```powershell
wslc settings
```

- Applying configuration changes may require restarting the `wslc` session. Because `wslc system session terminate` stops all running `wslc` containers, always warn the user and obtain explicit confirmation before proposing or executing it.

---

## 4. Networking & Filesystem Behavior

- **Connecting to the Windows host**: Inside a container, `localhost` refers to the container itself. Use `host.wslc.internal` to reach mock servers or services listening on the Windows host.
- **Published ports**: Expose container ports with `-p <host-port>:<container-port>` and connect from PowerShell using `http://localhost:<host-port>`.
- **File I/O and development workflow**:
  - **`wslc build` context**: Linux/WSL filesystem friendly; keep build source files on the Linux/WSL filesystem where practical to avoid cross-OS I/O bottlenecks, and exclude unnecessary files with `.dockerignore` / `.containerignore`.
  - **`-v` bind mounts**: Containers run inside a separate `wslc` session VM; pass Windows paths (mapped via `virtiofs`), watch for path formatting differences and CRLF/LF line-ending issues in shell scripts, and confirm exact syntax with `wslc run --help`.
