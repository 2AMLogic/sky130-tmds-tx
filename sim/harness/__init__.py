"""sim-harness-core, trimmed to PDK discovery and evidence-bundle bookkeeping.

Scaffolded by ``everyblock/scaffold.sh`` into ``sim/harness/`` for the
``analog`` and ``mixed-signal`` variants (block and chip kind alike). See
``README.md`` next to this file for the two modules this block keeps, and for
the reference implementation the package was distilled from.
"""

from __future__ import annotations

#: Bump when a change here would make an experiment script that imports this
#: package worth re-checking against it.
HARNESS_VERSION = "3.0.0"

#: Where this package was distilled from — read to find the generic/
#: block-specific split, never forked or vendored wholesale.
UPSTREAM_PATTERN = "https://github.com/2AMLogic/gf180-sar-adc/tree/main/sim/harness"

__all__ = ["HARNESS_VERSION", "UPSTREAM_PATTERN"]
