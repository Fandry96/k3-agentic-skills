<!-- Source: Gemini API Reference page pasted by user on 2026-12-09. Body extracted verbatim from conversation transcript. Do not edit body. -->

Skip to main content
Docs
API reference
Gemini API reference
The Gemini API provides unary REST, streaming, and real-time WebSocket endpoints for Gemini models and managed agents. Start new projects with the Interactions API, or follow the Get started guide to send your first request.
For client libraries and editor tooling, see SDK references, Gemini API libraries, Gemini API CLI, or Coding agent setup.
The latest Gemini API SDKs default to API version v1. Some features, such as the Live API and speech generation, are only available in v1beta. See API versions.

Base URL and authentication 
To authenticate, pass your API key in the x-goog-api-key header (or set GEMINI_API_KEY when using an SDK).

To call an endpoint, send HTTPS requests to https://generativelanguage.googleapis.com/{version}/{endpoint} using v1beta or v1.

Setting	Value
Base URL	https://generativelanguage.googleapis.com
WebSocket	wss://generativelanguage.googleapis.com/ws/...
Authentication	x-goog-api-key: $GEMINI_API_KEY
Versions	v1beta (new features and agents), v1 (stable)

REST
Agents
curl -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-3.8-flash",
    "input": "Explain how TCP congestion control works in two sentences."
  }'
API endpoints 
Start with a core surface below, browse endpoints by category, or view every REST operation on one page in All methods.
Interactions API
POST /v1beta/interactions
Default endpoint for text, multimodal prompts, thinking, tools, stateful turns, and agents.
Live and Live Music
WSS BidiGenerate*
Low-latency WebSocket sessions for real-time voice and video. Live Music shuts down on December 15, 2026.
Agents and automation
POST /v1beta/agents
Configure reusable agents, provision sandboxes, schedule cron runs, and register webhooks.
All REST methods
/api-reference/all-methods
Single-page index of every REST operation across all Gemini API services.
Core and real-time
Agents and automation
Data, audio, and scale
Legacy (generateContent)
API	Endpoint	Description
Interactions API	
POST
 /v1beta/interactions	Text, multimodal prompts, thinking, tools, stateful turns, background jobs, and SSE streaming.
Live API	
WSS
 BidiGenerateContent	Low-latency WebSocket session for bidirectional voice, video, and tool calling.
Live Music API (Deprecated)	
WSS
 BidiGenerateMusic	Deprecated WebSocket session for real-time instrumental music with Lyria RealTime. The Live Music API shuts down on December 15, 2026, with no automatic rerouting. See Deprecations.
Models API	
GET
 /v1beta/models	List models, inspect token limits, or run media predictions (predict, predictLongRunning).
SDK references 
Generated client, method, and type documentation for the official Google GenAI SDKs.
Python
pip install google-genai
Reference for the google-genai Python SDK, including sync and async clients.
TypeScript and JavaScript
npm install @google/genai
Reference for the @google/genai SDK for Node.js and TypeScript.
Go
go get google.golang.org/genai
Package reference for google.golang.org/genai on pkg.go.dev.
Java
com.google.genai:google-genai
Javadoc reference for the com.google.genai Java SDK.
C# (.NET)
dotnet add package Google.GenAI
Reference for the Google.GenAI .NET SDK.
Installation and migration
/docs/libraries
Install SDK packages, configure environment variables, or migrate from legacy libraries.
Chat with Gemini developers on Google AI Forum
Check out our changelog
LLM? Read llms.txt
View page in Markdown
Was this helpful?
Terms | Privacy | Documentation policy
           
Skip to main content
