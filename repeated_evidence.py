"""Comparison of the five supplementary study conditions."""
import json
import math
from pathlib import Path

ARTIFACT = Path(__file__).resolve().parent / "results/repeated_evidence_v1.json"
FEATURES = ("privacy_concern", "personalization_preference", "data_sharing_willingness",
            "product_interest", "product_involvement")
CONDITIONS = (
    ("Generic advertising", ()),
    ("Approximate city", ("location",)),
    ("Recent browsing", ("browsing",)),
    ("Purchase history", ("purchase",)),
    ("City, browsing and purchase", ("location", "browsing", "purchase")),
)
LIMITS = {
    "intrusion": ("Maximum intrusion", 1, 7),
    "discomfort": ("Maximum discomfort", 1, 7),
    "relevance": ("Minimum relevance", 1, 7),
    "high_intrusion": ("Maximum high-intrusion share", 0, 1),
    "high_discomfort": ("Maximum high-discomfort share", 0, 1),
}
SOURCE_NAMES = {"location": "approximate city", "browsing": "browsing history", "purchase": "purchase history"}


def optional_number(value, name, lo=0, hi=1e12):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not lo <= value <= hi:
        raise ValueError(f"{name} must be between {lo} and {hi}")
    return float(value)


def relevance_inputs(profile, model):
    values = [profile.get(key) for key in FEATURES]
    for key, value in zip(FEATURES, values):
        lo, hi = model["ranges"][key]
        if (type(value) not in (int, float) or not math.isfinite(value)
                or not lo <= value <= hi or int(value) != value):
            return None
    return [value-4 for value in values]


def evaluate(payload):
    if not isinstance(payload, dict):
        raise ValueError("Send an object")
    artifact = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    model = artifact["relevance_model"]
    if artifact["status"] != "user_reported_provenance" or model["features"] != list(FEATURES):
        raise ValueError("Unexpected research artifact")
    limits = payload.get("limits", {})
    profile = payload.get("profile", {})
    permissions = payload.get("permissions", {})
    if not all(isinstance(obj, dict) for obj in (limits, profile, permissions)):
        raise ValueError("Send limits, profile and permissions as objects")
    limits = {key: optional_number(limits.get(key), *spec) for key, spec in LIMITS.items()}
    costs = payload.get("costs", [None]*5)
    if not isinstance(costs, list) or len(costs) != 5:
        raise ValueError("Five cost estimates required")
    costs = [optional_number(cost, "Incremental cost") for cost in costs]
    headroom = optional_number(payload.get("headroom"), "Budget headroom")
    comparable = payload.get("comparable") is True
    inputs = relevance_inputs(profile, model) if comparable else None

    rows = []
    for i, ((name, sources), stats, cost) in enumerate(zip(CONDITIONS, artifact["levels"], costs, strict=True)):
        reasons = []
        if not comparable:
            reasons.append("Confirm a comparable disclosed mock shopping-ad scenario.")
        permission_eligible = all(permissions.get(s) == "yes" for s in sources)
        for source in sources:
            if permissions.get(source) != "yes":
                reasons.append(f"Confirm data availability and advertising permission for {SOURCE_NAMES[source]}.")
        budget_feasible = cost is not None and headroom is not None and cost <= headroom
        if cost is None or headroom is None:
            reasons.append("Enter cost and budget headroom.")
        elif not budget_feasible:
            reasons.append("Cost exceeds budget headroom.")

        for key, (caption, _, _) in LIMITS.items():
            summary = stats[key]
            family_range = summary.get("family_shares", summary.get("family_means"))
            limit = limits[key]
            if limit is None:
                reasons.append(f"Set {caption.lower()}.")
            elif key == "relevance":
                if min(summary["interval"][0], family_range[0]) < limit:
                    reasons.append("Population relevance evidence falls below the minimum.")
            elif max(summary["interval"][1], family_range[1]) > limit:
                reasons.append(f"Population evidence exceeds the {caption.lower()}.")

        predicted = None
        if inputs is not None:
            design = [float(i == j) for j in range(1,5)] + inputs
            predicted = min(7, max(1, model["intercept"] + sum(
                coefficient*value for coefficient, value in zip(model["coefficients"], design, strict=True))))
        rows.append({"level": f"L{i}", "name": name, "sources": [SOURCE_NAMES[s] for s in sources],
                     **stats, "exploratory_relevance": predicted, "cost": cost,
                     "permission_eligible": permission_eligible, "budget_feasible": budget_feasible,
                     "eligible": not reasons, "reasons": reasons})

    option = next((row["level"] for row in rows if row["eligible"]), None)
    return {"status": artifact["status"], "levels": rows, "exploratory_option": option,
            "real_threshold_status": "insufficient_evidence"}
