from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.api.edgartools.standard_terms import (
    BALANCE_ROOT_SIDES,
    EQUITY_PARENTS,
    Side,
)
from src.models.statement import Statement, bool_flag


@dataclass(frozen=True)
class BalanceLeaf:
    row_id: str
    label: str
    side: Side
    is_equity: bool
    chain_weight: float
    raw_value: float
    display_value: float

    @property
    def contribution(self) -> float:
        return self.chain_weight * self.raw_value


def balance_leaves(balance: Statement, period: str) -> list[BalanceLeaf]:
    edges = balance.calc_edges
    edges = edges[edges["period"] == period]
    parent = dict(zip(edges["concept"], edges["parent_concept"], strict=True))
    edge_weight = dict(zip(edges["concept"], edges["weight"], strict=True))
    parents = set(parent.values())
    frame = balance.frame
    rows = frame[~bool_flag(frame, "dimension") & ~bool_flag(frame, "abstract")]
    values = pd.to_numeric(rows[period], errors="coerce")
    signs = rows["preferred_sign"] if "preferred_sign" in rows.columns else None
    leaves: list[BalanceLeaf] = []
    for index, row in rows.iterrows():
        value, concept = values[index], row["concept"]
        if concept in parents or pd.isna(value):
            continue
        chain, node, weight = [concept], concept, 1.0
        while node in parent and parent[node] not in chain:
            weight *= float(edge_weight[node])
            node = parent[node]
            chain.append(node)
        side = BALANCE_ROOT_SIDES.get(chain[-1])
        if side is None:
            continue
        sign = -1.0 if signs is not None and signs[index] == -1 else 1.0
        leaves.append(
            BalanceLeaf(
                row_id=str(row["row_id"]),
                label=str(row["label"]),
                side=side,
                is_equity=any(c in EQUITY_PARENTS for c in chain),
                chain_weight=weight,
                raw_value=float(value),
                display_value=sign * float(value),
            )
        )
    return leaves
