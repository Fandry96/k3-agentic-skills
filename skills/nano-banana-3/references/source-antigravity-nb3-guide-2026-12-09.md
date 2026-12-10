<!-- Verbatim export of Google Doc "Antigravity Nano Banana 3 Guide" (ID: 1PCIPW8Kvy5OT66WUIHAOwsAPml78BsZHHswrGH7Qjss) exported via `gdocs readonly export --format md` on 2026-12-09. Inline data:image/* base64 payloads replaced with <BASE64_IMG> for repo size hygiene; prose is untouched. -->

# **Master Skill File and Operational Playbook for Nano Banana 3 in Google Antigravity**

To run **Nano Banana 3** (gemini-nano-banana-3) reliably inside **Google Antigravity**, you need a modular Agent Skill bundle—not a monolithic prompt—that couples Antigravity's progressive-disclosure skill architecture with a dual-path execution strategy  
1  
. Google rolled out Nano Banana 3 across the Gemini API, AI Studio, Gemini App, Google Flow, and Google Antigravity on December 8, 2026, introducing native RGBA alpha transparency, 3-to-6-layer raster decomposition, editable layered SVGs, binary hard masks, and upscaling up to 8K  
2  
. Inside Antigravity, personal Google Accounts can invoke Nano Banana 3 natively through the built-in image-generator subagent (generate\_image), which Reddit testers report keeps image-generation reasoning isolated from your main chat context  
2  
.  
Launch-week community testing across Reddit (r/google\_antigravity, r/GeminiAI) and the Google AI Developers Forum exposed operational gaps that quickly derail naive workflows. Antigravity users report tight independent image-generation rate limits—ranging from fewer than two requests to 4–5 images before triggering a 5-hour cooldown, even on Google AI Pro plans—alongside recurring 1:1 square aspect-ratio constraints and blind retry loops where parent coding agents cannot visually inspect returned images  
10  
. At the model level, early developer and Reddit tests have flagged a reproducible softness regression in 8K direct upsampling, waxy "over-polished" skin when prompted with legacy photography tags, and strict HTTP 400 validation rejections on invalid parameter combinations  
16  
.  
This playbook delivers a ready-to-install master SKILL.md manifest and companion Python API bridge engineered to resolve those failure modes on the first attempt. It catalogs every relevant Antigravity slash command, CLI flag, and gemini-nano-banana-3 API parameter with linked references, codifies Google's and the community's highest-precision prompting formulas, and translates empirical Reddit fixes into enforceable agent rules  
5  
.

### **Architecture and Installation of the Master Skill Bundle**

In May 2026, Google Antigravity deprecated legacy single-file Workflows—which imposed a 12,000-character limit and injected the entire file into every prompt—in favor of the open **Agent Skills Standard** (agentskills.io)  
1  
. An Antigravity skill is a directory bundle centered on a required SKILL.md file  
23  
. At session startup, Antigravity uses **progressive disclosure**: the agent indexes only each skill's YAML name and description metadata, pulling the full instruction body and optional subdirectories (scripts/, references/, examples/) into context only when your prompt semantically matches or when you invoke /nano-banana-3 directly  
1  
.  
Separating instructions (SKILL.md) from executable API scripts (scripts/) and static reference sheets (references/) mirrors sound software engineering and directly counters "agent wandering"—a common failure mode noted on r/AISEOInsider where fast coding models over-plan without shipping deliverables  
20  
. Store the nano-banana-3 folder directly inside a discovered skills/ root without an extra nested parent folder, as extra nesting hides the manifest from automatic discovery  
25  
.

| Bundle Component | Relative Path | Purpose and Progressive-Loading Role |
| :---- | :---- | :---- |
| **Skill Manifest (Required)** | nano-banana-3/SKILL.md | YAML trigger metadata (name, description), dual-path routing logic, prompt formulas, realism guardrails, and strict "Do Not" constraints 20 . |
| **API Execution Script** | nano-banana-3/scripts/nb3\_generate.py | Calls gemini-nano-banana-3 on v1beta/interactions for custom aspect ratios, 2K/4K tiers, transparent RGBA, 3–6 layer splits, hard masks, and layered SVGs 5 . |
| **Prompt & Error Reference** | nano-banana-3/references/api-and-prompts.md | Holds static resolution grids, HTTP 400 validation rules, and brand HEX palettes on demand so SKILL.md remains concise 1 . |
| **Mask Helper (Optional)** | nano-banana-3/scripts/make\_mask.py | Generates lossless binary PNG masks matching base EXIF dimensions so hard-mask edits never trigger HTTP 400 rejections 17 . |

Selecting the proper directory path guarantees consistent discovery across the Antigravity App, Antigravity IDE, and Antigravity CLI (agy)  
25  
.

| Scope | Directory Path | Surfaces Supported & Precedence |
| :---- | :---- | :---- |
| **Workspace (Project)** | \<workspace\>/.agents/skills/nano-banana-3/SKILL.md | Antigravity App, CLI, IDE, and remote GitHub conversations; supersedes legacy .agent/skills/ (kept for backward compatibility) 1 . |
| **Global (App & CLI Shared)** | \~/.gemini/config/skills/nano-banana-3/SKILL.md | Recommended personal global path; read automatically by both the Antigravity App and the Antigravity CLI 1 . |
| **Global (CLI-Only)** | \~/.gemini/antigravity-cli/skills/nano-banana-3/SKILL.md | Read only by Antigravity CLI (alongside \~/.gemini/skills/); overrides same-named skills in other paths within CLI, but is ignored by the App 25 . |
| **SDK Programmatic** | LocalAgentConfig(skills\_paths=\["./skills"\]) | Loaded dynamically by the google-antigravity Python SDK; filterable per child agent via SubagentConfig.skills\_config 7 . |

After creating or updating the bundle, verify registration in the Antigravity App or IDE under **Customizations \> Installed \> Skills & Rules**, or reload immediately inside an active CLI session with /skills reload  
25  
. Whenever a legacy workflow and a skill share the same name, the skill takes precedence  
1  
.  
![][image1]  
This dual-path architecture resolves the core practical friction reported by Antigravity builders. The built-in image-generator subagent excels for rapid, one-off workspace visuals—generating a transparent app icon, empty-state graphic, or quick UI concept mockup and saving it directly into your project directory  
2  
. However, running multi-asset pipelines exclusively through generate\_image rapidly exhausts Antigravity's independent image quota and lacks direct parameter flags for non-square aspect ratios, thinking\_level, image\_size, binary masks, raster layers, or layered SVGs  
5  
. Pairing SKILL.md with an executable scripts/nb3\_generate.py bridge lets the agent keep zero-setup tasks native while escalating complex production assets to the v1beta/interactions API—preserving both subscription quota and parameter-level control  
5  
.

### **Complete Copy-Paste Master SKILL.md File**

Save the following file to .agents/skills/nano-banana-3/SKILL.md (workspace scope) or \~/.gemini/config/skills/nano-banana-3/SKILL.md (shared global scope)  
1  
. Its YAML frontmatter satisfies Antigravity's manifest rules: a lowercase, hyphenated name matching its parent folder and a keyword-dense, third-person description engineered for accurate progressive-disclosure matching  
20  
.

### **name: nano-banana-3 description: Generates, edits, segments, and decomposes production visual assets using Google Nano Banana 3 (gemini-nano-banana-3) via Antigravity's native image-generator subagent or the v1beta Interactions API script. Use when creating transparent PNG icons, UI mockups, brand visuals with exact HEX colors and named fonts, 3-to-6 raster layer splits, editable layered SVGs, binary mask edits, or multi-reference product and character assets.**

## **Nano Banana 3 Master Production Skill**

### **Goal**

Produce accurate, brand-consistent, production-ready images on the first attempt using Nano Banana 3 (gemini-nano-banana-3) while preventing quota exhaustion, aspect-ratio lockouts, waxy photorealism artifacts, 8K softness regressions, and HTTP 400 API failures.

### **Step 1: Pre-Flight Routing Decision**

Before generating any image, classify the request and select exactly ONE execution path:

1. **Path A — Built-In** generate\_image **Subagent (Zero Setup)**  
   * Use ONLY for quick 1–2 off workspace visuals (simple app icons, empty-state illustrations, quick UI mockups, or 1:1 concept drafts) when no paid GEMINI\_API\_KEY is configured.  
   * WARNING: Antigravity's native image quota is tightly rate-limited (often 2–5 images per 5-hour window) and commonly defaults to 1:1 square outputs. Never run batch asset loops through generate\_image.  
2. **Path B — Bundled API Script (**scripts/nb3\_generate.py**) via** v1beta/interactions  
   * Use whenever GEMINI\_API\_KEY is available AND the task requires ANY of the following:  
     * Non-1:1 aspect ratios (16:9, 9:16, 4:5, 3:4, 21:9, 4:1, 1:4, 8:1, 1:8) or custom WxH dimensions.  
     * Explicit resolution tiers (2K for dense text/UI, 4K for print/hero assets) or direct upsampling.  
     * Explicit background="transparent" RGBA PNG cutouts.  
     * 3-to-6 raster layer decomposition (background="auto", thinking\_level="high").  
     * Editable layered SVG (task="svg\_layering").  
     * Binary PNG hard mask edits (BASE\_IMAGE \+ MASK).  
     * Multi-image batches (use Batch API for 50% cost reduction on bulk jobs).  
3. **Path C — Model Fallback (Ask User Before Switching)**  
   * Recommend **Nano Banana Pro (**gemini-3-pro-image**)** if the user needs raw, expressive photorealistic human character portraits or dynamic poses without layer decomposition and Nano Banana 3 produces waxy skin or identity drift.  
   * Recommend **Nano Banana 2.1 (**gemini-nano-banana-2.1**)** if a flat stylized illustration looks overly polished, or gemini-3.1-flash-image if 0.5K (512px) micro-drafts are required (unsupported on Nano Banana 3).

### **Step 2: Prompt Construction Protocol**

Write complete, natural-language sentences. Strip all legacy tag soup, bracket weights, and negative-prompt flags.

#### **A. New Image Generation Formula**

Follow this exact sentence order:

1. **Shot or Format:** e.g., "Studio product photograph", "Flat vector editorial poster", "Isometric 2D game UI icon".  
2. **Subject (Concrete Materials & Colors):** Pair brand HEX codes with plain color names next to the specific part (e.g., "matte #C2410C burnt orange anodized aluminum body"). Limit to 2–3 HEX codes per prompt to reduce color drift.  
3. **Counts and Physical Constraints:** State exact counts ("three water droplets", "one ceramic mug"). Count hands explicitly in human shots so extra limbs are never generated. Also double-check left/right placement cues after generation.  
4. **Setting:** One surface and one backdrop (omit completely for transparent cutouts).  
5. **Lighting:** Name every light source and direction ("hard rim light from top right, soft fill from left; no ceiling lights").  
6. **Composition & Copy Space:** Specify camera angle, framing, and empty space reserved for overlays.  
7. **Quoted Text:** Put every literal word in double quotes with its role and a standard/Google Font name. End with "No other text, no logos, no watermarks."

#### **B. Precision Edit Formula (The Keep Clause)**

Never regenerate from scratch when refining a good image. Make **one change per turn** and branch variants in 1–2 hops from a single sharp master:

* Structure: \[Exact Change\] \+ \[Exact Target\] \+ \[Specific Color/Material/Font\] \+ \[Explicit Keep Clause listing untouched elements\] \+ "Change nothing else."  
* Example: "Recolor only the ceramic mug to matte #0EA5E9 sky blue. Keep the wooden desk, window light, steam, camera angle, and composition identical. Change nothing else."

#### **C. Multi-Reference Anchoring (Up to 14 Images)**

* Number every reference explicitly (image 1, image 2, etc.) and assign **exactly one job per image** (e.g., "the creator from image 1 holding the bottle from image 2").  
* End with separate keep lines for each locked anchor.

#### **D. Anti-Slop Photorealism Rules (Reddit-Validated)**

When generating photorealistic humans, candid scenes, or food:

* **REMOVE** legacy portrait triggers that make Nano Banana 3 look waxy or CGI: drop "85mm lens f/1.8", "Kodak Portra 400", "unretouched", and "detailed iris fibers".  
* **ADD** concrete micro-textures and candid camera cues: "visible skin pores, uneven skin tone, slight redness, flyaway hairs, candid smartphone photo with natural ambient lighting and mild sensor noise".  
* For recurring characters, ALWAYS generate or attach a character reference sheet as image 1 to prevent default same-face repetition.

#### **E. Specialized Capability Templates**

* **Native Transparent Cutouts:** Set background="transparent" and mime\_type="image/png". Describe ONLY the object and its lighting. Never write "white background", "checkerboard", "floor", or "plinth". Explicitly choose "no cast shadow" OR "soft, semi-transparent contact shadow". Call out interior cutouts ("keep space inside handle transparent"). For stickers, add "thick even white die-cut vinyl contour with generous margin on all sides".  
* **3-to-6 Raster Layer Decomposition:** Leave background="auto" (or unset)—NEVER set "transparent" or Layer 0 loses its opaque inpainted background. Match the source aspect\_ratio, set thinking\_level="high", set client timeout \>= 300s, list every layer explicitly in bottom-to-top z-order, ask to restore occluded areas ("reconstruct the wall behind the chair"), and include "Keep exact original positions and scale; do not crop or re-center foreground layers."  
* **Editable Layered SVG:** Set task="svg\_layering", thinking\_level="high", and timeout \>= 300s. Single-turn only (no previous\_interaction\_id, no Search tools). Quote each text block with its role and use standard/Google Fonts. Use for posters, diagrams, slides, and flat graphics—not photography. Note embedded rasters cap at 2K.  
* **Binary Hard Masks:** Pass lossless binary PNG MASK (white \> 127 \= edit, black \= keep, \>= 1 white pixel) matching exact EXIF-oriented dimensions of an opaque BASE\_IMAGE (between 512x512 and 2K max). Expand mask slightly to cover cast shadows and reflections.

### **Step 3: Resolution, Cost, and Thinking-Level Policy**

* **Drafts & Screen Iteration:** 1K (image\_size="1K", uppercase K), thinking\_level="minimal" or "medium" (\$0.0336/image standard).  
* **Web, UI, Social & Dense Text:** 2K (image\_size="2K"), thinking\_level="medium" (\$0.0504/image standard). Always use \>= 2K when rendering small typography (1K blurs small text).  
* **Print & Sharpest Hero Output:** 4K (image\_size="4K"), (\$0.113/image standard). Observed to deliver higher optical sharpness than 8K in launch-week developer tests.  
* **Avoid Direct 8K Upscaling by Default:** Do NOT default to 8K (\$0.3402/image standard) for fine-detail portraits or textures due to reported softness regressions versus 4K. Only run 8K if explicitly requested, and if the source is under 2K (\< \~2.1 MP and longest side \< 4,096 px), run a mandatory two-step upscale (source \-\> 2K \-\> 8K).  
* **Pixel Art / Game Sprites:** Never prompt full multi-frame tilesheets in one shot. Draft a locked style-guide spec first, generate individual sprites 1-by-1 with user approval, and post-process/quantize pixel grids locally via Python to remove variable pixel sizes and SynthID micro-noise.

### **Step 4: Verification and Quota Protection**

1. After generating any image, NEVER assume it succeeded or visually guess its contents. Present the exact workspace file path and verify visually via /artifact (CLI) or /browser (when wired into a frontend).  
2. **Retry Cap:** Limit automated retries to a maximum of **2 attempts**. If an image fails twice, stop, report the exact failure mode, and ask the user whether to adjust the prompt, switch to scripts/nb3\_generate.py, or fall back to Nano Banana Pro.  
3. For multi-asset projects, outline the asset list and get user sign-off (or run /plan) before spending image quota.

### **Do Not (Strict Constraints)**

* Do NOT combine background="transparent" with mime\_type="image/jpeg" (returns HTTP 400).  
* Do NOT pass lowercase resolution strings like "1k" or "2k" (must be "1K", "2K", "4K", "8K"). Do NOT request 0.5K / 512px on gemini-nano-banana-3.  
* Do NOT pass aspect\_ratio, text prompts, systemInstruction, or MASK when task="upscale" (returns HTTP 400).  
* Do NOT request 4K or 8K with binary masks, pass a JPEG mask, or send BASE\_IMAGE without MASK (returns HTTP 400).  
* Do NOT pass unsupported sampling parameters (temperature, topP, topK, seed, logprobs) to gemini-nano-banana-3 (returns HTTP 400).  
* Do NOT pass previous\_interaction\_id or web/image search tools when task="svg\_layering".  
* Do NOT forget to budget per layer on decomposition (a 5-layer split bills as 5 output images).  
* Do NOT deploy realistic AI-edited product or person visuals commercially without alerting the user to SynthID/C2PA provenance and disclosure rules (e.g., EU AI Act Article 50 / social platform AI labels).

#### **Companion API Bridge Script (**scripts/nb3\_generate.py**) and SDK Override**

To enable **Path B** inside your skill bundle, place a lightweight Python script at .agents/skills/nano-banana-3/scripts/nb3\_generate.py powered by the official google-genai SDK (pip install \--upgrade google-genai)  
20  
. Native alpha transparency and advanced formatting require api\_version="v1beta", while layer decomposition and SVG layering require a client timeout of at least 300\_000 ms (300 seconds) so long server-side renders do not time out prematurely  
5  
.

```py
#!/usr/bin/env python3
"""Helper script for Antigravity nano-banana-3 skill (v1beta Interactions API)."""
import argparse
import base64
from pathlib import Path
from google import genai


def main() -> None:
    p = argparse.ArgumentParser(description="Run Nano Banana 3 via v1beta Interactions API")
    p.add_argument("--prompt", default="", help="Natural-language prompt (omit for --task upscale)")
    p.add_argument("--out", required=True, help="Output file path (prefix for multi-part outputs)")
    p.add_argument("--size", default="2K", choices=["1K", "2K", "4K", "8K"])
    p.add_argument("--ratio", default=None, help="Aspect ratio e.g. 1:1, 16:9, 4:5 (omit for upscale)")
    p.add_argument("--bg", default="auto", choices=["auto", "transparent", "opaque"])
    p.add_argument("--thinking", default="medium", choices=["minimal", "medium", "high"])
    p.add_argument("--task", default=None, choices=[None, "upscale", "svg_layering"])
    p.add_argument("--prev-id", default=None, help="previous_interaction_id for multi-turn edits")
    p.add_argument("--input-image", default=None, help="Optional local PNG/JPEG source image")
    args = p.parse_args()

    # Pre-flight validation against documented HTTP 400 parameter collisions
    if args.task == "upscale" and (args.prompt or args.ratio):
        raise SystemExit("ERROR: task='upscale' rejects text prompts and aspect_ratio (HTTP 400).")
    if args.task == "svg_layering" and args.prev_id:
        raise SystemExit("ERROR: task='svg_layering' is single-turn only (no previous_interaction_id).")
    if args.task == "svg_layering" and args.size in ("4K", "8K"):
        print("WARNING: Embedded rasters in SVG_LAYERING cap at 2K; only the PNG preview upsamples.")

    client = genai.Client(http_options={"api_version": "v1beta", "timeout": 300_000})

    # Build response_format
    response_format = {"type": "image", "image_size": args.size}
    if args.task != "svg_layering":
        response_format["mime_type"] = "image/png"
    if args.bg != "auto" and not args.task:
        response_format["background"] = args.bg
    if args.ratio and args.task != "upscale":
        response_format["aspect_ratio"] = args.ratio

    # Build generation_config
    gen_config = {}
    if args.task:
        gen_config["image_config"] = {"task": args.task}
    if args.task != "upscale":
        gen_config["thinking_level"] = args.thinking

    # Build input payload
    if args.input_image:
        img_bytes = Path(args.input_image).read_bytes()
        img_mime = "image/png" if args.input_image.lower().endswith(".png") else "image/jpeg"
        b64_img = base64.b64encode(img_bytes).decode("utf-8")
        payload = [{"type": "image", "data": b64_img, "mime_type": img_mime}]
        if args.prompt:
            payload.append({"type": "text", "text": args.prompt})
    else:
        payload = args.prompt

    kwargs = {
        "model": "gemini-nano-banana-3",
        "input": payload,
        "response_format": response_format,
    }
    if gen_config:
        kwargs["generation_config"] = gen_config
    if args.prev_id:
        kwargs["previous_interaction_id"] = args.prev_id

    interaction = client.interactions.create(**kwargs)
    print(f"INTERACTION_ID={interaction.id}")

    out_path = Path(args.out)
    # Multi-layer decomposition & SVG layering return multiple blocks inside interaction.steps
    saved = 0
    for step in getattr(interaction, "steps", None) or []:
        if getattr(step, "type", None) != "model_output":
            continue
        for block in getattr(step, "content", None) or []:
            data = getattr(block, "data", None)
            b_mime = getattr(block, "mime_type", "")
            if data and b_mime in ("image/png", "image/jpeg", "image/svg+xml"):
                ext = ".svg" if b_mime == "image/svg+xml" else (".png" if "png" in b_mime else ".jpg")
                target = out_path if saved == 0 and not args.task else out_path.with_name(f"{out_path.stem}_part{saved}{ext}")
                raw = (
                    data.encode("utf-8")
                    if b_mime == "image/svg+xml" and isinstance(data, str) and data.lstrip().startswith("<")
                    else base64.b64decode(data)
                )
                target.write_bytes(raw)
                print(f"SAVED={target}")
                saved += 1

    # Fallback for single output_image responses
    if saved == 0 and getattr(interaction, "output_image", None) and interaction.output_image.data:
        out_path.write_bytes(base64.b64decode(interaction.output_image.data))
        print(f"SAVED={out_path}")


if __name__ == "__main__":
    main()
```

If you build custom agents programmatically with the **Google Antigravity Python SDK** (google-antigravity), watch for one silent default: BuiltinTools.GENERATE\_IMAGE routes to DEFAULT\_IMAGE\_GENERATION\_MODEL (gemini-3.1-flash-lite-image) unless you explicitly override ModelType.IMAGE inside LocalAgentConfig(models=\[...\]) with a ModelTarget pointing to gemini-nano-banana-3  
7  
.

### **All Relevant Commands with Linked References**

Operating Nano Banana 3 effectively inside Google Antigravity spans three distinct command layers: Antigravity's interactive slash commands, the agy CLI and skill-management utilities, and the direct gemini-nano-banana-3 API and CLI controls  
5  
.

#### **Google Antigravity Slash Commands and Context Mentions**

| Command / Syntax | Surface | Operational Role for Nano Banana 3 Workflows | Linked Official Reference |
| :---- | :---- | :---- | :---- |
| /nano-banana-3 | App, CLI, IDE | Explicitly invokes the master skill on demand, loading SKILL.md into context immediately 1 . | [Workflows to Skills & Invocation](https://antigravity.google/docs/migration/workflows-to-skills/) |
| /skills reload | CLI | Re-indexes local skill folders immediately after editing SKILL.md or adding helper scripts 28 . | [Customization Discovery](https://antigravity.google/docs/customization-discovery/) |
| /plan | App, CLI | Drafts a reviewable Implementation Plan artifact (e.g., an asset manifest and style guide) before spending image quota 38 . | [Plan Command (/plan)](https://antigravity.google/docs/plan/) |
| /grill-me | App, CLI | Runs a structured design interview to lock down art direction, aspect ratios, and brand HEX codes upfront 39 . | [Design Interview (/grill-me)](https://antigravity.google/docs/commands/grill-me/) |
| /effort \[low\|medium\|high\] | CLI | Sets reasoning depth for the host Antigravity agent (use high for complex asset layouts; not adjustable when Orchestrator is active) 40 . | [Effort Command (/effort)](https://antigravity.google/docs/cli/commands/effort/) |
| /model | App, CLI | Selects host reasoning model or **Orchestrator** (planner \+ executor pair), or configures a Bring-Your-Own Gemini API key 41 . | [Choose a Model](https://antigravity.google/docs/models/) |
| /agents | CLI | Monitors background subagents (including the built-in image-generator subagent) and opens their step logs 9 . | [Mentions & Subagents](https://antigravity.google/docs/at-mentions/) |
| /artifact | CLI | Opens the Media drawer to visually inspect generated PNGs and SVGs in your OS viewer and attach line comments 43 . | [CLI Artifacts Viewer](https://antigravity.google/docs/cli/artifacts/) |
| /browser | App, CLI, IDE | Launches the browser subagent to render your app, verify transparent assets over real UI backgrounds, and capture screenshots 44 . | [Browser Command (/browser)](https://antigravity.google/docs/commands/browser/) |
| /compact \[focus\] | App, CLI | Checkpoints long creative threads into a compact summary without losing locked style parameters 45 . | [Context & Tokens Guide](https://antigravity.google/docs/learn/context-and-tokens/) |
| /context | CLI | Opens the visual token grid to audit how much context skills, rules, and artifacts consume 23 . | [Context Usage (/context)](https://antigravity.google/docs/cli/commands/context/) |
| /rewind (/undo) & /fork (/branch) | CLI (App: Revert / Fork) | Rolls back a drifting generation turn or branches cleanly from one approved master image 45 . | [Context & Tokens Guide](https://antigravity.google/docs/learn/context-and-tokens/) |
| /btw | App, CLI | Asks a read-only side question (e.g., checking a HEX contrast ratio) without adding tokens to main history 45 . | [Context & Tokens Guide](https://antigravity.google/docs/learn/context-and-tokens/) |
| /learn | App, CLI | Captures prompt fixes and brand corrections from a session and drafts a reviewable update to SKILL.md or rules 47 . | [Learn Command (/learn)](https://antigravity.google/docs/commands/learn/) |
| /agy-customizations | App, CLI, IDE | Loads Antigravity's customization schema so the agent can safely build or debug skills, rules, hooks, or MCP servers 49 . | [Customizations Command](https://antigravity.google/docs/commands/agy-customizations/) |
| /antigravity-guide | App, CLI | Loads official Antigravity product documentation directly into chat for surface-specific troubleshooting 50 . | [Antigravity Guide Command](https://antigravity.google/docs/commands/antigravity-guide/) |
| /swarm | App, CLI | Spawns parallel named workers \+ @verifier on a shared board for multi-screen builds and visual checks (uses quota faster) 51 . | [How Agents Work & Swarm](https://antigravity.google/docs/learn/how-agents-work/) |
| /config (/settings) & /permissions | CLI | Configures agent execution modes, sandbox settings, and tool allowlists for running scripts/nb3\_generate.py 53 . | [Settings](https://antigravity.google/docs/settings/) & [Permissions](https://antigravity.google/docs/cli/commands/permissions/) |
| /resume (/switch) | CLI | Opens interactive thread picker; press Tab to import an Antigravity App conversation into the CLI 56 . | [Resume Command (/resume)](https://antigravity.google/docs/cli/commands/resume/) |
| /plugin, /mcp, /hooks | CLI | Manages installed plugins (e.g., Figma or Canva MCP), MCP servers, and PreToolUse/PostToolUse lifecycle hooks 26 . | [Plugins](https://antigravity.google/docs/plugins/) & [Hooks](https://antigravity.google/docs/hooks/) |
| /migrate-workflows | App (v2.12.0+) | Automatically converts deprecated .agents/workflows/\*.md files into modular SKILL.md directories 1 . | [IDE Workflows Deprecation](https://antigravity.google/docs/ide/workflows/) |
| @\<file\>, @rules:, @conversation:, @\<subagent\> | App, CLI | Pins exact reference image paths, manual brand rules, past threads, or active subagents directly into a prompt 42 . | [Mentions and Quoting](https://antigravity.google/docs/at-mentions/) |

#### **Antigravity CLI (**agy**), Built-In Tools, and Skill Management Commands**

| Command / Tool Call | Purpose and Key Arguments | Linked Reference |
| :---- | :---- | :---- |
| agy \--mode=auto (or accept-edits / plan) | Launches CLI with workspace auto-edits and sandboxed reversible command execution (smooth for running asset scripts) 53 . | [CLI Execution Modes](https://antigravity.google/docs/cli/modes/) |
| agy \-p "\<prompt\>" \--effort high \--output-format json | Runs non-interactive headless pipelines for CI/CD asset generation and structured JSON output (never pipe /model into stdin streams) 58 . | [CLI Headless Mode](https://antigravity.google/docs/cli/headless/) |
| agy \-c (\--continue) / agy \--conversation \<id\> | Resumes the last workspace conversation or opens a specific thread ID directly 56 . | [CLI Resume & Shortcuts](https://antigravity.google/docs/cli/commands/resume/) |
| agy \--sandbox | Forces the native OS terminal sandbox on for the session when executing helper scripts 59 . | [Terminal Sandbox](https://antigravity.google/docs/sandbox/) |
| agy plugin validate ./ & agy plugin install | Validates a plugin.json manifest or installs packaged skill/MCP bundles from Marketplace, GitHub, or local directories 26 . | [Antigravity Plugins](https://antigravity.google/docs/plugins/) |
| agy plugin import claude | Non-destructively migrates \~/.claude/skills/, commands, and hooks into \~/.gemini/config/plugins/ 60 . | [Claude Code Migration](https://antigravity.google/docs/migration/claude-code/) |
| agy acp / agy acp \--login | Exposes Antigravity CLI via Agent Client Protocol to Zed, JetBrains IDEs, Android Studio, Xcode, or VS Code 61 . | [Agent Client Protocol (ACP)](https://antigravity.google/docs/cli/acp/) |
| npx skills add \<repo\> \-a antigravity & gemini skills list | Uses the open-source vercel-labs/skills CLI to symlink community skills across Antigravity and Gemini CLI, and lists active skills 37 . | [Unified Skills Management Guide](https://dev.to/googleai/skills-made-easy-with-google-antigravity-and-gemini-cli-4chb) |
| generate\_image (BuiltinTools.GENERATE\_IMAGE) | Antigravity's native image tool accepting Prompt, ImageName, and optional ImagePaths; routes through the image-generator subagent 7 . | [Antigravity SDK Tools](https://antigravity.google/docs/sdk/tools/) & [Hooks Reference](https://antigravity.google/docs/hooks/) |

#### **Direct Nano Banana 3 API and CLI Commands (**gemini-nano-banana-3**)**

| Interface / Command | Key Parameters and Endpoints | Linked Reference |
| :---- | :---- | :---- |
| **Interactions API (REST)** | POST https\://generativelanguage.googleapis.com/v1beta/interactions with header Api-Revision: 2026-05-20, model: "gemini-nano-banana-3", previous\_interaction\_id, response\_format, generation\_config 5 . | [AI Studio Image Generation Docs](https://aistudio.google.com/docs/image-generation) |
| **GenerateContent API (Cloud/Vertex)** | Global endpoint only (locations/global); imageConfig.background (AUTO/TRANSPARENT/OPAQUE), imageConfig.task (UPSCALE/SVG\_LAYERING), imageMetadata.referenceType (BASE\_IMAGE/MASK) 6 . | [Google Cloud Nano Banana 3 Guide](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-nano-banana-3) |
| gemini-api image **CLI** | gemini-api image "\<prompt\>" \-m gemini-nano-banana-3 \--aspect-ratio 16:9 \--image-size 2K \--output-mime-type image/png \--previous-interaction-id "\$ID" \--out out.png (use SDK/curl for svg\_layering and upscale) 5 . | [AI Studio CLI Docs](https://aistudio.google.com/docs/cli) & [Flavio Copes Developer Guide](https://flaviocopes.com/nano-banana-3/) |
| **Transparent PNGs & Layers** | background: "transparent" for single cutouts; background: "auto" \+ bottom-to-top z-order prompt for 3–6 full-canvas PNG layers 5 . | [Transparent Images & Layers Docs](https://docs.cloud.google.com/gemini/platform/models/capabilities/transparent-images) |
| **Editable Layered SVG** | imageConfig.task \= "SVG\_LAYERING" (or task: "svg\_layering"); returns \[image/svg+xml, image/png\] with live text and embedded rasters capped at 2K 34 . | [Editable Layered SVGs Docs](https://docs.cloud.google.com/gemini/platform/models/capabilities/svg-layering) |
| **Binary Hard Masks** | Lossless PNG MASK \+ opaque BASE\_IMAGE (512×512 to 2K max); white pixels (\>127) editable, black preserved 17 . | [Mask Edit Images Docs](https://docs.cloud.google.com/gemini/platform/models/capabilities/mask-edit-images) |
| **Direct Upsampling** | imageConfig.task \= "UPSCALE" (omit text prompt and aspectRatio); scales 1–14 images to 2K, 4K, or 8K (2-step required for sub-2K to 8K) 5 . | [Direct Upsampling Docs](https://docs.cloud.google.com/gemini/platform/models/capabilities/upscale-images) |
| **Promptable Visual Perception** | Request pixel-aligned 2D segmentation masks, metric depth maps, or camera-space 3D surface normals via mime\_type="image/png" 68 . | [Visual Perception with NB3](https://aistudio.google.com/learn/visual-perception-with-nano-banana-3) |

### **Prompting Strategies and Capability Playbooks**

Nano Banana 3 shifts AI asset creation away from one-shot rerolling toward **layers-first, non-destructive creative engineering**  
4  
. Adapted from Gemini 3.6 Flash with native multimodal reasoning and configurable visual thinking—which generates unbilled internal "thought images" to plan layout before rendering the final output—the model responds much more reliably to structured English sentences than to legacy diffusion tag lists  
5  
.  
Before applying individual prompting techniques, verify the exact operational contract across all seven Nano Banana 3 modes. Mismatching a single parameter—such as pairing background: "transparent" with image/jpeg or leaving aspect\_ratio set during task: "upscale"—is the most frequent source of HTTP 400 failures  
5  
.  
![][image2]

#### **Core Generation, Editing, and Multi-Reference Mechanics**

For net-new assets, Google's official [Nano Banana 3 prompting guide](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana) and third-party creator playbooks converge on a disciplined sentence order: **Shot/Format → Subject (concrete materials and colors) → Exact Counts → Setting (one surface, one backdrop) → Directional Light → Camera/Finish → Quoted Text**  
21  
. Concrete physical descriptions outperform abstract praise ("a frosted glass bottle with a brushed gold cap" beats "a stunning luxury bottle"), and the model tracks explicit item counts ("three thin orange slices and one sprig of eucalyptus") closely  
71  
. Favor positive framing—write "empty cobblestone street" rather than "no cars"—and save negative phrasing strictly for exclusions ("no logos, no watermarks, no other text") or object removals  
21  
.  
For iterative refinements, the highest-leverage habit is pairing **one change per turn** with an explicit **Keep Clause**  
21  
. Instead of rewriting the full prompt, state the single change, identify the exact target, enumerate every untouched element (face, label, lighting, camera angle, background), and close with "Change nothing else."  
73  
. When generating campaign or UI variants, Google recommends branching in **1–2 hops from a single sharp master** rather than chaining five or six sequential edits, as long edit chains gradually soften detail  
21  
.  
When combining multiple reference images—up to **14 reference images** per call on the Gemini API, Google Flow, and ComfyUI (or up to 8 on wrappers such as VidGuy and Layer)—give **each numbered image exactly one job** ("the woman from image 1 holds the serum bottle from image 2") and add a separate keep line for each locked subject  
3  
. Perform a quick physical-anatomy check before sending human prompts: in a published VidGuy UGC test, asking a model in a selfie to hold a serum bottle *and* point at it required three hands (phone, bottle, pointer), causing Nano Banana 3 to render all three  
75  
.

#### **Native Transparency, Raster Layers, and Editable Layered SVGs**

Nano Banana 3 generates true 4-channel RGBA PNGs, including graded partial transparency (alpha values 0–255) for frosted glass, smoke, mist, and contact shadows  
6  
. To obtain clean cutouts on the first try, set background: "transparent" in the API *and* reinforce it in the prompt while eliminating competing spatial words: avoid mentioning floors, tables, plinths, checkerboards, or white backgrounds  
17  
. Call out interior holes explicitly ("keep space inside handles transparent"), specify either "no cast shadow" (clean UI sprites/icons) or "soft, semi-transparent contact shadow" (grounded drop-in product assets), and request "thick even white die-cut vinyl contour with generous margin on all sides" for print stickers  
21  
.  
**Raster layer decomposition** and **editable layered SVG generation** serve distinct production needs and must not be conflated  
34  
. Raster layer decomposition is prompt-driven—leave background unset or "auto"—and splits an existing flat scene into **3 to 6 full-canvas PNG layers** returned in z-order (Layer 0 as an opaque, cleanly inpainted background plate, followed by transparent RGBA foreground layers)  
6  
. Setting background: "transparent" here is a common pitfall that forces unwanted transparency onto Layer 0  
6  
. To keep layers tightly registered for Photoshop, Figma, or motion timelines, name every foreground group in bottom-to-top order, instruct the model to restore occluded pixels ("with the hidden middle letters fully restored"), match the source aspect\_ratio, forbid re-centering or scaling ("Keep exact original positions and scale"), and run with thinking\_level: "high" and a client timeout ≥300 seconds  
6  
. Account for per-layer billing—a 5-layer split bills as five separate output images—and if untouched background pixels outside removed foregrounds must remain byte-exact, composite Layer 0 into the original photo using a dilated foreground mask  
34  
.  
By contrast, **editable layered SVG generation** (task: "svg\_layering" on Interactions API, or imageConfig.task \= "SVG\_LAYERING" on GenerateContent) emits a self-contained image/svg+xml document with live \<text\> elements, \<g\> groups, and base64-inlined raster plates alongside a flattened PNG preview, returned in strict order \[image/svg+xml, image/png\]  
34  
. Reserve this mode for posters, slides, ad banners, icons, and technical diagrams rather than pure photography  
34  
. Quote every text block with its semantic role (headline, stat, CTA) and specify standard or Google Fonts, as proprietary fonts fall back to visual approximations  
21  
. Respect three hard API boundaries: svg\_layering is **single-turn only** (incompatible with previous\_interaction\_id), forbids Google Web/Image Search tools, and caps embedded raster layers at **2K** even when 4K or 8K is requested (higher tiers upsample only the flattened composite PNG preview)  
34  
.

#### **Binary Hard Masks, HEX Control, and Promptable Visual Perception**

For surgical edits where surrounding pixels must stay locked, pair an opaque BASE\_IMAGE (between 512×512 and \~4.2 MP / 2K max) with a lossless binary PNG MASK of identical EXIF-oriented pixel dimensions (white pixels \>127 are editable, black pixels are preserved, minimum one white pixel)  
17  
. Extend the mask slightly past the object's silhouette to cover its cast shadow and reflection so no leftover halo remains  
21  
. Because binary masks reject 4K and 8K with HTTP 400, always run mask edits at 2K or below and upscale afterward in a second step  
21  
.  
For brand typography and color fidelity, put every literal string in double quotes on its own sentence and close with "No other text."  
71  
. Pair exact HEX codes with plain color names next to the element they color ("matte #C2410C burnt orange cap") and limit how many HEX colors appear in a single prompt  
71  
. Keep a human verification step in the loop for color-critical brand work: according to DataNorth's review of Google's own model card, Nano Banana 3 scored strongly on localized editing and transparency but actually *lost* on hex-code recoloring tests, and the model card explicitly flags blurry small text at 1K, occasional left/right mix-ups, and imperfect character consistency as known weak spots  
78  
. Always render typography-heavy brand graphics at **≥2K**  
19  
.  
Developers building 3D, VFX, or annotation pipelines inside Antigravity can also tap Nano Banana 3's **promptable visual perception**: requesting mime\_type="image/png" with natural-language geometry cues produces zero-shot, pixel-aligned 2D segmentation masks, metric depth maps, and camera-space 3D surface normals—including zero-shot occlusion removal (such as reconstructing clean surface normals behind a removed foreground object)  
68  
. Google DeepMind reports that Nano Banana 3 outperforms prior zero-shot models across six public 2D segmentation benchmarks and sets zero-shot state of the art on MPI Sintel and iBims-1 surface normals, making it practical for offline shader relighting and dataset annotation—though slower and pricier per frame than lightweight edge vision models  
68  
.

### **First-Try Reliability: Economics, Benchmarks, and Reddit Field Insights**

Reliable first-try execution requires calibrating SKILL.md to empirical evidence rather than launch demos alone. Note that as of December 9, 2026 (one day after release), no comprehensive independent third-party benchmark comparing Nano Banana 3 across all modalities has been published; DeepMind's Elo numbers reflect internal human evaluations (comparing against GPT-Image-2.5 Sunburst rather than GPT-Image-2.6, per The Decoder via DataNorth), while community findings come from early developer tests and Reddit reports  
16  
. Even with that caveat, four concrete patterns emerge consistently across early testing.

#### **Pricing Parity vs. The 8K Sharpness Regression**

On the paid Gemini API, Nano Banana 3 ships at exact price parity with Nano Banana 2.1: \$1.50 per 1M input tokens, \$7.50 per 1M text/thinking output tokens, and \$30.00 per 1M image output tokens—with **50% off via the Batch API** and no free API tier  
64  
. However, a detailed bug report submitted to the Google AI Developers Forum on December 8, 2026—and reproduced identically across v1beta/models/gemini-nano-banana-3:generateContent, v1beta/interactions, and AI Studio—found severe optical softness in both Direct Upsampling (UPSCALE) and 8K output, with 8K scoring lower in normalized sharpness than 4K at three times the price  
16  
. While this comes from a single developer test rather than an independent lab benchmark, the sharp cost-to-clarity trade-off warrants cautious defaults in production skills.  
![][image3]  
Accordingly, our master SKILL.md enforces a strict resolution ladder: **draft at 1K** (\$0.0336), **deliver production UI, web assets, and dense text at 2K** (\$0.0504), and **cap print or hero masters at 4K** (\$0.1130)—holding off on 8K (\$0.3402) for fine-detail portraits and textures until Google patches the upsampler  
16  
. When 8K is genuinely required for large-format architectural renders starting from a sub-2K source (under \~2.1 MP and longest side under 4,096 px), Google's Cloud documentation requires a two-step upscale (source → 2K → 8K) and recommends writing directly to Cloud Storage (gs://) to bypass inline payload limits  
19  
.

#### **Synthesizing Reddit Field Reports into Skill Countermeasures**

Launch-week discussions across r/GeminiAI, r/google\_antigravity, r/singularity, and r/AISEOInsider highlight five recurring friction points. Each directly informs a guardrail inside the master skill.

| Failure Mode Reported on Reddit | Observed Community Symptom | Countermeasure Built into Master SKILL.md |
| :---- | :---- | :---- |
| **Antigravity Rate Limits & Retry Loops** (r/google\_antigravity) | 5-hour lockouts after 2–5 native images (even on Pro); blind retry loops when parent models cannot see returned images 10 . | Route multi-asset jobs to scripts/nb3\_generate.py; cap automated retries at 2 attempts; require /artifact or /browser visual verification 43 . |
| **Waxy Photorealism & Same-Face Drift** (r/GeminiAI) | Plastic skin, hyper-polished "AI slop," pulled-back close-ups, and identical generic faces across prompts 18 . | Strip legacy portrait tags (85mm f/1.8, Portra 400, unretouched); inject physical skin imperfections and candid smartphone cues; lock a character sheet as image 1 18 . |
| **Silent SFW Flattening & Pose Rigidity** (r/GeminiAI, Google Forum) | Stricter guardrails silently ignore anatomical/proportion descriptors rather than refusing, yielding awkward poses 85 . | Permit explicit fallback to **Nano Banana Pro** (gemini-3-pro-image) or **Nano Banana 2.1** when flat character realism outranks layer editing 70 . |
| **Pixel Art Variable Grids & Tilesheet Failures** (r/GeminiAI) | Text-to-tilesheet fails; variable pixel sizes and visible SynthID distortion ruin small game sprites 88 . | Never one-shot tilesheets; lock a style guide first, generate sprites 1-by-1 with approval, and quantize grids locally via Python 88 . |
| **Agent Wandering Before Shipping** (r/AISEOInsider, r/google\_antigravity) | Fast agents over-plan without generating usable assets or burn turns drifting from brand constraints 27 . | Use /grill-me or /plan upfront, keep rules modular, abort drift early with /rewind, and save fixes via /learn 38 . |

The photorealism debate on r/GeminiAI—sparked by a 706-upvote thread criticizing Nano Banana 3 as "AI slop compared to 2.1"—illustrates how deeply prompt vocabulary must adapt across model generations  
18  
. Community prompt testers discovered that legacy photography tags once prized on older generators ("85mm lens f/1.8", "Kodak Portra 400", "unretouched", and "piercing grey-blue eyes with detailed iris fibers") now cue Nano Banana 3 toward glossy, CGI-retouched wedding portraits with soft highlight rolloff  
18  
. Dropping those studio tags and adding concrete imperfections—such as wind-chapped skin, mild dry skin texture, uneven tone, and candid smartphone lighting—restored convincing skin realism  
18  
. TechRadar's December 9 head-to-head review corroborated this pattern: while ChatGPT Images still edged out Nano Banana 3 on a realistic flying dragon, Nano Banana 3 beat ChatGPT on a complex cafe breakfast precisely when prompted as an "ordinary smartphone photo taken by a customer, not a professionally styled food photograph"  
90  
.  
Similarly, Antigravity workflow veterans emphasize pairing strong skill structure with disciplined session hygiene. Community builders on r/google\_antigravity note that pairing concise execution skills (inspired by Karpathy-style anti-wandering skills) with Google's built-in /plan and /grill-me commands prevents agents from burning quota on ambiguous briefs  
27  
. Whenever you do catch a model drifting—or solve a subtle brand-rendering quirk—stop the turn early with /rewind (or Revert in the App) and capture the winning fix permanently via /learn so Antigravity updates your SKILL.md for future runs  
47  
.

#### **Model Routing Summary and Compliance Checklist**

| Use Case | Recommended Model ID | Why This Model Wins | Key Caveat to Watch |
| :---- | :---- | :---- | :---- |
| **Transparent UI icons, cutouts, product compositing, layers, SVGs, masks** | gemini-nano-banana-3 | Native RGBA alpha, 3–6 registered PNG layers, live SVG text, binary hard masks, lowest entry cost (\$0.0336/1K) 5 . | Avoid 8K direct upsampling (reported softness bug); render dense text at ≥2K; verify brand HEX codes 16 . |
| **Raw photorealistic character portraits & dynamic poses (flat raster)** | gemini-3-pro-image (Nano Banana Pro) | Favored by Reddit and forum testers for natural body proportions, expressive faces, and multi-reference brand consistency; GA through at least May 28, 2027 70 . | Costs \$0.134/1K–2K (nearly 4× NB3 at 1K) and \$0.24 at 4K; no native alpha or layer decomposition 70 . |
| **High-volume stylized flat graphics or 0.5K (512px) micro-drafts** | gemini-nano-banana-2.1 / gemini-3.1-flash-image | 2.1 beat NB3 on DeepMind's stylization eval; gemini-3.1-flash-image supports 512px (0.5K) drafts unavailable on NB3 5 . | Flat raster output only; no native alpha or binary hard-mask API 70 . |

Finally, keep commercial provenance and disclosure embedded in your delivery checklist. Every image generated or edited by Nano Banana 3 automatically embeds an imperceptible **SynthID watermark** and **C2PA Content Credentials**, allowing verification of origin and edit history in Chrome, Google Search, and the Gemini app  
4  
. Invisible watermarks alone do not satisfy legal or platform disclosure obligations: under **Article 50 of the EU AI Act**, realistic AI edits of real products, places, or people require explicit public disclosure, and major social platforms including TikTok, Instagram, and YouTube require marking realistic AI-generated media  
75  
. Baking that compliance reminder directly into SKILL.md ensures your Antigravity agent delivers assets that are both visually accurate on the first try and safe to ship.

##### **Works cited**

1. Workflows to skills migration \| Google Antigravity Docs, [https\://antigravity.google/docs/migration/workflows-to-skills/](https://antigravity.google/docs/migration/workflows-to-skills/)  
2. Nano Banana 3 in Google Antigravity, [https\://antigravity.google/blog/nano-banana-3/](https://antigravity.google/blog/nano-banana-3/)  
3. Gemini Nano Banana 3 \- Google Cloud Documentation, [https\://docs.cloud.google.com/gemini/platform/models/gemini/nano-banana-3](https://docs.cloud.google.com/gemini/platform/models/gemini/nano-banana-3)  
4. Nano Banana 3 brings precise creative control to your images, [https\://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)  
5. Nano Banana image generation \- Gemini API \| Google AI Studio, [https\://aistudio.google.com/docs/image-generation](https://aistudio.google.com/docs/image-generation)  
6. How to use Nano Banana 3 \- Flavio Copes, [https\://flaviocopes.com/nano-banana-3/](https://flaviocopes.com/nano-banana-3/)  
7. Tools and skills \- Antigravity SDK, [https\://antigravity.google/docs/sdk/tools/](https://antigravity.google/docs/sdk/tools/)  
8. Changelog \| Google Antigravity Docs, [https\://antigravity.google/docs/changelog/](https://antigravity.google/docs/changelog/)  
9. \[Preview\] First look at the new "image-generator" subagent in, [https\://www\.reddit.com/r/google\_antigravity/comments/1xfjgnv/preview\_first\_look\_at\_the\_new\_imagegenerator/](https://www.reddit.com/r/google_antigravity/comments/1xfjgnv/preview_first_look_at_the_new_imagegenerator/)  
10. Nano Banana Rate Limits on Antigravity : r/google\_antigravity \- Reddit, [https\://www\.reddit.com/r/google\_antigravity/comments/1q17hfp/nano\_banana\_rate\_limits\_on\_antigravity/](https://www.reddit.com/r/google_antigravity/comments/1q17hfp/nano_banana_rate_limits_on_antigravity/)  
11. Nano banana antigravity : r/google\_antigravity \- Reddit, [https\://www\.reddit.com/r/google\_antigravity/comments/1w132jo/nano\_banana\_antigravity/](https://www.reddit.com/r/google_antigravity/comments/1w132jo/nano_banana_antigravity/)  
12. Is there a way for antigravity to generate different aspect ratio images?, [https\://www\.reddit.com/r/google\_antigravity/comments/1q72awu/is\_there\_a\_way\_for\_antigravity\_to\_generate/](https://www.reddit.com/r/google_antigravity/comments/1q72awu/is_there_a_way_for_antigravity_to_generate/)  
13. Image-generator in Antigravity : r/google\_antigravity \- Reddit, [https\://www\.reddit.com/r/google\_antigravity/comments/1yg2mzj/imagegenerator\_in\_antigravity/](https://www.reddit.com/r/google_antigravity/comments/1yg2mzj/imagegenerator_in_antigravity/)  
14. Image generation in Antigravity : r/google\_antigravity \- Reddit, [https\://www\.reddit.com/r/google\_antigravity/comments/1q3yx1w/image\_generation\_in\_antigravity/](https://www.reddit.com/r/google_antigravity/comments/1q3yx1w/image_generation_in_antigravity/)  
15. Antigravity rate limiting image generations? \- Reddit, [https\://www\.reddit.com/r/google\_antigravity/comments/1w2hqwe/antigravity\_rate\_limiting\_image\_generations/](https://www.reddit.com/r/google_antigravity/comments/1w2hqwe/antigravity_rate_limiting_image_generations/)  
16. Regression / Severe Softness in gemini-nano-banana-3 Direct, [https\://discuss.ai.google.dev/t/regression-severe-softness-in-gemini-nano-banana-3-direct-upsampling-upscale-and-8k-output-worse-than-nano-banana-2-1-4k/211172](https://discuss.ai.google.dev/t/regression-severe-softness-in-gemini-nano-banana-3-direct-upsampling-upscale-and-8k-output-worse-than-nano-banana-2-1-4k/211172)  
17. Gemini Nano Banana 3 API: Transparent PNG, Layers, Upscaling, [https\://aihubmix.com/blog/gemini-nano-banana-3-api-transparent-png-layers-upscaling-400-errors](https://aihubmix.com/blog/gemini-nano-banana-3-api-transparent-png-layers-upscaling-400-errors)  
18. Nano Banana 3 : AI slop compared to 2.1 : r/GeminiAI \- Reddit, [https\://www\.reddit.com/r/GeminiAI/comments/1ygrkky/nano\_banana\_3\_ai\_slop\_compared\_to\_21/](https://www.reddit.com/r/GeminiAI/comments/1ygrkky/nano_banana_3_ai_slop_compared_to_21/)  
19. Develop with Gemini Nano Banana 3 \- Google Cloud Documentation, [https\://docs.cloud.google.com/gemini/platform/models/guides/gemini-nano-banana-3](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-nano-banana-3)  
20. Authoring Google Antigravity Skills \- Codelabs, [https\://codelabs.developers.google.com/getting-started-with-antigravity-skills?hl=en](https://codelabs.developers.google.com/getting-started-with-antigravity-skills?hl=en)  
21. The ultimate Nano Banana prompting guide \| Google Cloud Blog, [https\://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana)  
22. Workflows \| Google Antigravity Docs, [https\://antigravity.google/docs/ide/workflows/](https://antigravity.google/docs/ide/workflows/)  
23. Deep Dive: Antigravity Agent Skills \| by George Mao \| Google Cloud, [https\://medium.com/google-cloud/deep-dive-antigravity-agent-skills-b303bf05085b](https://medium.com/google-cloud/deep-dive-antigravity-agent-skills-b303bf05085b)  
24. Compétences d'agent \| Google Antigravity Docs, [https\://antigravity.google/docs/skills/?hl=fr](https://antigravity.google/docs/skills/?hl=fr)  
25. How to Create a Skill for Antigravity (First Skill Guide), [https\://www\.antigravityskills.org/blog/create-your-first-skill](https://www.antigravityskills.org/blog/create-your-first-skill)  
26. Plugins \| Google Antigravity Docs, [https\://antigravity.google/docs/plugins/](https://antigravity.google/docs/plugins/)  
27. How To Use Antigravity Setup Skills For Better AI Agents \- Reddit, [https\://www\.reddit.com/r/AISEOInsider/comments/1tq9nka/how\_to\_use\_antigravity\_setup\_skills\_for\_better\_ai/](https://www.reddit.com/r/AISEOInsider/comments/1tq9nka/how_to_use_antigravity_setup_skills_for_better_ai/)  
28. Customization discovery \| Google Antigravity Docs, [https\://antigravity.google/docs/customization-discovery/](https://antigravity.google/docs/customization-discovery/)  
29. Edit images with binary masks \| Gemini platform, [https\://docs.cloud.google.com/gemini/platform/models/capabilities/mask-edit-images](https://docs.cloud.google.com/gemini/platform/models/capabilities/mask-edit-images)  
30. Subagents \- Antigravity SDK \| Google Antigravity Docs, [https\://antigravity.google/docs/sdk/subagents/](https://antigravity.google/docs/sdk/subagents/)  
31. Nano Banana Pro in Google Antigravity, [https\://antigravity.google/blog/nano-banana-pro/](https://antigravity.google/blog/nano-banana-pro/)  
32. Build plugins \| Google Antigravity Docs, [https\://antigravity.google/docs/build-plugins/](https://antigravity.google/docs/build-plugins/)  
33. Devs guide to Nano Banana 3 \| Google Cloud Blog, [https\://cloud.google.com/blog/topics/developers-practitioners/devs-guide-to-nano-banana-3](https://cloud.google.com/blog/topics/developers-practitioners/devs-guide-to-nano-banana-3)  
34. Nano Banana 3 SVG layering and raster layer splits \- OmniArt, [https\://omniart.studio/blog/models-insights/nano-banana-3-svg-and-layer-decomposition](https://omniart.studio/blog/models-insights/nano-banana-3-svg-and-layer-decomposition)  
35. Nano Banana 3 API: What's New? 8K Output, Transparent ... \- Felo AI, [https\://felo.ai/blog/nano-banana-3-api/](https://felo.ai/blog/nano-banana-3-api/)  
36. API reference \- Antigravity SDK, [https\://antigravity.google/docs/sdk/reference/](https://antigravity.google/docs/sdk/reference/)  
37. Skills Made Easy with Google Antigravity and Gemini CLI, [https\://dev.to/googleai/skills-made-easy-with-google-antigravity-and-gemini-cli-4chb](https://dev.to/googleai/skills-made-easy-with-google-antigravity-and-gemini-cli-4chb)  
38. Plan (/plan) \| Google Antigravity Docs, [https\://antigravity.google/docs/plan/](https://antigravity.google/docs/plan/)  
39. Grill me command (/grill-me) \| Google Antigravity Docs, [https\://antigravity.google/docs/commands/grill-me/](https://antigravity.google/docs/commands/grill-me/)  
40. Effort command (/effort) \- Antigravity CLI \| Google Antigravity Docs, [https\://antigravity.google/docs/cli/commands/effort/](https://antigravity.google/docs/cli/commands/effort/)  
41. Choose a model \| Google Antigravity Docs, [https\://antigravity.google/docs/models/](https://antigravity.google/docs/models/)  
42. Mentions and quoting \| Google Antigravity Docs, [https\://antigravity.google/docs/at-mentions/](https://antigravity.google/docs/at-mentions/)  
43. Reviewing artifacts \- Antigravity CLI, [https\://antigravity.google/docs/cli/artifacts/](https://antigravity.google/docs/cli/artifacts/)  
44. Browser command (/browser) \| Google Antigravity Docs, [https\://antigravity.google/docs/commands/browser/](https://antigravity.google/docs/commands/browser/)  
45. Context windows and tokens \| Google Antigravity Docs, [https\://antigravity.google/docs/learn/context-and-tokens/](https://antigravity.google/docs/learn/context-and-tokens/)  
46. Context command (/context) \- Antigravity CLI \| Google Antigravity Docs, [https\://antigravity.google/docs/cli/commands/context/](https://antigravity.google/docs/cli/commands/context/)  
47. Prompting and instructions \| Google Antigravity Docs, [https\://antigravity.google/docs/learn/prompting/](https://antigravity.google/docs/learn/prompting/)  
48. Learn command (/learn) \| Google Antigravity Docs, [https\://antigravity.google/docs/commands/learn/](https://antigravity.google/docs/commands/learn/)  
49. Customizations command (/agy-customizations) \- Google Antigravity, [https\://antigravity.google/docs/commands/agy-customizations/](https://antigravity.google/docs/commands/agy-customizations/)  
50. Antigravity guide command (/antigravity-guide) \- Google Antigravity, [https\://antigravity.google/docs/commands/antigravity-guide/](https://antigravity.google/docs/commands/antigravity-guide/)  
51. Build a playable 3D browser world \| Google Antigravity Docs, [https\://antigravity.google/docs/learn/build-3d-browser-world/](https://antigravity.google/docs/learn/build-3d-browser-world/)  
52. How AI agents work \| Google Antigravity Docs, [https\://antigravity.google/docs/learn/how-agents-work/](https://antigravity.google/docs/learn/how-agents-work/)  
53. Choose an execution mode \- Antigravity CLI, [https\://antigravity.google/docs/cli/modes/](https://antigravity.google/docs/cli/modes/)  
54. Permissions command (/permissions) \- Antigravity CLI, [https\://antigravity.google/docs/cli/commands/permissions/](https://antigravity.google/docs/cli/commands/permissions/)  
55. Settings \| Google Antigravity Docs, [https\://antigravity.google/docs/settings/](https://antigravity.google/docs/settings/)  
56. Resume command (/resume) \- Antigravity CLI \- Google Antigravity, [https\://antigravity.google/docs/cli/commands/resume/](https://antigravity.google/docs/cli/commands/resume/)  
57. Plugin Marketplace in Antigravity, [https\://antigravity.google/blog/plugin-marketplace-in-antigravity/](https://antigravity.google/blog/plugin-marketplace-in-antigravity/)  
58. Headless mode \- Google Antigravity Docs, [https\://antigravity.google/docs/cli/headless/](https://antigravity.google/docs/cli/headless/)  
59. Terminal sandbox \| Google Antigravity Docs, [https\://antigravity.google/docs/sandbox/](https://antigravity.google/docs/sandbox/)  
60. Migrate from Claude Code \| Google Antigravity Docs, [https\://antigravity.google/docs/migration/claude-code/](https://antigravity.google/docs/migration/claude-code/)  
61. Agent Client Protocol (ACP) \- Antigravity CLI \| Google Antigravity Docs, [https\://antigravity.google/docs/cli/acp/](https://antigravity.google/docs/cli/acp/)  
62. Other editors (ACP) \- IDE extensions \| Google Antigravity Docs, [https\://antigravity.google/docs/ide/extensions/acp/](https://antigravity.google/docs/ide/extensions/acp/)  
63. Hooks \| Google Antigravity Docs, [https\://antigravity.google/docs/hooks/](https://antigravity.google/docs/hooks/)  
64. Nano Banana is back, with everything you asked for and even more!, [https\://dev.to/googleai/nano-banana-is-back-with-everything-you-asked-for-and-even-more-3d6l](https://dev.to/googleai/nano-banana-is-back-with-everything-you-asked-for-and-even-more-3d6l)  
65. Generate transparent images and layers with Gemini, [https\://docs.cloud.google.com/gemini/platform/models/capabilities/transparent-images](https://docs.cloud.google.com/gemini/platform/models/capabilities/transparent-images)  
66. Generate editable layered SVGs with Gemini, [https\://docs.cloud.google.com/gemini/platform/models/capabilities/svg-layering](https://docs.cloud.google.com/gemini/platform/models/capabilities/svg-layering)  
67. Increase image resolution with Gemini \- Google Cloud Documentation, [https\://docs.cloud.google.com/gemini/platform/models/capabilities/upscale-images](https://docs.cloud.google.com/gemini/platform/models/capabilities/upscale-images)  
68. Promptable Visual Perception with Nano Banana 3 \- Google AI Studio, [https\://aistudio.google.com/learn/visual-perception-with-nano-banana-3](https://aistudio.google.com/learn/visual-perception-with-nano-banana-3)  
69. Google launches Nano Banana 3: splits any flat image into editable, [https\://www\.reddit.com/r/GeminiAI/comments/1yg2lvn/google\_launches\_nano\_banana\_3\_splits\_any\_flat/](https://www.reddit.com/r/GeminiAI/comments/1yg2lvn/google_launches_nano_banana_3_splits_any_flat/)  
70. Nano Banana 3 in Practice: Layer Decomposition, Editable SVGs, [https\://dev.to/codingcatdev/nano-banana-3-in-practice-layer-decomposition-editable-svgs-hard-masks-and-8k-on-the-gemini-2o1k](https://dev.to/codingcatdev/nano-banana-3-in-practice-layer-decomposition-editable-svgs-hard-masks-and-8k-on-the-gemini-2o1k)  
71. Nano Banana 3 Prompt Guide: Templates and Edits \| Pixel Dojo, [https\://pixeldojo.ai/guides/nano-banana-3-prompting-guide](https://pixeldojo.ai/guides/nano-banana-3-prompting-guide)  
72. Nano Banana 3 \- Model Card \- Google DeepMind, [https\://deepmind.google/models/model-cards/nano-banana-3/](https://deepmind.google/models/model-cards/nano-banana-3/)  
73. Nano Banana 3 Prompts: 33 Edits That Keep Your Image Intact, [https\://roo.beehiiv.com/p/nano-banana-3-prompts](https://roo.beehiiv.com/p/nano-banana-3-prompts)  
74. Nano Banana 3 Prompting Guide for Product Shots (2026) \| VidGuy, [https\://www\.vidguy.ai/blog/nano-banana-3-prompting-guide-product-shots](https://www.vidguy.ai/blog/nano-banana-3-prompting-guide-product-shots)  
75. Nano Banana 3 Prompting Guide for UGC (2026) \- VidGuy, [https\://www\.vidguy.ai/blog/nano-banana-3-prompting-guide-ugc](https://www.vidguy.ai/blog/nano-banana-3-prompting-guide-ugc)  
76. Nano Banana 3 \- Image \- Layer AI, [https\://layer.ai/models/google-nano-banana-3](https://layer.ai/models/google-nano-banana-3)  
77. Nano Banana 3: AI Image Generation, Editing and Layers in ComfyUI, [https\://docs.comfy.org/tutorials/partner-nodes/google/nano-banana-3](https://docs.comfy.org/tutorials/partner-nodes/google/nano-banana-3)  
78. Google Nano Banana 3: object edits and image layers \- DataNorth AI, [https\://datanorth.ai/news/nano-banana-3-layers-object-editing](https://datanorth.ai/news/nano-banana-3-layers-object-editing)  
79. Nano Banana 3 in Practice: Edit One Piece, Keep the Rest, [https\://rohitghumare.com/blog/nano-banana-3-in-practice/](https://rohitghumare.com/blog/nano-banana-3-in-practice/)  
80. Praktik terbaik pembuatan gambar Gemini \| Gemini platform, [https\://docs.cloud.google.com/gemini/platform/models/capabilities/gemini-image-generation-best-practices?hl=id](https://docs.cloud.google.com/gemini/platform/models/capabilities/gemini-image-generation-best-practices?hl=id)  
81. Google lança Nano Banana 3, IA que edita partes da imagem; veja como usar, [https\://exame.com/inteligencia-artificial/google-lanca-nano-banana-3-ia-que-edita-partes-da-imagem-veja-como-usar/](https://exame.com/inteligencia-artificial/google-lanca-nano-banana-3-ia-que-edita-partes-da-imagem-veja-como-usar/)  
82. Nano Banana 3 is rolling out globally! : r/singularity \- Reddit, [https\://www\.reddit.com/r/singularity/comments/1yg2e5q/nano\_banana\_3\_is\_rolling\_out\_globally/](https://www.reddit.com/r/singularity/comments/1yg2e5q/nano_banana_3_is_rolling_out_globally/)  
83. Nano Banana 3 is a Bummer VS 2.1 : r/GeminiAI \- Reddit, [https\://www\.reddit.com/r/GeminiAI/comments/1ygk5nx/nano\_banana\_3\_is\_a\_bummer\_vs\_21/](https://www.reddit.com/r/GeminiAI/comments/1ygk5nx/nano_banana_3_is_a_bummer_vs_21/)  
84. Google launches Nano Banana 3: splits any flat image into editable, [https\://www\.reddit.com/r/singularity/comments/1yg2jmq/google\_launches\_nano\_banana\_3\_splits\_any\_flat/](https://www.reddit.com/r/singularity/comments/1yg2jmq/google_launches_nano_banana_3_splits_any_flat/)  
85. " Nano Banana 3" is the worst, Bring back " Nano Banana Pro" for, [https\://discuss.ai.google.dev/t/nano-banana-3-is-the-worst-bring-back-nano-banana-pro-for-character-edit/211586](https://discuss.ai.google.dev/t/nano-banana-3-is-the-worst-bring-back-nano-banana-pro-for-character-edit/211586)  
86. Nano Banana 3 is very SFW : r/GeminiAI \- Reddit, [https\://www\.reddit.com/r/GeminiAI/comments/1ygl0i0/nano\_banana\_3\_is\_very\_sfw/](https://www.reddit.com/r/GeminiAI/comments/1ygl0i0/nano_banana_3_is_very_sfw/)  
87. NanoBanana 3 is far less realistic when it comes to human ... \- Reddit, [https\://www\.reddit.com/r/GeminiAI/comments/1yg9dcm/nanobanana\_3\_is\_far\_less\_realistic\_when\_it\_comes/](https://www.reddit.com/r/GeminiAI/comments/1yg9dcm/nanobanana_3_is_far_less_realistic_when_it_comes/)  
88. Nano Banana 3 seems great! : r/GeminiAI \- Reddit, [https\://www\.reddit.com/r/GeminiAI/comments/1yg3ixx/nano\_banana\_3\_seems\_great/](https://www.reddit.com/r/GeminiAI/comments/1yg3ixx/nano_banana_3_seems_great/)  
89. Share your most useful Antigravity skills & what they do!!! \- Reddit, [https\://www\.reddit.com/r/google\_antigravity/comments/1y4i69h/share\_your\_most\_useful\_antigravity\_skills\_what/](https://www.reddit.com/r/google_antigravity/comments/1y4i69h/share_your_most_useful_antigravity_skills_what/)  
90. 'Nano Banana 3 is atrocious' — Google's new AI image generator is, [https\://www\.techradar.com/ai-platforms-assistants/nano-banana-3-is-atrocious-googles-new-ai-image-generator-is-getting-a-kicking-on-reddit-so-i-tested-it-against-chatgpt-images-to-see-if-it-really-is-that-bad](https://www.techradar.com/ai-platforms-assistants/nano-banana-3-is-atrocious-googles-new-ai-image-generator-is-getting-a-kicking-on-reddit-so-i-tested-it-against-chatgpt-images-to-see-if-it-really-is-that-bad)  
91. What's the best skills have u installed in Antigravity & Why?? \- Reddit, [https\://www\.reddit.com/r/google\_antigravity/comments/1upl8at/whats\_the\_best\_skills\_have\_u\_installed\_in/](https://www.reddit.com/r/google_antigravity/comments/1upl8at/whats_the_best_skills_have_u_installed_in/)  
92. Gemini Image API Guide: Python Code, 3 Current Models, Pricing, [https\://blog.laozhang.ai/en/posts/gemini-image-api-guide-2026](https://blog.laozhang.ai/en/posts/gemini-image-api-guide-2026)

[image1]: <<BASE64_IMG>>

[image2]: <<BASE64_IMG>>

[image3]: <<BASE64_IMG>>