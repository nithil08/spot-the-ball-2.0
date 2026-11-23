---
name: feedback-invisible-definition
description: "What \"invisible\" means in this project when referring to the ball or any object"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: d64ac510-84fa-494a-9904-c6dfe8b2dca3
---

When the user says "invisible" (ball or any object), it does NOT mean removing it from the render pipeline entirely. It means: **reduce the size/texture so small that it cannot be seen with the naked eye** — same approach as the `ball_tiny` asset bundle concept but pushed further until it is genuinely imperceptible.

**Why:** The simulator cannot truly remove objects mid-render; the workaround is a near-zero-size asset swap. The user confirmed this is the intended meaning.

**How to apply:** When generating "hidden ball" clips, use an asset bundle where the ball texture/model is scaled to be effectively invisible (sub-pixel or near sub-pixel). Do not describe this as "ball removed" — it is "ball minimised to invisible".
