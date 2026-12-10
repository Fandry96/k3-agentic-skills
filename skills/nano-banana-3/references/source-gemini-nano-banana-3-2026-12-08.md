<!-- Verbatim source: Google Cloud / Gemini Platform Nano Banana 3 Model Reference & Developer Guide, provided by Principal on 2026-12-08 (conversation 3e214b26-f2e4-4992-bc98-2e7018a5a7e5, step 84). Body is untouched. -->

Gemini Nano Banana 3 

Gemini Nano Banana 3 is Google's flagship multimodal image generation and editing model on the Gemini platform. Nano Banana 3 supports output resolutions up to 8K (~67 MP), custom WIDTHxHEIGHT pixel dimensions, direct upsampling, binary mask editing, native RGBA transparency and layer decomposition, editable layered SVGs, and the stateful Interactions API.

Review these key behavioral specifications before integrating Nano Banana 3 (gemini-nano-banana-3):

Token limits: Supports up to 131,072 input tokens and 65,536 output tokens per request.
Resolutions and aspect ratios: Generates 1K (default), 2K, 4K, and 8K (~67 MP) images, plus custom WIDTHxHEIGHT dimensions from ~512x512 (~0.26 MP) to ~2048x2048 (~4.2 MP; aspect ratios from 1:8 to 8:1). When you omit aspectRatio on text-to-image requests, the model selects an aspect ratio from your prompt (falling back to 16:9 if unspecified); you can also request unlisted ratios between 1:8 and 8:1 in prompt text. On image edits, omitting aspectRatio preserves the input ratio for small in-place edits, whereas major scene changes might adjust it.
Global endpoint and security controls: Serves exclusively on the global endpoint (locations/global). Data residency and Customer-managed encryption keys (CMEK) aren't supported at launch.
Thinking and unsupported sampling parameters: thinkingConfig.includeThoughts defaults to false. Setting temperature, topP, topK, seed, logprobs, or responseLogprobs returns an HTTP 400 INVALID_ARGUMENT error.
Try in the studio View in the model garden Deploy example app Developer guide Pricing

Note: "Deploy example app" requires a Google Cloud project with billing and Gemini platform API enabled.
Model ID	gemini-nano-banana-3
Modalities	
description
Text
Input and output
photo
Image
Input and output
mic_off
Audio
Not supported
videocam
Video
Input only
Token limits	Context window	131,072
Maximum output tokens	65,536
Capabilities	
Thinking
Supported
System instructions
Supported
Structured output
Not supported
Context caching
Implicit context caching (in-memory)
Supported
RAG Engine
Not supported
Tuning
Not supported
Image generation
Image generation, Image generation from video input
Supported
Edit images
Edit images, Multi-turn image editing
Supported
Interleaved images and text
Supported
Direct upsampling
Supported
Binary mask editing
Supported
Transparent images and layers
Supported
Editable layered SVG
Supported
Content Credentials (C2PA)
Supported
Virtual try-on
Supported
Person generation
Supported
Tools	
Grounding
Google Search, Image search
Supported
Code execution
Not supported
Function calling
Not supported
URL context
Not supported
APIs	
GenerateContent API
Supported
Interactions API
Supported
Gemini Live API
Not supported
Count Tokens API
Supported
Chat Completions API
Not supported
Consumption options	
Provisioned Throughput
Supported
Batch inference
Supported
Pay-as-you-go
Standard PayGo, Priority PayGo
Supported
Deferred tier
Not supported
Fixed quota
Not supported
Input size limit	
GenerateContent API: 500 MiB compressed
Interactions API: 256 MiB compressed (synchronous or streaming); 9.75 MiB uncompressed (deferred, when background and store are true)
Interactions API URI limit	Up to 100 distinct Cloud Storage (gs://) URIs per request across all modalities on the Interactions API, including URIs carried forward from earlier turns using previous_interaction_id.
Technical specifications
Image
Maximum images per prompt: 14 recommended (hard limit of 14 for direct upsampling and in the console)
Maximum inline part size (GenerateContent API): 256 MB
Maximum file size per file from Cloud Storage: 2 GiB minus 500 KiB
Maximum file size per file from public HTTP or HTTPS URLs: 15 MiB
Maximum file size per file for direct local uploads in the console: 7 MiB inline (up to 50 MiB staged to Cloud Storage)
Maximum file size per file for Google Drive imports in the console: 7 MB (10 MB total)
Maximum number of output images per prompt: Limited to 65,536 output tokens
Supported aspect ratios: 1:1, 3:2, 2:3, 3:4, 1:4, 4:1, 4:3, 4:5, 5:4, 1:8, 8:1, 9:16, 16:9, 21:9
Supported resolutions: 1K (default), 2K, 4K, 8K (~67 MP), custom WxH (~512x512 to ~2048x2048, ~0.26 MP to ~4.2 MP, aspect ratio 1:8 to 8:1, API and SDK only)
Supported output formats: PNG, JPEG (layered SVG image/svg+xml when task is SVG_LAYERING)
Supported MIME types:
image/png, image/jpeg, image/webp, image/heic, image/heif
Text
Maximum number of files per prompt: As supported by the 131,072-token context window
Maximum number of pages per file: As supported by the 131,072-token context window
Maximum inline part size (GenerateContent API): 256 MB
Maximum file size per file from Cloud Storage: 2 GiB minus 500 KiB
Maximum file size per file from public HTTP or HTTPS URLs: 15 MiB
Maximum file size per file for direct local uploads in the console: 7 MiB inline (up to 50 MiB staged to Cloud Storage)
Maximum file size per file for Google Drive imports in the console: 7 MB (10 MB total)
Supported MIME types:
application/pdf, text/plain
Video
Maximum number of input video files per prompt: 10
Maximum YouTube URLs per prompt: 1
Maximum video length (without audio): As supported by the 131,072-token context window (approximately 25 minutes)
Maximum inline part size (GenerateContent API): 256 MB
Maximum file size per file from Cloud Storage: 2 GiB minus 500 KiB
Maximum file size per file from public HTTP or HTTPS URLs: 15 MiB
Supported MIME types:
video/x-flv, video/quicktime, video/mpeg, video/mpegs, video/mpg, video/mp4, video/webm, video/wmv, video/3gpp
Parameter defaults
candidateCount: 1
Temperature, topP, topK, seed, logprobs: Not supported
Supported regions	
Model availability

Global: global
Provisioned Throughput

Global: global
Standard PayGo

Global: global
Priority PayGo

Global: global
Versions	
gemini-nano-banana-3
Launch stage: GA
Release date: December 8, 2026
Security controls	Online prediction	
Data residency
CMEK
VPC-SC
AXT
Context caching	
Data residency
CMEK
VPC-SC
AXT
See Security controls for more information.
Image generation specifications
Nano Banana 3 meters output images by resolution tier and meters multimodal inputs according to the configured mediaResolution level. For current list pricing across text, thinking, image, and video modalities, see Model Garden pricing.

Output image tokens and multi-layer billing
Output image token consumption depends on the rendered resolution tier. PNG and JPEG outputs consume the same token count at each resolution tier. Custom WIDTHxHEIGHT outputs and sub-1K native edits up to ~1024x1024 (~1 MP) bill at the 1K tier; larger custom outputs up to ~2048x2048 (~4.2 MP) bill at the 2K tier.

Output resolution tier	Approximate area	Output image tokens	Recommended use
1K (default)	~1 MP	1,120	Fast iterations, drafts, thumbnails, and standard generation
2K	~4 MP	1,680	Dense text, multilingual typography, UI mockups, and fine textures
4K	~16 MP	3,780	Commercial marketing assets, print layouts, and hero visuals
8K	~67 MP	11,340	Large-format, architectural, and ultra-high-resolution renders
The following output image billing rules apply to multi-layer and upsampling responses:

Raster layer decomposition: Layer decomposition generates multiple individual images. Each layer (the inpainted background plate and each transparent RGBA foreground layer) is billed as a separate image at its rendered resolution tier. For example, 4 layers at 2K (1 background plate and 3 foreground layers) consume 4 × 1,680 = 6,720 output image tokens.
Editable layered SVG (task = "SVG_LAYERING"): Each active-turn generated raster layer embedded in the SVG bills separately at its rendered resolution tier. The flattened composite PNG preview is included at no charge (0 output image tokens, including when SVG assembly fails). Unchanged user-uploaded images embedded as-is and pure-vector SVGs incur 0 output image tokens, whereas SVG XML and text markup bill as output text and thinking tokens.
Direct upsampling (task = "UPSCALE"): Each upscaled image bills at its actual rendered output resolution tier, with 0 thinking tokens billed. For example, an image upscaled to 2048x2048 bills at the 2K tier (1,680 output image tokens).
Additional charges apply for input and output tokens from text, thinking, internal tool calls, and video modalities.

Input media resolution token budgets
You can control per-item input token consumption using mediaResolution. Document and PDF pages are metered under the image input modality across all resolution levels.

Input modality	LOW	MEDIUM	HIGH	ULTRA_HIGH
Image (per image)	70	280	1,120 (default)	2,240
Video (per frame at 1 FPS)	70 (default)	70	280	280
Document or PDF (per page)	1,120	1,120	1,120	1,120 Develop with Gemini Nano Banana 3 

You can build production image generation, soft-mask and binary mask editing, native RGBA transparency and layer decomposition, direct upsampling, and editable layered SVG workflows with Gemini Nano Banana 3 on the Gemini platform. This document helps you configure authentication, generate your first image, choose resolutions, thinking levels, and workflows, and migrate existing applications from earlier Gemini image models.

Review these key capabilities to decide whether Nano Banana 3 fits your workload:

Global endpoint only: Send all requests to locations/global using model ID gemini-nano-banana-3. Regional and multi-region endpoints return HTTP 404 NOT_FOUND.
Resolutions up to 8K (~67 MP) and custom dimensions: Generate 1K (default), 2K, 4K, or 8K (~67 MP) images, or request custom WIDTHxHEIGHT pixel dimensions (~512x512 to ~2048x2048, ~4.2 MP) through the API and SDK.
Expanded token budget and multimodal inputs: Process up to 131,072 input tokens and generate up to 65,536 output tokens per request. Combine up to 14 reference images with video inputs, PDF documents, and prompt-driven HEX color codes for brand and identity consistency.
Specialized editing and layered outputs: Run direct upsampling (task = "UPSCALE"), apply soft-mask sketch or binary PNG mask editing (up to 2K), create native RGBA transparent cutouts and decomposed raster layers, or generate editable layered SVGs (task = "SVG_LAYERING"; defaults to 2K and caps embedded raster layers at 2K maximum).
Stateless and stateful APIs: Use generateContent for direct request-response calls, or use the Interactions API for server-managed multi-turn sessions, asynchronous background execution, and direct Cloud Storage output.
How it fits in the Gemini family
Gemini Nano Banana 3 is the primary Gemini image model for high-precision visual creation, typography, multi-turn editing, direct upsampling, and layered graphic workflows. The following table compares core specifications across Nano Banana 3, Gemini Nano Banana 2.1, and Gemini 3 Pro Image:

Gemini Nano Banana 3	Gemini Nano Banana 2.1	Gemini 3 Pro Image
Model ID	gemini-nano-banana-3	gemini-nano-banana-2.1	gemini-3-pro-image
Launch stage	GA	GA	GA
Input types	Text, Image, Video	Text, Image, Video	Text, Image
Output type(s)	Text, Image	Text, Image	Text, Image
Context window	131,072	131,072	65,536
Maximum output token length	65,536	32,768	32,768
Supported regions	Global	Global	Global
Supported thinking levels	MINIMAL, MEDIUM, HIGH
(Default: MEDIUM)	MINIMAL, MEDIUM, HIGH
(Default: MEDIUM)	HIGH
(Default: HIGH)
Primary focus	8K generation, direct upsampling, binary masks, RGBA layers, and SVGs	High-volume multimodal image generation and editing up to 4K	Studio-quality image generation and typography up to 4K
For full model specifications, token schedules, and security controls, see the Nano Banana 3 model reference.

Before you begin
Complete these prerequisite steps in your Google Cloud project before sending requests to Nano Banana 3.

To run the commands on this page, set up the gcloud CLI in one of the following development environments:

Cloud Shell
Local shell
To use an online terminal with the gcloud CLI already set up, activate Cloud Shell:

Activate Cloud Shell on this page

At the bottom of this page, a Cloud Shell session starts and displays a command-line prompt. It can take a few seconds for the session to initialize.

Create or select a Google Cloud project.

Roles required to select or create a project

Note: If you don't plan to keep the resources that you create in this procedure, create a project instead of selecting an existing project. After you finish these steps, you can delete the project, removing all resources associated with the project.
Create a Google Cloud project:


gcloud projects create PROJECT_ID
Replace PROJECT_ID with a name for the Google Cloud project you are creating.

Select the Google Cloud project that you created:


gcloud config set project PROJECT_ID
Replace PROJECT_ID with your Google Cloud project name.

If you're using an existing project for this guide, verify that you have the permissions required to complete this guide. If you created a new project, then you already have the required permissions.

Verify that billing is enabled for your Google Cloud project.

Enable the Gemini platform API, if it is not already enabled:

Roles required to enable APIs


gcloud services enable aiplatform.googleapis.com
If you're using a local shell, then create local authentication credentials for your user account:


gcloud auth application-default login
You don't need to do this if you're using Cloud Shell.

If an authentication error is returned, and you are using an external identity provider (IdP), confirm that you have signed in to the gcloud CLI with your federated identity.

Required roles
To get the permissions that you need to send image requests and manage Cloud Storage inputs and outputs with Nano Banana 3, ask your administrator to grant you the following IAM roles:

Send inference requests:
Agent Platform User (roles/aiplatform.user) on your Google Cloud project
Service Usage Consumer (roles/serviceusage.serviceUsageConsumer) on your Google Cloud project
Write generated images directly to Cloud Storage: Storage Object Creator (roles/storage.objectCreator) on your destination Cloud Storage bucket
Read input images from Cloud Storage: Storage Object Viewer (roles/storage.objectViewer) on your input Cloud Storage bucket
For more information about granting roles, see Manage access to projects, folders, and organizations.

You might also be able to get the required permissions through custom roles or other predefined roles.

When your requests read or write Cloud Storage (gs://) URIs, each operation checks a specific runtime identity. Grant bucket roles strictly to the required principal for each operation:

Operation	Runtime identity	Required Cloud Storage IAM role
GenerateContent API Cloud Storage input reads (fileData.fileUri)	The Gemini platform service agent (or your configured custom service account)	roles/storage.objectViewer on the input bucket
Interactions API Cloud Storage input reads (input[].content[].uri)	Both the calling principal (preflight check) and the Gemini platform service agent	roles/storage.objectViewer granted to both principals on the input bucket
Cloud Storage output writes (outputConfig.outputUriPrefix or response_format.gcs_uri)	Calling principal only (never the Gemini platform service agent; preserves VPC Service Controls perimeters)	roles/storage.objectCreator (or roles/storage.objectUser) on the output bucket
Install the SDK
Install or upgrade the Google Gen AI SDK for Python before running SDK samples. Nano Banana 3 features (ImageConfig.background, ImageConfig.task, Part.image_metadata, and Interactions API image fields) require google-genai version 3.8.0 or later.


pip install --upgrade google-genai
Note: When restricting people generation in Python with types.ImageConfig, pass person_generation="ALLOW_NONE" as a string literal rather than a legacy enum alias (types.PersonGeneration doesn't define ALLOW_NONE).
Generate your first image
You can generate an image with Nano Banana 3 by using the Google Cloud console, Python, or REST. All requests run against the global endpoint (locations/global). When imageSize is omitted, Nano Banana 3 defaults to a 1K ceiling; select 2K for dense text or fine texture. Inference requests aren't supported in the Google Cloud CLI or Terraform.

Console
Python
REST
Use the studio to test prompts and inspect generated outputs interactively.

In the Google Cloud console, go to the Studio page.
Go to Studio

In the Model selector, select Nano Banana 3.
Optional: Configure image settings in model settings:
If the Output resolution selector is displayed, choose 1K, 2K (recommended for dense text or fine texture), 4K, or 8K (custom pixel dimensions are available through the API and SDK only).
If you select 8K, a warning might appear for Output directory. If the Output directory picker is displayed, choose a Cloud Storage bucket path for reliable delivery of large output assets.
If the Output format selector is displayed, choose Auto, PNG, or JPEG.
If the Background selector is displayed, choose Auto, Opaque, or Transparent. Choosing Transparent switches the format to PNG and disables JPEG.
If the Person generation or Prominent people selectors are displayed, choose the policy that matches your application requirements.
Enter a prompt in the prompt box and click Submit.
Verify that the generated image appears in the response pane. If you configured a Cloud Storage output directory, verify that the output object appears in your destination bucket.
Optional: To view equivalent request code, click Get code. If the API selector menu displays multiple API options, switch between GenerateContent and Interactions API.
If a request returns 401 UNAUTHENTICATED, refresh your credentials by running gcloud auth application-default login (SDK) or gcloud auth login (REST). If a request returns 403 PERMISSION_DENIED when writing to Cloud Storage, confirm that the calling principal holds roles/storage.objectCreator on the destination bucket.

Choose image resolution and dimensions
You can select a resolution tier or custom pixel size to balance image detail, payload size, and token cost. Supported preset aspect ratios are 1:1, 1:4, 4:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9, 1:8, and 8:1, and you can also request unlisted ratios between 1:8 and 8:1 in your text prompt. When you omit aspectRatio on a text-to-image request, Nano Banana 3 selects an aspect ratio from your prompt (which can vary across runs, falling back to 16:9 if unspecified). On image edits, omitting aspectRatio preserves the input ratio for small in-place edits, whereas major scene changes might adjust it.

imageSize value	Behavior and limits	Recommended use
Omitted	Defaults to a 1K ceiling for text-to-image generations; unmasked edits of sub-1K images keep their native resolution.	Fast drafts and low-cost prototyping.
1K	Generates images at roughly 1 megapixel across all 14 supported aspect ratios.	Web thumbnails and rapid iteration.
2K	Generates images at roughly 4 megapixels across all 14 supported aspect ratios.	Dense typography, UI mockups, and fine scene details.
4K	Generates images at roughly 16 megapixels across all 14 supported aspect ratios.	Hero banners, print layouts, and product photography.
8K	Generates images at roughly 67 megapixels. Full 8K RGBA PNGs can reach 80 to 155 MB and take several minutes. Configure outputConfig.outputUriPrefix (or gcs_uri) or use streamGenerateContent with at least a 300-second client timeout.	Large-format display assets and archival renders.
WIDTHxHEIGHT	Positive integer dimensions from ~512x512 (~0.26 MP) to ~2048x2048 (~4.2 MP; aspect ratio 1:8 to 8:1). Mutually exclusive with aspectRatio. API and SDK only; not available in the studio.	Fixed-size ad units, social banners, and UI slots.
For the complete 14-aspect-ratio dimensions table, token counts, and Cloud Storage IAM setup, see Generate images with Gemini.

Choose an image workflow
Nano Banana 3 supports specialized editing and output modes beyond standard image generation. Use the following table to choose the right capability guide for your task.

Goal	Key configuration	Capability guide
Generate images or interleaved text and images from prompts (with up to 14 reference images, video or PDF inputs, and HEX color control)	Omit imageConfig.task	Generate images with Gemini
Edit images in single-turn or multi-turn conversations, including soft-mask or sketch-guided edits	Pass source images with editing instructions	Edit images with Gemini
Upscale images to 2K, 4K, or 8K without altering scene layout	imageConfig.task = "UPSCALE"	Upscale images with Gemini
Edit localized regions with fine-grained bounded control while strongly preserving unmasked areas	BASE_IMAGE and binary PNG MASK (up to 2K)	Edit images with binary masks
Create native RGBA cutouts or decompose scenes into movable transparent raster layers	imageConfig.background = "TRANSPARENT" with PNG output (or prompt-driven layer decomposition)	Generate transparent images and layers with Gemini
Generate layered SVGs with editable text and embedded raster layers	imageConfig.task = "SVG_LAYERING" (defaults to 2K; embedded raster layers cap at 2K maximum)	Generate editable layered SVGs with Gemini
Thinking levels
You can control reasoning depth by setting generationConfig.thinkingConfig.thinkingLevel (thinking_config.thinking_level in Python). By default, thinkingConfig.includeThoughts (include_thoughts) is false, so thought summaries aren't returned unless you explicitly enable them.

Choose a thinking level based on your latency and quality requirements:

MINIMAL: Applies brief internal planning with the lowest latency and thinking-token cost. Use MINIMAL for rapid drafts, straightforward edits, and tight background preservation.
MEDIUM (default): Balances planning depth, latency, and cost for everyday text-to-image generation and multi-turn editing.
HIGH: Uses deeper internal planning with the highest latency and thinking-token cost. Use HIGH for dense multilingual typography, complex multi-object layouts, multi-reference compositions, and aligned raster layer decomposition.
Direct upsampling (imageConfig.task = "UPSCALE") accepts and ignores thinkingLevel, with 0 thinking tokens billed. For complete thinking configuration details and multi-turn thought signatures, see Thinking.

Migrate to Nano Banana 3
Before upgrading applications from Gemini Nano Banana 2.1, Gemini 3.1 Flash Image, or Gemini 3 Pro Image to gemini-nano-banana-3, update your integration for these behavioral changes:

Switch to the global endpoint: Replace regional or multi-region endpoints with locations/global (location="global" in the SDK). Calling a regional endpoint returns HTTP 404 NOT_FOUND.
Keep multi-turn sessions on one model: Don't mix models inside a single multi-turn conversation history. When switching models, start a fresh turn and pass the rendered image as input.
Use Google Cloud project credentials: Authenticate with Application Default Credentials (ADC) or OAuth tokens (enterprise=True in the SDK). Express mode API keys aren't supported for Nano Banana 3.
Select 2K for dense text and fine detail: When imageSize is omitted, Nano Banana 3 defaults to a 1K ceiling. Set imageSize to 2K for dense typography, UI mockups, and fine textures.
Specify aspectRatio for deterministic outputs: Omitting aspectRatio lets Nano Banana 3 pick a ratio from the prompt on text-to-image requests (falling back to 16:9), whereas major scene edits might shift the input frame. Pass an explicit ratio such as "1:1" whenever your application requires a fixed aspect ratio.
Review thinking defaults and input mediaResolution budgets: Nano Banana 3 defaults to MEDIUM thinking with includeThoughts set to false (by contrast, Gemini 3 Pro Image runs HIGH thinking and returns thought summaries by default). Input images default to HIGH mediaResolution (media_resolution in Python, 1,120 tokens per image); lower mediaResolution to MEDIUM (280 tokens) or LOW (70 tokens) to reduce input token budgets.
Adopt direct upsampling and Cloud Storage output: Replace prompt-based upscaling with imageConfig.task = "UPSCALE", and configure outputConfig.outputUriPrefix (or response_format.gcs_uri on the Interactions API) for 4K and 8K pipelines.
Remove unsupported sampling parameters: Remove temperature, topP, topK, seed, logprobs, and responseLogprobs from request payloads. Passing these parameters returns HTTP 400 INVALID_ARGUMENT.
Account for the 65,536-token output ceiling: Update response buffers if your application previously assumed a 32,768-token limit. Both unary and streaming Interactions API requests support up to 65,536 output tokens; use background=true and store=true for long-running generations.
Keep reference images at 14 or fewer: Supply at most 14 reference images per prompt for consistent fidelity (direct upsampling and the studio enforce a strict 14-image ceiling).
Remove unsupported tools: Remove urlContext and custom functionDeclarations tool entries, which aren't supported on Nano Banana 3. Grounding with Google Search and Google Image Search remain opt-in tools.
Verify Cloud Storage IAM roles: Grant roles/storage.objectCreator to the calling principal on destination output buckets, and grant roles/storage.objectViewer to both the calling principal and the Gemini platform service agent on Interactions API input buckets.
