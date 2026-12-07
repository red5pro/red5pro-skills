---
name: red5-start-server
description: Resolve the latest Red5 Docker release tag, pull the image, and start a running Red5 server container. Use this when asked to start Red5 from Docker or run the newest Red5 server container. Self-hosted / local only: not for starting, stopping or restarting a Red5 Cloud deployment.
metadata:
  author: red5
  version: "0.1.0"
  source: Docker Hub red5pro/server image tags (resolved live by the bundled script)
---

# red5-start-server

Start a Red5 server container from the latest Docker Hub release.

## Prerequisites

- Docker must be installed and running.
- Python 3 must be available in PATH.
- The current user must be able to run Docker commands.

## Guardrails

1. **Self-hosted only, not Red5 Cloud.** This skill starts a container on the user's own machine. Red5 Cloud users cannot reach their Cloud instances to start or stop them (Red5 Cloud platform limit as of December 2026, stated by Red5; not on red5.net/docs, so check with Red5 if unsure whether it still holds). If the user is on Red5 Cloud and wants to start, stop or restart their Cloud server, say that this is not something the skill (or they) can do on Cloud, and do not run the script as a substitute. Running a local container for development is still fine if that is what they actually want, but say clearly that it is separate from their Cloud deployment.
2. **Ask if it is unclear.** "Start my Red5 server" can mean a Cloud deployment. If the user has not said whether they are self-hosted or on Red5 Cloud, ask before running anything.
3. **Source of truth.** The image tag is whatever Docker Hub reports for `red5pro/server` at run time; do not state a "latest version" from memory. The script replaces any existing container named `red5-server` (or `CONTAINER_NAME`), so warn before running if one may be in use.

## Workflow

1. Resolve the newest release tag from Docker Hub for `red5pro/server`.
2. Pull the image for that resolved tag.
3. Replace any existing `red5-server` container.
4. Start a detached container with default Red5 ports exposed.
5. Report the chosen image tag and running container status.

Run:

```bash
bash <skill-dir>/scripts/start-red5-server.sh
```

`<skill-dir>` is the folder this `SKILL.md` was loaded from, wherever the skill is installed (for example `~/.claude/skills/red5-start-server`, `~/.agents/skills/red5-start-server` or `.claude/skills/red5-start-server` in a project). The script does not depend on the current directory, so it can be run from anywhere. Use the full path if you are unsure.

## Optional environment overrides

- `IMAGE_REPO` (default `red5pro/server`)
- `CONTAINER_NAME` (default `red5-server`)
- `HOST_HTTP_PORT` (default `5080`)
- `HOST_RTMP_PORT` (default `1935`)

Example:

```bash
IMAGE_REPO=red5pro/server CONTAINER_NAME=my-red5 HOST_HTTP_PORT=15080 HOST_RTMP_PORT=11935 \
  bash <skill-dir>/scripts/start-red5-server.sh
```
