"""ALL: the one list of harness environments set-up-machine knows, in the order the verifier prints them.

Each harness is a package. It holds one module per environment and shared code in `__init__.py`.
Each environment exposes ID, LABEL, ENV, present(home), read(payload), write(denials, asks), and
one check per setup area plus check_config. Add environments to ALL to expose them in --env.
"""
from . import claude_code, codex
from .codex import cli as codex_cli, desktop as codex_desktop
from .claude_code import cli as claude_code_cli, cloud as claude_code_cloud, desktop as claude_code_desktop
from . import grok_build
from .grok_build import cli, cloud, desktop  # noqa: F401  (loads grok_build.cli, grok_build.cloud, grok_build.desktop)
from .grok_bot import desktop as grok_bot_desktop
from .claude_duet import cloud as claude_duet_cloud
from .opencode import cli as opencode_cli
from .pi import cli as pi_cli

ALL = (claude_code_cli, claude_code_desktop, claude_code_cloud, codex_cli, codex_desktop, grok_build.cli, grok_build.desktop, grok_build.cloud,
       grok_bot_desktop, claude_duet_cloud, opencode_cli, pi_cli)
# The hook takes a harness's first environment, unless its wiring names one with --env: Grok Build's
# environments speak two hook formats, as grok_build/__init__.py describes.
BY_ID = {}
for _module in ALL:
    BY_ID.setdefault(_module.ID, _module)
# {(harness id, environment): module}
BY_ENV = {(m.ID, m.ENV): m for m in ALL if getattr(m, "ENV", None)}
# Old harness ids a wiring may still pass, as (harness id, environment): `cursor` ran Cursor's engine,
# which Grok Build's desktop app and cloud agents still run.
ALIASES = {"cursor": ("grok-build", "desktop")}


def hook_module(harness: str, env=None):
    """The module whose read and write the hook uses for `--harness` and `--env`."""
    if harness in ALIASES:
        harness, env = ALIASES[harness][0], env or ALIASES[harness][1]
    return BY_ENV.get((harness, env)) if env else BY_ID[harness]
# {harness id: (environment, ...)}: an empty tuple for a harness without environments.
ENVIRONMENTS = {h: tuple(m.ENV for m in ALL if m.ID == h and getattr(m, "ENV", None)) for h in BY_ID}


def env_of(module):
    """The environment name, or None for a harness without environments."""
    return getattr(module, "ENV", None)


def row_label(module) -> str:
    """The verifier's row name: `Grok Build / cloud`, or just the harness's name when it isn't split."""
    return f"{module.LABEL} / {module.ENV}" if env_of(module) else module.LABEL
