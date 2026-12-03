"""Deterministic soft-currency simulator for gamedev-economy, gamedev-progression and gamedev-balancing.

Models daily play for several personas: income sources, percentage sinks and an upgrade ladder bought greedily
at the end of each day. Prints a per-persona summary or JSON. Standard library only; no game data is read.

Usage:
    python economy_sim.py config.json [--format table|json]

The model is a design aid, not a forecast: every number in the config is an assumption until measured.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import TypedDict


class Persona(TypedDict):
    id: str
    minutes_per_day: float
    actions_per_day: dict[str, int]


class DayRecord(TypedDict):
    day: int
    sources: float
    sinks: float
    purchases: list[str]
    balance: float


class PersonaResult(TypedDict):
    persona: str
    total_sources: float
    total_sinks: float
    end_balance: float
    tiers: dict[str, int]
    days: list[DayRecord]
    idle_days_after_ladder: int
    conservation_ok: bool


def _number(value: object, field: str, *, minimum: float = 0.0) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < minimum:
        raise ValueError(f"{field} must be a number >= {minimum}")
    return float(value)


def validate(config: dict) -> dict:
    """Reject configs that would make the simulation meaningless instead of guessing."""
    if not isinstance(config, dict):
        raise ValueError("config must be an object")
    _number(config.get("start_balance", 0), "start_balance")
    days = config.get("days")
    if not isinstance(days, int) or isinstance(days, bool) or not 1 <= days <= 3650:
        raise ValueError("days must be an integer from 1 to 3650")
    source_ids: set[str] = set()
    for source in config.get("sources", []):
        kind = source.get("type")
        if kind not in ("rate", "daily", "per_action") or not isinstance(source.get("id"), str):
            raise ValueError(f"invalid source: {source}")
        if source["id"] in source_ids:
            raise ValueError(f"duplicate source id: {source['id']}")
        source_ids.add(source["id"])
        _number(source.get("amount"), f"amount of {source['id']}")
        if kind == "per_action":
            _number(source.get("cap_per_day", 1e9), f"cap_per_day of {source['id']}")
    for sink in config.get("sinks", []):
        if sink.get("type") != "percent" or sink.get("of") not in source_ids:
            raise ValueError(f"a percent sink must name an existing source: {sink}")
        rate = _number(sink.get("rate"), f"rate of sink {sink.get('id')}")
        if rate > 1:
            raise ValueError("a percent sink rate is a fraction from 0 to 1")
    for tier in config.get("ladder", []):
        if not isinstance(tier.get("id"), str):
            raise ValueError(f"invalid ladder tier: {tier}")
        _number(tier.get("cost"), f"cost of {tier['id']}", minimum=0.0)
        _number(tier.get("rate_multiplier", 1.0), f"rate_multiplier of {tier['id']}", minimum=0.0)
    personas = config.get("personas")
    if not isinstance(personas, list) or not personas:
        raise ValueError("at least one persona is required")
    for persona in personas:
        if not isinstance(persona.get("id"), str):
            raise ValueError(f"invalid persona: {persona}")
        _number(persona.get("minutes_per_day"), f"minutes_per_day of {persona['id']}")
        for action, count in persona.get("actions_per_day", {}).items():
            if action not in source_ids or not isinstance(count, int) or count < 0:
                raise ValueError(f"persona {persona['id']} has an invalid action count for {action}")
    return config


def simulate_persona(config: dict, persona: Persona) -> PersonaResult:
    balance = float(config.get("start_balance", 0))
    start = balance
    multiplier = 1.0
    ladder = list(config.get("ladder", []))
    owned: dict[str, int] = {}
    days: list[DayRecord] = []
    total_sources = total_sinks = 0.0
    idle_after_ladder = 0
    for day in range(1, config["days"] + 1):
        income: dict[str, float] = {}
        for source in config.get("sources", []):
            if source["type"] == "rate":
                income[source["id"]] = source["amount"] * persona["minutes_per_day"] * multiplier
            elif source["type"] == "daily":
                income[source["id"]] = source["amount"] if persona["minutes_per_day"] > 0 else 0.0
            else:
                count = min(persona.get("actions_per_day", {}).get(source["id"], 0), source.get("cap_per_day", 10**9))
                income[source["id"]] = source["amount"] * count
        sources = sum(income.values())
        sinks = sum(income[sink["of"]] * sink["rate"] for sink in config.get("sinks", []))
        balance += sources - sinks
        purchases: list[str] = []
        while ladder and balance >= ladder[0]["cost"]:
            tier = ladder.pop(0)
            balance -= tier["cost"]
            sinks += tier["cost"]
            multiplier *= tier.get("rate_multiplier", 1.0)
            owned[tier["id"]] = day
            purchases.append(tier["id"])
        if not ladder and config.get("ladder") and not purchases:
            idle_after_ladder += 1  # nothing left to buy: wallet growth with no valued sink
        total_sources += sources
        total_sinks += sinks
        days.append({"day": day, "sources": sources, "sinks": sinks, "purchases": purchases, "balance": balance})
    return {
        "persona": persona["id"],
        "total_sources": total_sources,
        "total_sinks": total_sinks,
        "end_balance": balance,
        "tiers": owned,
        "days": days,
        "idle_days_after_ladder": idle_after_ladder,
        "conservation_ok": abs(start + total_sources - total_sinks - balance) < 1e-6,
    }


def simulate(config: dict) -> list[PersonaResult]:
    validate(config)
    return [simulate_persona(config, persona) for persona in config["personas"]]


def render(results: list[PersonaResult], currency: str) -> str:
    lines = [f"| Persona | Sources | Sinks | End balance ({currency}) | Tiers (day bought) | Idle days after ladder | Conservation |",
             "|---|---|---|---|---|---|---|"]
    for result in results:
        tiers = ", ".join(f"{name} (d{day})" for name, day in result["tiers"].items()) or "none"
        lines.append(
            f"| {result['persona']} | {result['total_sources']:,.0f} | {result['total_sinks']:,.0f} | "
            f"{result['end_balance']:,.0f} | {tiers} | {result['idle_days_after_ladder']} | "
            f"{'ok' if result['conservation_ok'] else 'FAILED'} |"
        )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("config", type=Path)
    parser.add_argument("--format", choices=("table", "json"), default="table")
    args = parser.parse_args()
    try:
        config = json.loads(args.config.read_text(encoding="utf-8"))
        results = simulate(config)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    if args.format == "json":
        print(json.dumps(results, indent=2))
    else:
        print(render(results, config.get("currency", "currency")))
    return 0 if all(result["conservation_ok"] for result in results) else 1


if __name__ == "__main__":
    sys.exit(main())
