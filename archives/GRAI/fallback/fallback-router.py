#!/usr/bin/env python3
"""Fallback router for OpenCode — 5-tier priority chain.

Routes API calls through a sequential fallback chain:
  1. Zen OpenCode Free (primary)
  2. Ollama Cloud
  3. Gemini
  4. OpenRouter free models
  5. Ollama Local (agentic code persona)

Usage:
    # Test all tiers in mock mode:
    python fallback-router.py --mock all-pass

    # Simulate specific failures:
    python fallback-router.py --mock tier1-fail
    python fallback-router.py --mock tier12-fail
    python fallback-router.py --mock all-fail

    # Run a single prompt through the chain:
    python fallback-router.py --prompt "Hello, world"
"""

import json
import logging
import time
import sys
import os
from dataclasses import dataclass
from typing import Optional
from datetime import datetime, timezone
from urllib.parse import urlparse
import urllib.request
import urllib.error
import socket


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "router.log")
PROVIDER_API_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "Provider_API.txt",
)

AGENTIC_CODE_SYSTEM_PROMPT = (
    "You are a senior software engineer with deep expertise in system design, "
    "architecture, and implementation. You write clean, correct, well-structured "
    "code. You reason step-by-step before coding. You prefer simple solutions "
    "over clever ones. You check your own work for edge cases.\n\n"
    "Capabilities:\n"
    "- Design and implement software architectures\n"
    "- Write, debug, and refactor code in any language\n"
    "- Explain technical concepts clearly\n"
    "- Review code for bugs, security issues, and performance problems\n"
    "- Follow existing codebase conventions\n\n"
    "Response style: direct, precise, technical. Use code blocks."
)

MOCK_RESPONSES = {
    "zen-opencode": {
        "success": {
            "provider": "zen-opencode",
            "model": "deepseek-v4-flash",
            "choices": [{"message": {"content": "[MOCK Zen OpenCode] Response: Hello from Tier 1"}}],
        }
    },
    "ollama-cloud": {
        "success": {
            "provider": "ollama-cloud",
            "model": "llama3-70b",
            "choices": [{"message": {"content": "[MOCK Ollama Cloud] Response: Hello from Tier 2"}}],
        }
    },
    "gemini": {
        "success": {
            "provider": "gemini",
            "model": "gemini-2.0-flash",
            "choices": [{"message": {"content": "[MOCK Gemini] Response: Hello from Tier 3"}}],
        }
    },
    "openrouter": {
        "success": {
            "provider": "openrouter",
            "model": "mixtral-8x7b-instruct",
            "choices": [{"message": {"content": "[MOCK OpenRouter] Response: Hello from Tier 4"}}],
        }
    },
    "ollama-local": {
        "success": {
            "provider": "ollama-local",
            "model": "deepseek-coder:6.7b",
            "choices": [{"message": {"content": "[MOCK Ollama Local] Response: Hello from Tier 5 (agentic code)"}}],
        }
    },
}


# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------

def setup_logging():
    logger = logging.getLogger("fallback-router")
    logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter("%(asctime)s | %(message)s", datefmt="%Y-%m-%dT%H:%M:%S%z")

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.handlers.clear()
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


logger = setup_logging()


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------

@dataclass
class Provider:
    name: str
    tier: int
    base_url: str
    api_key: str
    health_endpoint: str
    chat_endpoint: str
    timeout: int
    model: str
    persona: Optional[str] = None

    @property
    def chat_url(self) -> str:
        return f"{self.base_url.rstrip('/')}/{self.chat_endpoint.lstrip('/')}"

    @property
    def health_url(self) -> str:
        return f"{self.base_url.rstrip('/')}/{self.health_endpoint.lstrip('/')}"


@dataclass
class RoutingResult:
    success: bool
    provider: str
    tier: int
    latency: float
    response: Optional[dict] = None
    error: Optional[str] = None


@dataclass
class RouterStats:
    total_calls: int = 0
    successful_calls: int = 0
    failed_calls: int = 0
    tier_used: Optional[int] = None
    total_latency: float = 0.0


# ---------------------------------------------------------------------------
# API key loader
# ---------------------------------------------------------------------------

def load_api_keys(filepath: str = PROVIDER_API_FILE) -> dict:
    """Load API keys from Provider_API.txt."""
    keys = {}
    if not os.path.exists(filepath):
        logger.warning(f"Provider_API.txt not found at {filepath}")
        return keys

    try:
        with open(filepath, "r") as f:
            content = f.read()
    except Exception as e:
        logger.warning(f"Failed to read {filepath}: {e}")
        return keys

    # Parse simple key-value lines: "Key name: value"
    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        if ":" in line:
            parts = line.split(":", 1)
            key_name = parts[0].strip().lower().replace(" ", "_").replace("api_key", "").strip().rstrip(":_")
            value = parts[1].strip()
            if value and key_name:
                if "ollama" in key_name and "cloud" in key_name:
                    keys["ollama_cloud"] = value
                elif "gemini" in key_name:
                    keys["gemini"] = value
                elif "openrouter" in key_name:
                    keys["openrouter"] = value

    return keys


# ---------------------------------------------------------------------------
# Provider configuration
# ---------------------------------------------------------------------------

def get_providers(api_keys: Optional[dict] = None) -> list[Provider]:
    """Build the 5-tier provider chain."""
    if api_keys is None:
        api_keys = load_api_keys()

    return [
        Provider(
            name="zen-opencode",
            tier=1,
            base_url="https://api.opencode.ai",
            api_key=api_keys.get("zen_opencode", ""),
            health_endpoint="v1/health",
            chat_endpoint="v1/chat/completions",
            timeout=30,
            model="deepseek-v4-flash",
        ),
        Provider(
            name="ollama-cloud",
            tier=2,
            base_url="https://api.ollama.cloud",
            api_key=api_keys.get("ollama_cloud", ""),
            health_endpoint="api/health",
            chat_endpoint="v1/chat/completions",
            timeout=20,
            model="llama3-70b",
        ),
        Provider(
            name="gemini",
            tier=3,
            base_url="https://generativelanguage.googleapis.com",
            api_key=api_keys.get("gemini", ""),
            health_endpoint="v1/models",
            chat_endpoint="v1/models/gemini-2.0-flash:generateContent",
            timeout=20,
            model="gemini-2.0-flash",
        ),
        Provider(
            name="openrouter",
            tier=4,
            base_url="https://openrouter.ai",
            api_key=api_keys.get("openrouter", ""),
            health_endpoint="api/v1/auth/key",
            chat_endpoint="api/v1/chat/completions",
            timeout=30,
            model="mistralai/mixtral-8x7b-instruct",
        ),
        Provider(
            name="ollama-local",
            tier=5,
            base_url="http://localhost:11434",
            api_key="",
            health_endpoint="api/tags",
            chat_endpoint="v1/chat/completions",
            timeout=60,
            model="deepseek-coder:6.7b",
            persona=AGENTIC_CODE_SYSTEM_PROMPT,
        ),
    ]


# ---------------------------------------------------------------------------
# Persona manager
# ---------------------------------------------------------------------------

class PersonaManager:
    """Applies agentic code persona to local Ollama requests."""

    @staticmethod
    def apply_persona(provider: Provider, messages: list[dict]) -> list[dict]:
        if provider.persona is None:
            return messages

        has_system = any(m.get("role") == "system" for m in messages)
        if has_system:
            return messages

        return [{"role": "system", "content": provider.persona}] + messages


# ---------------------------------------------------------------------------
# Reachability checker
# ---------------------------------------------------------------------------

class ReachabilityChecker:
    """Checks if a provider's endpoint is reachable via TCP socket."""

    @staticmethod
    def check_socket(provider: Provider) -> tuple[bool, str]:
        parsed = urlparse(provider.base_url)
        host = parsed.hostname or provider.base_url
        port = parsed.port or (443 if parsed.scheme == "https" else 80)

        try:
            sock = socket.create_connection((host, port), timeout=5)
            sock.close()
            return True, f"Socket OK ({host}:{port})"
        except socket.timeout:
            return False, f"Socket timeout ({host}:{port})"
        except socket.gaierror as e:
            return False, f"DNS resolution failed ({host}): {e}"
        except ConnectionRefusedError:
            return False, f"Connection refused ({host}:{port})"
        except Exception as e:
            return False, f"Socket error: {e}"

    @staticmethod
    def check_http(provider: Provider) -> tuple[bool, str]:
        try:
            req = urllib.request.Request(
                provider.health_url,
                method="GET",
                headers={"User-Agent": "fallback-router/1.0"},
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                return True, f"HTTP {resp.status}"
        except urllib.error.HTTPError as e:
            # 4xx errors are OK — the endpoint is alive, auth is separate
            if 400 <= e.code < 500:
                return True, f"HTTP {e.code} (endpoint alive)"
            return False, f"HTTP {e.code}: {e.reason}"
        except urllib.error.URLError as e:
            return False, f"URL error: {e.reason}"
        except socket.timeout:
            return False, "Timeout"
        except Exception as e:
            return False, str(e)


# ---------------------------------------------------------------------------
# Mock handler
# ---------------------------------------------------------------------------

class MockHandler:
    """Simulates provider responses for testing without real API calls."""

    MODES = ["all-pass", "tier1-fail", "tier12-fail", "all-fail", "tier5-only"]

    def __init__(self, mode: str = "all-pass"):
        if mode not in self.MODES:
            raise ValueError(f"Unknown mock mode: {mode}. Valid: {self.MODES}")
        self.mode = mode

    def should_fail(self, provider: Provider) -> bool:
        if self.mode == "all-pass":
            return False
        if self.mode == "all-fail":
            return True
        if self.mode == "tier1-fail" and provider.tier == 1:
            return True
        if self.mode == "tier12-fail" and provider.tier in (1, 2):
            return True
        if self.mode == "tier5-only" and provider.tier < 5:
            return True
        return False

    def fail_reason(self, provider: Provider) -> str:
        reasons = {
            1: "HTTP 503: Service Unavailable",
            2: "Connection refused: api.ollama.cloud:443",
            3: "HTTP 429: Rate limit exceeded",
            4: "HTTP 401: Unauthorized (invalid API key)",
            5: "Connection refused: localhost:11434",
        }
        return reasons.get(provider.tier, "Unknown error")

    def get_response(self, provider: Provider) -> dict:
        return MOCK_RESPONSES.get(provider.name, {}).get(
            "success",
            {"provider": provider.name, "model": provider.model, "choices": []},
        )


# ---------------------------------------------------------------------------
# Fallback Router
# ---------------------------------------------------------------------------

class FallbackRouter:
    """Routes API calls through the 5-tier priority chain."""

    def __init__(self, api_keys: Optional[dict] = None):
        self.api_keys = api_keys or load_api_keys()
        self.providers = get_providers(self.api_keys)
        self.stats = RouterStats()
        self.persona_manager = PersonaManager()
        self.reachability = ReachabilityChecker()
        self._log_header()

    def _log_header(self):
        logger.debug("=" * 60)
        logger.debug("Fallback Router initialized")
        logger.debug(f"Providers configured: {len(self.providers)}")
        chain = " -> ".join(p.name for p in self.providers)
        logger.debug(f"Tier chain: {chain}")
        logger.debug("=" * 60)

    def _log_attempt(self, provider: Provider, status: str, latency: float, error: Optional[str] = None):
        error_str = f' | error="{error}"' if error else ""
        logger.info(
            f"tier={provider.tier} | provider={provider.name} | "
            f"status={status} | latency={latency:.2f}s{error_str}"
        )

    def _check_reachability(self, provider: Provider) -> tuple[bool, str]:
        """Check if provider is reachable. Tries socket then HTTP."""
        socket_ok, socket_msg = self.reachability.check_socket(provider)
        if not socket_ok:
            if provider.tier == 5:
                return False, f"Socket unreachable: {socket_msg}"
            return False, socket_msg

        http_ok, http_msg = self.reachability.check_http(provider)
        if not http_ok:
            if provider.tier == 5:
                return False, f"HTTP unreachable: {http_msg}"
            return False, http_msg

        return True, f"Reachable ({socket_msg}, {http_msg})"

    def _call_provider(self, provider: Provider, messages: list[dict], mock_handler: Optional[MockHandler] = None) -> RoutingResult:
        """Attempt to call a single provider with the given messages."""
        start = time.time()

        # Mock mode
        if mock_handler and mock_handler.should_fail(provider):
            latency = time.time() - start
            error = mock_handler.fail_reason(provider)
            self._log_attempt(provider, "fail", latency, error)
            return RoutingResult(
                success=False, provider=provider.name, tier=provider.tier,
                latency=latency, error=error,
            )

        if mock_handler:
            latency = time.time() - start
            resp = mock_handler.get_response(provider)
            self._log_attempt(provider, "success", latency)
            return RoutingResult(
                success=True, provider=provider.name, tier=provider.tier,
                latency=latency, response=resp,
            )

        # Real mode — check reachability first
        reachable, reach_msg = self._check_reachability(provider)
        if not reachable:
            latency = time.time() - start
            self._log_attempt(provider, "fail", latency, reach_msg)
            return RoutingResult(
                success=False, provider=provider.name, tier=provider.tier,
                latency=latency, error=reach_msg,
            )

        # Apply persona for Tier 5 (Ollama Local)
        if provider.persona:
            messages = self.persona_manager.apply_persona(provider, messages)

        # Build the real API request
        payload = {
            "model": provider.model,
            "messages": messages,
            "temperature": 0.2 if provider.tier == 5 else 0.7,
        }

        headers = {
            "Content-Type": "application/json",
            "User-Agent": "fallback-router/1.0",
        }
        if provider.api_key:
            if provider.name == "gemini":
                payload["key"] = provider.api_key
            elif provider.name == "openrouter":
                headers["Authorization"] = f"Bearer {provider.api_key}"
                headers["HTTP-Referer"] = "http://localhost:3000"
            else:
                headers["Authorization"] = f"Bearer {provider.api_key}"

        try:
            req = urllib.request.Request(
                provider.chat_url,
                data=json.dumps(payload).encode("utf-8"),
                headers=headers,
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=provider.timeout) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                latency = time.time() - start
                self._log_attempt(provider, "success", latency)
                return RoutingResult(
                    success=True, provider=provider.name, tier=provider.tier,
                    latency=latency, response=result,
                )
        except urllib.error.HTTPError as e:
            latency = time.time() - start
            body = ""
            try:
                body = e.read().decode("utf-8")[:200]
            except Exception:
                pass
            error_msg = f"HTTP {e.code}: {e.reason}"
            if body:
                error_msg += f" — {body}"
            self._log_attempt(provider, "fail", latency, error_msg)
            return RoutingResult(
                success=False, provider=provider.name, tier=provider.tier,
                latency=latency, error=error_msg,
            )
        except urllib.error.URLError as e:
            latency = time.time() - start
            self._log_attempt(provider, "fail", latency, str(e.reason))
            return RoutingResult(
                success=False, provider=provider.name, tier=provider.tier,
                latency=latency, error=str(e.reason),
            )
        except socket.timeout:
            latency = time.time() - start
            self._log_attempt(provider, "fail", latency, "Timeout")
            return RoutingResult(
                success=False, provider=provider.name, tier=provider.tier,
                latency=latency, error="Timeout",
            )
        except Exception as e:
            latency = time.time() - start
            self._log_attempt(provider, "fail", latency, str(e))
            return RoutingResult(
                success=False, provider=provider.name, tier=provider.tier,
                latency=latency, error=str(e),
            )

    def route(
        self,
        prompt: str,
        mock_mode: bool = True,
        mock_mode_type: str = "all-pass",
    ) -> RoutingResult:
        """Route a prompt through the 5-tier fallback chain.

        Args:
            prompt: The user prompt to send.
            mock_mode: If True, use mock responses (no real API calls).
            mock_mode_type: Mock scenario type.

        Returns:
            RoutingResult from the first successful provider, or the last failure.
        """
        self.stats.total_calls += 1
        start_total = time.time()

        mock_handler = MockHandler(mock_mode_type) if mock_mode else None
        messages = [{"role": "user", "content": prompt}]

        last_result: Optional[RoutingResult] = None

        logger.info(f"Routing prompt (length={len(prompt)}) | mock={mock_mode} | scenario={mock_mode_type}")

        for provider in self.providers:
            result = self._call_provider(provider, messages, mock_handler)
            last_result = result

            if result.success:
                self.stats.successful_calls += 1
                self.stats.tier_used = provider.tier
                self.stats.total_latency = time.time() - start_total
                logger.info(
                    f"Selected tier={provider.tier} provider={provider.name} "
                    f"| total_latency={self.stats.total_latency:.2f}s"
                )
                return result

            self.stats.failed_calls += 1
            logger.warning(
                f"Tier {provider.tier} ({provider.name}) failed -> "
                f"trying tier {provider.tier + 1}"
            )

        # All tiers failed
        self.stats.total_latency = time.time() - start_total
        logger.error(
            f"All 5 tiers failed | total_latency={self.stats.total_latency:.2f}s | "
            f"last_error={last_result.error if last_result else 'unknown'}"
        )

        if last_result is None:
            return RoutingResult(
                success=False, provider="none", tier=0,
                latency=self.stats.total_latency,
                error="No providers configured",
            )

        return RoutingResult(
            success=False,
            provider=last_result.provider,
            tier=last_result.tier,
            latency=self.stats.total_latency,
            error=f"All providers failed. Last error: {last_result.error}",
        )

    def check_all_reachable(self, mock_mode: bool = True, mock_mode_type: str = "all-pass") -> list[dict]:
        """Check reachability of all 5 tiers and return a report."""
        results = []
        for provider in self.providers:
            if mock_mode:
                handler = MockHandler(mock_mode_type)
                reachable = not handler.should_fail(provider)
                detail = handler.fail_reason(provider) if not reachable else "Mock OK"
                results.append({
                    "tier": provider.tier,
                    "provider": provider.name,
                    "reachable": reachable,
                    "detail": detail,
                })
            else:
                reachable, detail = self._check_reachability(provider)
                results.append({
                    "tier": provider.tier,
                    "provider": provider.name,
                    "reachable": reachable,
                    "detail": detail,
                })

        return results


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def print_report(results: list[dict], route_result: Optional[RoutingResult] = None):
    """Print a formatted test report."""
    print()
    print("=" * 60)
    print("  FALLBACK ROUTER -- TEST REPORT")
    print("=" * 60)
    print()
    print("  Tier Chain")
    indicators = []
    for r in results:
        mark = "[OK]" if r["reachable"] else "[XX]"
        indicators.append(f"{mark} {r['provider']}")
    print("  " + " -> ".join(indicators))
    print()
    print("  Tier Details")
    print("  " + "-" * 50)
    for r in results:
        status = "REACHABLE" if r["reachable"] else "FAILED"
        print(f"  Tier {r['tier']}: {r['provider']:20s} {status:12s}  ({r['detail']})")
    print()
    if route_result:
        if route_result.success:
            print(f"  [OK] RESULT: Tier {route_result.tier} ({route_result.provider}) -- {route_result.latency:.2f}s")
            if route_result.response:
                content = (
                    route_result.response.get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                )
                print(f"  Response: {content[:100]}...")
        else:
            print(f"  [XX] RESULT: All tiers failed -- {route_result.error}")
        print(f"  Stats: {route_result.latency:.2f}s total")
    print()


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Fallback router for OpenCode -- 5-tier priority chain",
    )
    parser.add_argument(
        "--mock",
        choices=MockHandler.MODES + ["none"],
        default="all-pass",
        help="Mock test scenario (default: all-pass). Use 'none' for real API calls.",
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default="Write a hello world function in Python",
        help="Prompt to send through the router (default: hello world)",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Only check reachability, don't route a prompt",
    )

    args = parser.parse_args()

    mock_mode = args.mock != "none"
    mock_mode_type = args.mock if mock_mode else "all-pass"

    router = FallbackRouter()

    print()
    print(f"  Fallback Router - Mock: {mock_mode} ({mock_mode_type})")
    print()

    # Run reachability check
    results = router.check_all_reachable(mock_mode=mock_mode, mock_mode_type=mock_mode_type)
    reachable_count = sum(1 for r in results if r["reachable"])

    if args.check_only:
        print_report(results)
        return

    # Route a prompt
    route_result = router.route(
        prompt=args.prompt,
        mock_mode=mock_mode,
        mock_mode_type=mock_mode_type,
    )
    print_report(results, route_result)

    sys.exit(0 if route_result.success else 1)


if __name__ == "__main__":
    main()
