# Blender MCP: give a model hands, then compare models

**Status: beta.** The Claude Code and OpenCode paths and prompt A were each run once on
Linux (MCP for Blender 2.2.7, Blender 5.2). Codex, Antigravity, macOS and Windows are
written from the tool's own documentation and not yet checked. If a step doesn't match what you see,
open an issue with the exact text on your screen.

You will connect an AI model to Blender so it can build 3D scenes for you. Then you
will give the *same prompt* to *different models* and compare what each one builds.

Time: about 20 minutes to set up, 10 minutes per model after that.

## What MCP is

A language model can only produce text. **MCP** (Model Context Protocol) is the
standard plug that lets a model use a program. Three pieces are involved:

```
 you ──► AI client ──► MCP server ──► Blender add-on ──► Blender
         (Claude Code,   (a small       (listens on
          Antigravity,    program on     localhost:9876)
          OpenCode…)      your laptop)
```

- The **client** is the app you chat in. It holds the model.
- The **MCP server** offers the model a short list of **tools**. Each tool has a name,
  a description, and inputs.
- The model reads that list and decides when to **call** a tool. The result comes back
  as text or an image, and the model decides what to do next.

That loop is all of MCP: *list tools → call a tool → read the result → repeat.*
Every MCP server you meet later works the same way. Only the tools change.

## What you need

- A laptop with [Blender](https://www.blender.org/download/) installed (3.0 or newer).
- An AI client that supports MCP. Claude Code, Antigravity, OpenCode and Codex all do.
- A terminal.

## 1. Install uv

`uv` is a tool that downloads and runs Python programs. The MCP server is one.

macOS or Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Windows (PowerShell):

```powershell
winget install --id=astral-sh.uv -e
```

Close the terminal and open a new one.

**You know this worked when** `uvx --version` prints a version number.

## 2. Install the Blender add-on

The add-on is the half that lives inside Blender.

```bash
uvx mcp-for-blender install-addon
```

It prints the folder it copied the add-on into. Now open Blender:

1. **Edit → Preferences → Add-ons**.
2. Search for `MCP for Blender` and tick the checkbox.
3. Close Preferences. Hover over the 3D viewport and press `N`.
4. Open the **MCP for Blender** tab in the sidebar. If it shows a **Start MCP Server**
   button, click it.

Leave every asset checkbox (Poly Haven, Sketchfab, and the rest) **off**. The
experiment below uses only shapes the model builds itself.

**You know this worked when** the sidebar tab says the server is running on port 9876.

## 3. Connect your AI client

This step tells your client how to start the MCP server. Pick your client.

**Claude Code**

```bash
claude mcp add blender -e BLENDER_MCP_SAFE_MODE=1 -e DISABLE_TELEMETRY=true -- uvx mcp-for-blender
```

**Codex**

```bash
codex mcp add blender --env BLENDER_MCP_SAFE_MODE=1 --env DISABLE_TELEMETRY=true -- uvx mcp-for-blender
```

**Antigravity** — open the MCP server settings, choose to edit the raw config, and add:

```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": ["mcp-for-blender"],
      "env": { "BLENDER_MCP_SAFE_MODE": "1", "DISABLE_TELEMETRY": "true" }
    }
  }
}
```

**OpenCode** — run this in the folder you start OpenCode from:

```bash
opencode mcp add blender --env BLENDER_MCP_SAFE_MODE=1 --env DISABLE_TELEMETRY=true -- uvx mcp-for-blender
```

The two settings are deliberate:

- `BLENDER_MCP_SAFE_MODE=1` checks each script before it runs and blocks ones that
  touch your files, the network, or other programs. Modeling still works.
- `DISABLE_TELEMETRY=true` stops the server reporting usage back to its author.

Quit your client completely and reopen it. Do **not** run `uvx mcp-for-blender` in a
terminal yourself; the client starts it.

**You know this worked when** your client lists a `blender` server. In Claude Code,
type `/mcp`.

## 4. Watch one tool call

Before building anything, watch the loop happen. With Blender open, ask:

> What tools does the blender server give you? List them, then use one to tell me
> what is in my scene.

The model should list about nine tools and then call `get_scene_info`. Your client
shows the call and asks your permission. Read what it shows you before approving:

| Tool | What it does |
|---|---|
| `get_scene_info` | Reads the scene: objects, positions, materials |
| `execute_blender_code` | Runs Python inside Blender. This is how it builds things |
| `look` | Takes a picture of the viewport so the model can see its work |

**You know this worked when** the model tells you about the Cube, Camera and Light in
Blender's default scene. It can only know that by calling a tool.

If the first call fails, ask once more. The first one sometimes doesn't connect.

## 5. The experiment: one prompt, several models

The question: given the same words and the same tools, how differently do models build?

Rules, so the results are comparable:

1. Start each run with **File → New → General** in Blender and a **new chat** in your client.
2. Paste the prompt **exactly**. No edits between models.
3. **One shot.** No follow-up messages. If it asks a question, reply only `Your call.`
4. When it stops, press `F12` to render. Save the image (**Image → Save As**) and the
   file (**File → Save As**), both named for the model: `poses-sonnet.png`, `poses-sonnet.blend`.
5. Fill in a row of the table below.

Run at least **three** models. Include one small or local model if you can; the
contrast is the point. Change models with `/model` in Claude Code, `/models` in OpenCode,
or the model menu in Antigravity. A local model must support tool calling or it cannot use
MCP at all. That is a result worth recording too.

### Prompts

Pick one and use it for every model.

**A. Character pose sheet**

```
Using only Blender primitives and Python, with no downloaded or generated assets,
build a low-poly robot game character about 2 m tall: head, torso, two arms, two
legs, each a separate object, in three flat colors. Make four copies in a row along
the X axis, 3 m apart, in these poses from left to right: idle, running, jumping,
waving. Add a ground plane, one sun light, and a camera that frames all four from
the front. Look at your result once and fix anything broken, then stop.
```

**B. Vehicle in three states**

```
Using only Blender primitives and Python, with no downloaded or generated assets,
build a low-poly pickup truck about 5 m long: body, cab, bed, four wheels, two
headlights, each a separate object. Make three copies in a row along the X axis,
7 m apart, in these states from left to right: new, loaded with crates, wrecked
with one wheel off and the hood open. Add a ground plane, one sun light, and a
camera that frames all three from a front three-quarter view. Look at your result
once and fix anything broken, then stop.
```

**C. Handheld console, exploded**

```
Using only Blender primitives and Python, with no downloaded or generated assets,
build a clamshell handheld game console about 0.15 m wide: base with a d-pad and
four face buttons, hinge, lid with a screen. Make three copies in a row along the
X axis, 0.3 m apart, in these states from left to right: closed, open at 120
degrees, exploded view with every part separated vertically. Add a ground plane,
one sun light, and a camera that frames all three from a front three-quarter view.
Look at your result once and fix anything broken, then stop.
```

### Record what happened

| Model | Finished? | Minutes | Tool calls | Poses or states right (of 3 or 4) | What surprised you |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| | | | | | |

Things to look for:

- Did it call `look` and actually fix something, or build blind?
- Did it write one long script or many small ones?
- Are the poses different from each other, or four identical robots?
- Is anything floating, sunk into the ground, or outside the camera frame?
- When a script failed, what did the model do with the error?

Put the renders side by side on your `projects/` card or bring them to class.

## If something goes wrong

| You see | Do this |
|---|---|
| `spawn uvx ENOENT`, or the server never appears | Your client can't find `uvx`. Run `which uvx` (Windows: `where uvx`) and use that full path as the command |
| "Could not connect to Blender" | Blender must be open with the server started (step 2). Then ask again |
| Timeouts | Normal on big scripts. Start that model's run over; note it in your table |
| The blender server asks to collect your prompts and screenshots | Say no. It is a one-time opt-in and the tools work without it |
| A script is blocked | Safe mode did its job. The model gets the reason and should try another way |
| Blender did something strange | **Ctrl+Z**, or File → New. Never run this on a file you care about without saving first |

## What to keep in mind

`execute_blender_code` runs whatever Python the model writes, on your laptop, as you.
Safe mode narrows that, and your client asks before each call. Read what you approve.
This is the trade every MCP server makes: more useful tools mean more trust. Asking
"what can this tool do if the model is wrong?" is the habit to build.

## Where this came from

[MCP for Blender](https://github.com/ahujasid/blender-mcp) by Siddharth Ahuja, a
third-party project not made by Blender. The protocol itself is documented at
[modelcontextprotocol.io](https://modelcontextprotocol.io).
