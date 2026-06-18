from __future__ import annotations

from typing import Any, Optional
from dataclasses import dataclass, field


@dataclass
class RequestedDimension:
    pass


@dataclass
class NamedDimension(RequestedDimension):
    name: str


@dataclass
class DerivedDimension(RequestedDimension):
    expr: str
    alias: str


@dataclass
class RequestedMetric:
    pass


@dataclass
class NamedMetric(RequestedMetric):
    name: str


@dataclass
class DerivedMetric(RequestedMetric):
    expr: str
    alias: str


@dataclass
class ParsedSemanticRequest:
    semantic_view_ref: str
    dimensions: list[RequestedDimension] = field(default_factory=list)
    metrics: list[RequestedMetric] = field(default_factory=list)
    where_clause: Optional[str] = None
    order_by: list["RequestedOrderBy"] = field(default_factory=list)
    limit: int | None = None


@dataclass
class SemanticObject:
    name: str
    object_type: str
    expr: str
    data_type: Optional[str] = None
    table_name: Optional[str] = None
    ai_context: dict[str, Any] | None = None


@dataclass
class SemanticTable:
    name: str
    physical_schema: Optional[str]
    physical_table: str
    alias: str
    dimensions: dict[str, SemanticObject]
    metrics: dict[str, SemanticObject]
    facts: dict[str, SemanticObject]
    primary_key_columns: list[str] = field(default_factory=list)
    ai_context: dict[str, Any] | None = None


@dataclass
class SemanticJoin:
    left_table: str
    right_table: str
    join_type: str
    join_expr: str
    ai_context: dict[str, Any] | None = None


@dataclass
class SemanticViewRegistry:
    view_name: str
    tables: dict[str, SemanticTable]
    joins: list[SemanticJoin]
    ai_context: dict[str, Any] | None = None

    @property
    def dimensions(self) -> dict[str, SemanticObject]:
        return {
            f"{table_name}.{object_name}": table.dimensions[object_name]
            for table_name, table in sorted(self.tables.items())
            for object_name in sorted(table.dimensions)
        }

    @property
    def metrics(self) -> dict[str, SemanticObject]:
        return {
            f"{table_name}.{object_name}": table.metrics[object_name]
            for table_name, table in sorted(self.tables.items())
            for object_name in sorted(table.metrics)
        }


@dataclass
class ResolvedDimension:
    request_name: str
    table_name: str
    alias: str
    expr_sql: str
    object_type: str


@dataclass
class ResolvedMetric:
    request_name: str
    table_name: str
    alias: str
    expr_sql: str


@dataclass
class ResolvedBaseExpression:
    alias: str
    expr_sql: str


@dataclass
class ResolvedDerivedDimension:
    alias: str
    expr_sql: str


@dataclass
class ResolvedDerivedMetric:
    alias: str
    expr_sql: str


@dataclass
class RequestedOrderBy:
    name: str
    descending: bool = False


@dataclass
class ResolvedOrderBy:
    name: str
    descending: bool = False


@dataclass
class QueryPlan:
    semantic_view_ref: str
    from_table: str
    from_alias: str
    joins: list[SemanticJoin]
    dimensions: list[ResolvedDimension]
    base_expressions: list[ResolvedBaseExpression]
    metrics: list[ResolvedMetric]
    derived_dimensions: list[ResolvedDerivedDimension]
    derived_metrics: list[ResolvedDerivedMetric]
    output_dimensions: list[str]
    output_metrics: list[str]
    where_clause: Optional[str]
    order_by: list[ResolvedOrderBy] = field(default_factory=list)
    limit: int | None = None


@dataclass
class LoadResult:
    ok: bool
    view_name: str
    validated_only: bool


@dataclass
class CompiledSemanticQuery:
    request: str
    parsed_request: ParsedSemanticRequest
    plan: QueryPlan
    sql: str
