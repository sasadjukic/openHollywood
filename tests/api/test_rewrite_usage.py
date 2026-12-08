"""The producer sees incomplete pricing when any call has no usable estimate."""

from decimal import Decimal

from open_hollywood_api.persistence.models import AgentInvocation
from open_hollywood_api.services.rewrite_scope import estimated_production_cost
from open_hollywood_engine.models import ModelCostBasis


def test_rewrite_and_source_estimates_distinguish_unpriced_calls_from_local_inference() -> None:
    local = AgentInvocation(
        cost_basis=ModelCostBasis.LOCAL_INFERENCE, estimated_cost_usd=Decimal("0")
    )
    estimated = AgentInvocation(
        cost_basis=ModelCostBasis.UNKNOWN, estimated_cost_usd=Decimal("0.035")
    )
    unpriced = AgentInvocation(cost_basis=ModelCostBasis.UNKNOWN, estimated_cost_usd=Decimal("0"))
    assert estimated_production_cost([]) == estimated_production_cost([local]) == "0"
    assert estimated_production_cost([estimated, local]) == "0.035"
    assert estimated_production_cost([estimated, unpriced]) is None
