---
name: red5-cloud-pubnub
description: >-
  Activate when the user wants to set up or use Red5 Cloud's built-in PubNub
  integration for chat, presence, signaling, or image/file sharing alongside
  live video — copy-pasteable send/receive code for HTML5 (Conference SDK),
  iOS, and Android.
metadata:
  author: red5
  version: "0.2.0"
  source: red5pro skill references (Red5 side, docs-derived)
---

# Red5 Cloud + PubNub

Helps a user set up Red5 Cloud's built-in PubNub integration — chat/messaging, presence, and image/file sharing alongside live video — with real, copy-pasteable code for HTML5, iOS, and Android.

## When to Use

- The user wants to add chat, presence, or image/file sharing to a Red5 Cloud video app using the built-in PubNub integration.
- The user asks for working PubNub send/receive code for HTML5, iOS, or Android.

## Workflow

1. For chat/messaging and image/file-sharing **code**, use [examples/](examples/) — real, copy-pasteable examples for HTML5, iOS, and Android, each labeled with how it was verified (some corrected against actual SDK source, not just published docs — see [examples/README.md](examples/README.md)).
2. For other Red5 Cloud **implementation** detail (video/audio SDK code, authentication setup, PubNub key retrieval), route to the main `red5pro` skill instead of duplicating it here:
   - Client SDKs (Web/Android/iOS/Conference): [../red5pro/references/sdks/README.md](../red5pro/references/sdks/README.md)
   - Red5 Cloud + PubNub integration guide: [https://www.red5.net/docs/red5-cloud/users-guide/red5-pubnub-integration/](https://www.red5.net/docs/red5-cloud/users-guide/red5-pubnub-integration/) — fetch via `curl` through the Bash tool, not a WebFetch-style tool (see the `red5pro` skill's Documentation Lookup section for why). Note: as of this writing, that page predates the messaging/file-sharing sections covered by [examples/](examples/) — prefer examples/ for those two topics.
   - Authentication / Digest Token / token generation: [../red5pro/references/authentication/README.md](../red5pro/references/authentication/README.md), [../red5pro/references/sdks/backend-sdk.md](../red5pro/references/sdks/backend-sdk.md)
   - Red5 Cloud overview (regions, node groups, architecture): [../red5pro/references/cloud/README.md](../red5pro/references/cloud/README.md)


## Guardrails

1. **Red5-side claims** in this skill must trace back to the `red5pro` skill's docs-derived references — same source-of-truth discipline as that skill, no inventing Red5 Cloud API details here either.
2. Don't duplicate Red5 Cloud implementation detail already covered by the `red5pro` skill — link to it instead, so the two skills don't drift out of sync with each other.