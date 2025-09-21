# nanda_wrap.py
"""
NANDA Adapter wrapper for your CrewAI (or any) agent defined in main.py.

It will try these patterns in main.py (in order):
1) A top-level callable named `handle(message: str) -> str`
2) A function `build_agent()` that returns a callable: (str) -> str
3) A class `Agent` with either `__call__(str) -> str` or `run(str) -> str`
4) A variable `agent` that is callable

ENV required:
- ANTHROPIC_API_KEY  (the adapter/examples currently expect Anthropic)
- DOMAIN_NAME        (the public host you obtained certs for, e.g. agent.yourdomain.com)

Cert files expected in working directory (as per adapter README):
- ./fullchain.pem
- ./privkey.pem
"""

from __future__ import annotations

import importlib.util
import inspect
import logging
import os
import pathlib
import sys
from typing import Callable, Optional

# The SDK providing the server & enrollment link
from nanda_adapter import NANDA

# ---------- Logging ----------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
log = logging.getLogger("nanda-wrap")


# ---------- Utilities ----------
HERE = pathlib.Path(__file__).resolve().parent
MAIN_PATH = HERE / "main.py"


def import_main_module() -> object:
    """Import main.py as a module regardless of package layout."""
    if not MAIN_PATH.exists():
        raise FileNotFoundError(f"Could not find {MAIN_PATH}. Make sure main.py is next to nanda_wrap.py.")

    spec = importlib.util.spec_from_file_location("user_main", str(MAIN_PATH))
    if spec is None or spec.loader is None:
        raise ImportError("Failed to create import spec for main.py")

    module = importlib.util.module_from_spec(spec)
    sys.modules["user_main"] = module
    spec.loader.exec_module(module)
    return module


def try_get_callable_from_module(mod: object) -> Callable[[str], str]:
    """
    Heuristics to obtain a (str) -> str handler from main.py.
    We try multiple patterns to avoid forcing you to change your code.
    """

    # 1) A direct `handle(message: str) -> str`
    handle = getattr(mod, "handle", None)
    if callable(handle):
        log.info("Using main.handle(message: str) -> str")
        return _wrap_to_str_return(handle)

    # 2) A factory `build_agent()` -> callable
    build_agent = getattr(mod, "build_agent", None)
    if callable(build_agent):
        obj = build_agent()
        if callable(obj):
            log.info("Using main.build_agent() -> (str)->str")
            return _wrap_to_str_return(obj)

    # 3) A class `Agent` with `__call__(str) -> str` or `.run(str) -> str`
    AgentCls = getattr(mod, "Agent", None)
    if inspect.isclass(AgentCls):
        agent = AgentCls()  # assume no-arg init
        if callable(agent):
            log.info("Using main.Agent().__call__(message: str) -> str")
            return _wrap_to_str_return(agent)
        run = getattr(agent, "run", None)
        if callable(run):
            log.info("Using main.Agent().run(message: str) -> str")
            return _wrap_to_str_return(run)

    # 4) A variable `agent` that is callable
    agent_var = getattr(mod, "agent", None)
    if callable(agent_var):
        log.info("Using main.agent(message: str) -> str")
        return _wrap_to_str_return(agent_var)

    # Nothing matched
    raise AttributeError(
        "Could not find a callable message handler in main.py.\n"
        "Supported patterns:\n"
        "  - def handle(message: str) -> str\n"
        "  - def build_agent() -> Callable[[str], str]\n"
        "  - class Agent: def __call__(self, message: str) -> str  OR  def run(self, message: str) -> str\n"
        "  - agent: Callable[[str], str]\n"
    )


def _wrap_to_str_return(fn: Callable[[str], object]) -> Callable[[str], str]:
    """
    Ensure the handler returns string; coerce other simple types.
    """
    def safe(message_text: str) -> str:
        try:
            out = fn(message_text)
        except Exception as e:
            log.exception("Handler raised an exception.")
            return f"Error while handling message: {e}"
        if out is None:
            return ""
        return str(out)
    return safe


def check_env(name: str) -> str:
    val = os.getenv(name, "").strip()
    if not val:
        raise EnvironmentError(f"Missing required env var: {name}")
    return val


def check_cert_files() -> None:
    fullchain = HERE / "fullchain.pem"
    privkey = HERE / "privkey.pem"
    if not fullchain.exists() or not privkey.exists():
        log.warning(
            "SSL certificate files not found in working directory.\n"
            "Expected:\n"
            f"  {fullchain}\n"
            f"  {privkey}\n"
            "If you're using Let's Encrypt on this host, copy them here:\n"
            "  sudo cp -L /etc/letsencrypt/live/<your-host>/fullchain.pem ./\n"
            "  sudo cp -L /etc/letsencrypt/live/<your-host>/privkey.pem ./\n"
            "  chmod 600 fullchain.pem privkey.pem\n"
        )


def main() -> None:
    # Validate env
    anthropic_key = check_env("ANTHROPIC_API_KEY")
    domain = check_env("DOMAIN_NAME")

    # (Optional) Allow choosing a specific Anthropic model via env; defaults handled by your agent
    model = os.getenv("ANTHROPIC_MODEL", "").strip()
    if model:
        os.environ["ANTHROPIC_MODEL"] = model  # your main.py can read this if it wants

    # Cert sanity hint (adapter expects files in CWD)
    check_cert_files()

    # Import user agent and resolve a handler
    mod = import_main_module()
    handler = try_get_callable_from_module(mod)

    # Start the adapter server (prints enrollment link to stdout/log)
    # NANDA takes care of the Flask API (/api/health, /api/send, etc.)
    log.info("Starting NANDA Adapter server...")
    n = NANDA(handler)
    n.start_server_api(anthropic_key, domain)  # adapter handles HTTPS using the local cert files

    # Note: start_server_api() blocks; if it returns, the server stopped.
    log.info("NANDA server stopped.")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log.exception("Fatal error in nanda_wrap.py: %s", e)
        raise
