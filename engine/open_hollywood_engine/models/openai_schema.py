"""Adapt closed domain schemas to the strict Responses JSON Schema subset."""

from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy
from typing import Any

from open_hollywood_engine.models.gateway import ModelGatewayError, ModelGatewayErrorCode


def strict_response_schema(
    schema: Mapping[str, Any], *, scene_critic: bool = False
) -> dict[str, Any]:
    """Preserve domain constraints; reject unrepresentable open dictionaries."""
    result = deepcopy(dict(schema))
    if result.get("type") != "object" or "anyOf" in result:
        raise _unsupported()
    if scene_critic:
        definitions = result.get("$defs", {})
        issue = definitions.get("CritiqueIssue", {})
        if "allOf" in issue:
            definitions["CritiqueIssue"] = _critic_issue_alternatives(issue)
    _convert(result, scene_critic=scene_critic)
    return result


def _critic_issue_alternatives(issue: dict[str, Any]) -> dict[str, Any]:
    """Express the critic's advice and repair-link conditions as closed object variants."""
    null = {"type": "null"}
    advice = {"type": "string", "minLength": 1}
    condition = {
        "if": {
            "properties": {"assignment_finding_ref": null},
            "required": ["assignment_finding_ref"],
        },
        "then": {"properties": {"recommendation": advice}},
        "else": {"properties": {"recommendation": null}},
    }
    links = issue.pop("anyOf", [])
    if issue.pop("allOf") != [condition] or links[:1] != [{"properties": {"repair_test_id": null}}]:
        raise _unsupported()
    properties = issue["properties"]
    refs = [ref for ref in properties["assignment_finding_ref"]["enum"] if ref is not None]
    variants: list[dict[str, Any]] = [
        {"assignment_finding_ref": null, "recommendation": advice, "repair_test_id": null}
    ]
    if refs:
        variants.append(
            {
                "recommendation": null,
                "assignment_finding_ref": {"type": "string", "enum": refs},
                "repair_test_id": null,
            }
        )
    for link in links[1:]:
        fields = link.get("properties", {})
        if (
            set(link) != {"properties", "required"}
            or link["required"] != ["repair_test_id"]
            or set(fields) != {"category", "severity", "assignment_finding_ref", "repair_test_id"}
            or fields["assignment_finding_ref"] != null
            or any(set(fields[key]) != {"const"} for key in ("category", "severity"))
        ):
            raise _unsupported()
        variants.append(
            {
                "repair_test_id": fields["repair_test_id"],
                "assignment_finding_ref": null,
                "category": {"type": "string", "enum": [fields["category"]["const"]]},
                "severity": {"type": "string", "enum": [fields["severity"]["const"]]},
                "recommendation": advice,
            }
        )
    # Keep the distinguishing fields first, as in the qualified strict transport.
    alternatives = []
    for variant in variants:
        other_fields = {key: value for key, value in properties.items() if key not in variant}
        alternatives.append({**issue, "properties": {**variant, **other_fields}})
    return {"anyOf": alternatives}


def _convert(node: dict[str, Any], *, scene_critic: bool) -> None:
    if any(
        key in node
        for key in (
            "allOf",
            "not",
            "if",
            "then",
            "else",
            "dependentRequired",
            "dependentSchemas",
            "patternProperties",
            "prefixItems",
            "unevaluatedProperties",
        )
    ):
        raise _unsupported()
    for key in ("default", "title", "discriminator"):
        node.pop(key, None)
    if "const" in node:
        node["enum"] = [node.pop("const")]
    if "oneOf" in node:
        node["anyOf"] = node.pop("oneOf")
    # UUID format is validated by Pydantic at the application boundary.
    if node.get("format") == "uuid":
        node.pop("format")
    if scene_critic and node.get("type") == "array":
        # The original critic schema enforces uniqueness on the returned JSON locally.
        node.pop("uniqueItems", None)
        if node.get("maxItems") == 0:
            node.setdefault("items", {"type": "string"})
    if node.get("type") == "object":
        if node.get("additionalProperties", False) is not False:
            raise _unsupported()
        properties = node.setdefault("properties", {})
        if not isinstance(properties, dict):
            raise _unsupported()
        node["additionalProperties"] = False
        node["required"] = list(properties)
    for key in ("properties", "$defs"):
        for child in node.get(key, {}).values():
            _convert(child, scene_critic=scene_critic)
    for key in ("anyOf",):
        for child in node.get(key, []):
            _convert(child, scene_critic=scene_critic)
    if isinstance(node.get("items"), dict):
        _convert(node["items"], scene_critic=scene_critic)


def _unsupported() -> ModelGatewayError:
    return ModelGatewayError(
        ModelGatewayErrorCode.UNSUPPORTED_CAPABILITY,
        "The output schema cannot be represented by OpenAI strict structured output",
        retryable=False,
    )
