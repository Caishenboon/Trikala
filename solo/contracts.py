"""Offline request builders, extracted from the 3cccaa5 application adapters.
Keep original input snapshots for replay. No HTTP, account or database imports.
"""

from copy import deepcopy
from datetime import date, datetime, timezone
from uuid import UUID
from upstream_adapters import LiuyaoUpstreamAdapter

BAZI_RULESET_ID = "bazi-four-pillars-research-1.0.0"

BAZI_DATA_VERSIONS = {
    "tzdb": "2025.2",
    "ephemeris": "astronomy-engine/2.1.19",
    "calendar_dataset": "calendar-migration-baseline-1.0.0",
    "bazi_method_profiles": "bazi-execution-profiles/1.0.0",
    "bazi_day_epoch": "bazi-day-epoch/1.0.0",
    "bazi_boundary_cases": "bazi-boundary-cases/1.0.0",
    "solar_terms": "astronomy-engine/2.1.19",
}


def bazi_request(payload: dict, run_id: str) -> dict:
    allowed = {
        "profile_record_id",
        "profile_id",
        "profile_version",
        "birth_record",
        "input_provenance",
    }
    unexpected = sorted(set(payload) - allowed)
    if unexpected:
        raise ValueError("八字输入包含未知字段")
    return {
        "schema_version": "engine-request/1.0.0",
        "engine_api_version": "1.0",
        "run_id": run_id,
        "run_mode": "research_preview",
        "requested_modules": ["bazi"],
        "input_snapshot": {
            "operation": "calculate_bazi_four_pillars",
            "profile_id": payload.get("profile_id"),
            "profile_version": payload.get("profile_version"),
            "birth_record": deepcopy(payload.get("birth_record")),
            "input_provenance": deepcopy(payload.get("input_provenance", {})),
        },
        "ruleset_bundle_id": BAZI_RULESET_ID,
        "data_versions": deepcopy(BAZI_DATA_VERSIONS),
        "deterministic_context": {
            "as_of": "2000-01-01T00:00:00Z",
            "random_method": "none",
            "random_seed": None,
        },
    }


ZIWEI_RULESET_ID = "ziwei-sanhe-research-1.0.0"

ZIWEI_DATA_VERSIONS = {
    "tzdb": "2025.2",
    "ephemeris": "astronomy-engine/2.1.19",
    "calendar_dataset": "manual-lunar/1.0.0",
    "ziwei_profiles": "ziwei-profile-registry/1.0.0",
    "ziwei_transformations": "birth-year-transformations-candidate/1.0.0",
    "ziwei_source_claims": "ziwei-source-claim-registry/1.0.0",
}


def ziwei_request(payload: dict, run_id: str) -> dict:
    return {
        "schema_version": "engine-request/1.0.0",
        "engine_api_version": "1.0",
        "run_id": run_id,
        "run_mode": "research_preview",
        "requested_modules": ["ziwei"],
        "input_snapshot": {
            "operation": "calculate_ziwei_chart",
            "profile_id": payload["profile_id"],
            "profile_version": payload["profile_version"],
            "lunar_birth": payload["lunar_birth"],
            "calendar_provenance": payload["calendar_provenance"],
            "target_year": payload["target_year"],
        },
        "ruleset_bundle_id": ZIWEI_RULESET_ID,
        "data_versions": ZIWEI_DATA_VERSIONS,
        "deterministic_context": {
            "as_of": "2000-01-01T00:00:00Z",
            "random_method": "none",
            "random_seed": None,
        },
    }


LIUXIANG_RULESET_ID = "liuxiang-evidence-research-v1.0.0"

LIUXIANG_DATA_VERSIONS = {
    "tzdb": "2025.2",
    "ephemeris": "astronomy-engine/2.1.19",
    "calendar_dataset": "calendar-baseline/1.0.0",
}


def _date_value(value: object) -> tuple[str | None, str]:
    if value is None:
        return None, "unknown"
    if isinstance(value, datetime):
        return value.date().isoformat(), "exact_date"
    if isinstance(value, date):
        return value.isoformat(), "exact_date"
    text = str(value)
    if len(text) == 4 and text.isdigit():
        return text, "year_only"
    if len(text) == 7:
        return text, "month_only"
    try:
        return date.fromisoformat(text[:10]).isoformat(), "exact_date"
    except ValueError:
        return None, "unknown"


def _record_fact(
    *,
    record_id: object,
    dimension_id: str,
    occurred_on: object,
    state: str,
    direction: str = "neutral",
    tags: list[str] | None = None,
    reliability_bp: int = 7000,
    shared_source_group: str | None = None,
    withdrawn: bool = False,
    source_type: str = "user_record",
    verification_status: str = "user_self_report",
    relationship_confirmation: str = "not_applicable",
    consent_active: bool = True,
    conflicts: list[str] | None = None,
) -> dict:
    occurred, precision = _date_value(occurred_on)
    return {
        "record_id": str(record_id),
        "dimension_id": dimension_id,
        "fact_kind": "evidence",
        "occurred_on": occurred,
        "date_precision": precision,
        "state": state,
        "direction": direction
        if direction in {"positive", "negative", "neutral"}
        else "neutral",
        "source_reliability_bp": max(0, min(10_000, reliability_bp)),
        "confirmed_tags": sorted(set(tags or [])),
        "coverage_fields": {},
        "shared_source_group": shared_source_group or f"record:{record_id}",
        "profile_id": None,
        "withdrawn": withdrawn,
        "counterevidence": [],
        "conflicts": sorted(set(conflicts or [])),
        "relationship_confirmation": relationship_confirmation,
        "consent_active": consent_active,
        "profile_dispute_bp": 0,
        "boundary_sensitivity_bp": 0,
        "source_type": source_type,
        "verification_status": verification_status,
    }


def liuxiang_request(
    profile_id: UUID, facts: list[dict], excluded: list[str], run_id: UUID, as_of: str
) -> dict:
    return {
        "schema_version": "engine-request/1.0.0",
        "engine_api_version": "1.0",
        "run_id": str(run_id),
        "run_mode": "research_preview",
        "requested_modules": ["signals", "inference"],
        "input_snapshot": {
            "operation": "run_liuxiang_evidence_v1",
            "subject_id": str(profile_id),
            "facts": facts,
            "excluded_record_ids": sorted(set(excluded)),
        },
        "ruleset_bundle_id": LIUXIANG_RULESET_ID,
        "data_versions": deepcopy(LIUXIANG_DATA_VERSIONS),
        "deterministic_context": {
            "as_of": as_of,
            "random_method": "none",
            "random_seed": None,
        },
        "requested_trace_level": "full",
    }


TOPIC_RULESET_ID = "topic-research-v1.0.0"

NODE_BY_DIMENSION = {
    "lx_ming": "mechanical_chart_reference",
    "lx_ye": "behavior_pattern",
    "lx_yuan": "vow",
    "lx_meng": "dream_tag",
    "lx_yuan_relation": "relationship",
    "lx_shi": "life_event",
}


def _topic_facts(facts: list[dict], excluded: set[str]) -> list[dict]:
    values = []
    for fact in facts:
        if fact["record_id"] in excluded:
            continue
        direction = {
            "positive": "supports",
            "negative": "counters",
        }.get(fact.get("direction"), "neutral")
        tags = sorted(
            set(
                list(fact.get("confirmed_tags", []))
                + ([fact["state"]] if fact.get("state") else [])
            )
        )
        consent_scope = (
            "bilateral_analysis"
            if fact.get("relationship_confirmation") == "mutual"
            and fact.get("consent_active")
            else "single_party"
            if fact["dimension_id"] == "lx_yuan_relation"
            else "self"
        )
        values.append(
            {
                "record_id": fact["record_id"],
                "node_type": NODE_BY_DIMENSION[fact["dimension_id"]],
                "occurred_on": fact.get("occurred_on"),
                "date_precision": fact.get("date_precision", "unknown"),
                "tags": [] if fact.get("fact_kind") == "coverage" else tags,
                "direction": direction,
                "magnitude_bp": 0
                if fact.get("fact_kind") in {"coverage", "structural"}
                else 1600,
                "source_reliability_bp": fact.get("source_reliability_bp", 6000),
                "independence_group": fact["record_id"],
                "shared_source_group": fact.get(
                    "shared_source_group", fact["record_id"]
                ),
                "consent_scope": consent_scope,
                "withdrawn": fact.get("withdrawn", False),
                "deleted": False,
                "rule_id": "TOPIC.AUTHORIZED.RECORD.V1",
                "rule_version": "1.0.0",
            }
        )
    return values


def topic_request(
    profile_id: UUID,
    topic_type: str,
    facts: list[dict],
    run_id: UUID,
    as_of: str,
    relationship_id: str | None,
) -> dict:
    return {
        "schema_version": "engine-request/1.0.0",
        "engine_api_version": "1.0",
        "run_id": str(run_id),
        "run_mode": "research_preview",
        "requested_modules": ["signals", "inference"],
        "input_snapshot": {
            "operation": "run_topic_research_v1",
            "topic_type": topic_type,
            "subject_id": str(profile_id),
            "profile_id": str(profile_id),
            "relationship_id": relationship_id,
            "facts": facts,
        },
        "ruleset_bundle_id": TOPIC_RULESET_ID,
        "data_versions": deepcopy(LIUXIANG_DATA_VERSIONS),
        "deterministic_context": {
            "as_of": as_of,
            "random_method": "none",
            "random_seed": None,
        },
        "requested_trace_level": "full",
    }


TREND_RULESET_ID = "life-trend-research-v1.1.0"


def _factor(fact: dict) -> dict:
    kind = fact.get("fact_kind", "evidence")
    direction = {"positive": "supports", "negative": "counters"}.get(
        fact.get("direction"), "neutral"
    )
    scoring = kind not in {"coverage", "structural"} and not fact.get(
        "withdrawn", False
    )
    return {
        "factor_id": f"{fact['record_id']}:{fact['dimension_id']}",
        "factor_type": fact["dimension_id"],
        "factor_kind": kind if kind in {"coverage", "structural"} else "evidence",
        "source_system": "authorized_user_record",
        "source_record_id": fact["record_id"],
        "source_fact_path": f"record/{fact['dimension_id']}",
        "occurred_on": fact.get("occurred_on"),
        "date_precision": fact.get("date_precision", "unknown"),
        "direction": direction if scoring else "neutral",
        "magnitude_bp": 1600 if scoring else 0,
        "source_reliability_bp": fact.get("source_reliability_bp", 6000),
        "mapping_reliability_bp": 7000,
        "independence_group": fact["record_id"],
        "shared_source_group": fact.get("shared_source_group") or fact["record_id"],
        "tags": sorted(set(fact.get("confirmed_tags", []))),
        "boundary_sensitivity_bp": fact.get("boundary_sensitivity_bp", 0),
        "conflict": bool(fact.get("conflicts")),
        "epistemic_status": "observed",
        "rule_id": "LIFE_TREND.AUTHORIZED_RECORD.V1",
        "rule_version": "1.0.0",
    }


def trend_request(
    profile_id: UUID, factors: list[dict], run_id: UUID, payload: dict
) -> dict:
    as_of = str(payload.get("as_of") or datetime.now(timezone.utc).isoformat())
    return {
        "schema_version": "engine-request/1.0.0",
        "engine_api_version": "1.0",
        "run_id": str(run_id),
        "run_mode": "research_preview",
        "requested_modules": ["life-chart"],
        "input_snapshot": {
            "operation": "run_life_trend_v1",
            "profile_id": str(profile_id),
            "subject_id": str(profile_id),
            "as_of": as_of,
            "start_date": payload.get("start_date"),
            "end_date": payload.get("end_date"),
            "granularity": payload.get("granularity", "auto"),
            "future_bucket_count": int(payload.get("future_bucket_count", 2)),
            "factors": factors,
        },
        "ruleset_bundle_id": TREND_RULESET_ID,
        "data_versions": deepcopy(LIUXIANG_DATA_VERSIONS),
        "deterministic_context": {
            "as_of": as_of,
            "random_method": "none",
            "random_seed": None,
        },
        "requested_trace_level": "full",
    }


NAJIA_RULESET_ID = "sanji-traditional-composite-1.0.0"

NAJIA_DATA_VERSIONS = {
    "tzdb": "2025.2",
    "ephemeris": "astronomy-engine/2.1.19",
    "calendar_dataset": "traditional-v1-upstream-lock/1.0.0",
}


def najia_request(results, run_id, mode="research_preview"):
    return {
        "schema_version": "engine-request/1.0.0",
        "engine_api_version": "1.0",
        "run_id": run_id,
        "run_mode": mode,
        "requested_modules": ["traditional-complete"],
        "input_snapshot": {
            "operation": "compose_traditional_algorithms_complete_v1",
            "adapter_results": results,
        },
        "ruleset_bundle_id": NAJIA_RULESET_ID,
        "data_versions": deepcopy(NAJIA_DATA_VERSIONS),
        "deterministic_context": {
            "as_of": "2000-01-01T00:00:00Z",
            "random_method": "none",
            "random_seed": None,
        },
    }


def najia_adapter(payload):
    return [LiuyaoUpstreamAdapter().execute(payload["liuyao"])]
