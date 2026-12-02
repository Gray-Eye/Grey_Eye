# Fallback Architecture

## Overview

When OpenCode fails (API unreachable, provider error, network down), the system falls back through a 5-tier priority chain automatically — no manual intervention required. Each tier is tried in order; the first successful response is returned.

## Why

OpenCode depends on a primary LLM provider. If that provider is unavailable (outage, rate limit, network partition), the entire workflow stops. This system ensures continuity by cascading through progressively more resilient fallback providers, landing on a fully local model as the last resort.

## Tier Priority Chain

| Tier | Provider | Type | Dependencies | Latency Target |
|------|----------|------|-------------|----------------|
| 1 | **Zen OpenCode Free** (DeepSeek V4 Flash) | Cloud (primary) | API key, internet | <5s |
| 2 | **Ollama Cloud** | Cloud | API key, internet | <10s |
| 3 | **Gemini** | Cloud | API key, internet | <10s |
| 4 | **OpenRouter free models** | Cloud | API key, internet | <15s |
| 5 | **Ollama Local** | Local (last resort) | Ollama daemon | <30s (model load) |

Routing order: **1 → 2 → 3 → 4 → 5** (sequential, no skipping).

## Detection Triggers

OpenCode signals "error" through one of these conditions. The router intercepts at the proxy layer before OpenCode itself throws an unhandled exception.

### HTTP-Level Errors
- **4xx responses**: `401 Unauthorized`, `403 Forbidden`, `429 Too Many Requests` (rate limit)
- **5xx responses**: `500 Internal Server Error`, `502 Bad Gateway`, `503 Service Unavailable`

### Network-Level Errors
- **Connection refused** — Remote host is down or blocking
- **DNS resolution failure** — Domain cannot be resolved
- **Timeout** — Request exceeds per-tier timeout threshold
- **SSL/TLS errors** — Certificate validation failure

### Provider-Specific Errors
- **Rate limit exceeded** — Provider returns `X-RateLimit-Reset` or equivalent
- **Quota exhausted** — Billing/credit limits reached (OpenRouter, Gemini)
- **Model overloaded** — Provider's model is at capacity
- **Content filtered** — Request flagged by provider safety filters

### Detection Points in the Call Chain

```
OpenCode → [Proxy / Router] → [Tier Provider]
               │
               ├─ HTTP status check
               ├─ Response time monitor
               ├─ Error code matcher
               └─ Connection health check
```

## Routing Layer

The router acts as a local proxy that intercepts OpenCode's API calls and manages the fallback chain.

### Request Flow

```
1. OpenCode sends request to local proxy (127.0.0.1:{PORT})
2. Router receives request, logs it
3. Router tests Tier 1 reachability (quick health check)
4. If Tier 1 reachable → forward request → return response
5. If Tier 1 fails → log failure with reason → try Tier 2
6. Repeat for Tiers 2, 3, 4
7. If all cloud tiers fail → forward to local Ollama (Tier 5)
8. If Tier 5 also fails → return comprehensive error
```

### Proxy Mode Integration

The router can operate in two modes:

| Mode | Description | Use Case |
|------|-------------|----------|
| **Proxy** | Listens on localhost, intercepts OpenCode API calls | Production use |
| **CLI** | One-shot routing of a single prompt | Testing, debugging |

### Timeout per Tier

| Tier | Timeout | Rationale |
|------|---------|-----------|
| 1 (Zen) | 30s | Primary provider, generous window |
| 2 (Ollama Cloud) | 20s | Cloud API, faster response expected |
| 3 (Gemini) | 20s | Same as Tier 2 |
| 4 (OpenRouter free) | 30s | Free tiers can be slower |
| 5 (Ollama Local) | 60s | Model may need loading from disk |

## Error Conditions per Tier

### Tier 1 — Zen OpenCode Free
- **Activation**: OpenCode primary provider returns any error
- **Common causes**: Provider outage, network partition, API key rotation
- **Retry behavior**: 1 retry before falling through

### Tier 2 — Ollama Cloud
- **Activation**: Tier 1 unreachable or errors
- **Common causes**: API key expired, cloud service degraded
- **Retry behavior**: 1 retry before falling through

### Tier 3 — Gemini
- **Activation**: Tiers 1 and 2 unreachable
- **Common causes**: Quota exhausted, model not available in region
- **Retry behavior**: No retry (Gemini is midpoint, fast fallthrough)

### Tier 4 — OpenRouter free models
- **Activation**: Tiers 1-3 unreachable
- **Common causes**: Free model rate limited, insufficient credits
- **Retry behavior**: 1 retry (free tiers are unreliable)

### Tier 5 — Ollama Local
- **Activation**: All cloud providers failed
- **Common causes**: Ollama daemon not running, model not pulled
- **Retry behavior**: 2 retries with model-load wait
- **Special handling**: If model is not loaded, attempt `ollama pull <model>`

## Reachability Check per Tier

Each tier has a lightweight health check that runs before attempting a full request.

### Tier 1 — Zen OpenCode Free
```bash
# Check: Can we reach the OpenCode API endpoint?
curl -s -o /dev/null -w "%{http_code}" https://api.opencode.ai/health
# Expected: 200
```

### Tier 2 — Ollama Cloud
```bash
# Check: Can we reach Ollama Cloud?
curl -s -o /dev/null -w "%{http_code}" https://api.ollama.cloud/api/health
# Expected: 200
```

### Tier 3 — Gemini
```bash
# Check: Can we reach Gemini API?
curl -s -o /dev/null -w "%{http_code}" https://generativelanguage.googleapis.com/v1/models
# Expected: 200 or 400 (API key required is OK — means endpoint is live)
```

### Tier 4 — OpenRouter
```bash
# Check: Can we reach OpenRouter?
curl -s -o /dev/null -w "%{http_code}" https://openrouter.ai/api/v1/auth/key
# Expected: 200 or 401 (401 means endpoint is live, auth is separate)
```

### Tier 5 — Ollama Local
```bash
# Check: Is Ollama daemon running?
curl -s -o /dev/null -w "%{http_code}" http://localhost:11434/api/tags
# Expected: 200

# Check: Is the code model pulled?
curl -s http://localhost:11434/api/tags | python -c "import sys,json; models=[m['name'] for m in json.load(sys.stdin)['models']]; print('deepseek-coder:6.7b' in models)"
# Expected: true
```

### OS-Level Reachability (Fast Pre-check)

Before HTTP checks, the router performs a fast socket-level check:

| Tier | Host | Port | Protocol |
|------|------|------|----------|
| 1 | api.opencode.ai | 443 | TCP |
| 2 | api.ollama.cloud | 443 | TCP |
| 3 | generativelanguage.googleapis.com | 443 | TCP |
| 4 | openrouter.ai | 443 | TCP |
| 5 | localhost | 11434 | TCP |

## Ollama Local Configuration

### Model Selection

- **Model**: `deepseek-coder:6.7b` (quantized for consumer hardware)
- **Fallback model**: `codellama:7b` (if deepseek-coder unavailable)
- **Persona**: Agentic code assistant

### Agentic Code Persona

When routing to Ollama Local, the system prepends a system prompt that establishes the agentic code persona:

```
You are a senior software engineer with deep expertise in system design,
architecture, and implementation. You write clean, correct, well-structured
code. You reason step-by-step before coding. You prefer simple solutions
over clever ones. You check your own work for edge cases.

Capabilities:
- Design and implement software architectures
- Write, debug, and refactor code in any language
- Explain technical concepts clearly
- Review code for bugs, security issues, and performance problems
- Follow existing codebase conventions

Response style: direct, precise, technical. Use code blocks.
```

### Technical Specs

| Parameter | Value |
|-----------|-------|
| Port | 11434 |
| Endpoint | `http://localhost:11434/v1/chat/completions` |
| API format | OpenAI-compatible (Ollama built-in) |
| Context window | 16K tokens (deepseek-coder:6.7b) |
| Temperature | 0.2 (code generation), 0.7 (analysis) |
| Model load timeout | 30s |

### Persona Script

The persona is applied by prepending the system prompt to every request sent to the local model. This is handled by the router at `fallback-router.py:PersonaManager`.

```python
AGENTIC_CODE_SYSTEM_PROMPT = """You are a senior software engineer ..."""
```

## Logging & Monitoring

### Router Log (`router.log`)

Every routing attempt is logged with these fields:

| Field | Example |
|-------|---------|
| Timestamp | `2026-06-19T14:30:00Z` |
| Provider | `ollama-cloud` |
| Status | `success` / `fail` / `skip` |
| Latency | `2.34s` |
| Error | `HTTP 503: Service Unavailable` |
| Attempt | `2` (retry count) |

### Log Format

```
2026-06-19T14:30:00Z | tier=1 | provider=zen-opencode | status=success | latency=1.23s | attempt=1
2026-06-19T14:30:05Z | tier=2 | provider=ollama-cloud | status=fail | latency=21.5s | error="Connection refused"
2026-06-19T14:30:06Z | tier=3 | provider=gemini | status=success | latency=3.45s | attempt=2
```

## Testing Strategy

### Mock Mode

The router includes a `--mock` flag that simulates all 5 tiers using local responses instead of real API calls.

| Mock Mode | Behavior |
|-----------|----------|
| `--mock all-pass` | All tiers return success (default) |
| `--mock tier1-fail` | Tier 1 fails, rest pass |
| `--mock tier12-fail` | Tiers 1-2 fail, rest pass |
| `--mock all-fail` | All tiers fail (test error handling) |
| `--mock tier5-only` | Only Tier 5 (local) succeeds |

**CRITICAL**: Never test by overloading real API providers. Always use `--mock` for development and CI testing.

### Mock Proxy Server

For integration testing, a lightweight mock proxy (`mock-proxy.py`) can simulate specific HTTP error codes per tier:

```bash
# Simulate Tier 1 returning 429 (rate limit)
python mock-proxy.py --tier 1 --status 429

# Simulate Tier 2 being unreachable (timeout)
python mock-proxy.py --tier 2 --timeout
```

## Security Considerations

- **API keys** stored in `Provider_API.txt` (gitignored)
- **No key logging**: Router never writes API keys to logs
- **Local isolation**: Tier 5 runs entirely on localhost, no data leaves the machine
- **Request validation**: Router validates response format before returning to OpenCode

## Future Considerations

- **Parallel probing**: Proactively test next tier while current tier is processing (reduces fallback latency)
- **Circuit breaker**: After N failures for a tier, skip it for a cooling period
- **Tier weighting**: Learn which tiers are most reliable based on historical success rates
- **Notification**: Alert user when falling back to Tier 5 (local model)
