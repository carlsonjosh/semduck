from semduck import get_semantic_view, load_semantic_yaml
from semduck.types import SemanticObject, SemanticTable, SemanticViewRegistry


VALID_YAML = """
name: sample
ai_context:
  concepts:
    - concept_id: region
      concept_kind: dimension
      phrases: [region, regions]
tables:
  - name: orders
    base_table:
      schema: mart
      table: orders_base
    primary_key:
      columns: [order_id]
    dimensions:
      - name: region
        expr: region
        ai_context:
          concept_id: region
          phrases: [region, regions]
    metrics:
      - name: order_count
        expr: count(order_id)
        ai_context:
          concept_id: order_count
          phrases: [order count]
"""


def test_registry_loads_and_reads(conn):
    result = load_semantic_yaml(conn, VALID_YAML)
    assert result.validated_only is False

    registry = get_semantic_view(conn, "sample")
    assert registry.view_name == "sample"
    assert registry.ai_context is not None
    assert "orders" in registry.tables
    assert "region" in registry.tables["orders"].dimensions
    assert "order_count" in registry.tables["orders"].metrics
    assert registry.tables["orders"].dimensions["region"].ai_context == {
        "concept_id": "region",
        "phrases": ["region", "regions"],
    }
    assert registry.dimensions == {
        "orders.region": registry.tables["orders"].dimensions["region"]
    }
    assert registry.metrics == {
        "orders.order_count": registry.tables["orders"].metrics["order_count"]
    }


def test_view_level_objects_are_qualified_and_preserve_duplicate_names():
    shared_dimension = SemanticObject("region", "dimension", "region")
    orders_metric = SemanticObject("count", "metric", "count(order_id)")
    customers_metric = SemanticObject("count", "metric", "count(customer_id)")
    registry = SemanticViewRegistry(
        view_name="sample",
        tables={
            "orders": SemanticTable(
                name="orders",
                physical_schema=None,
                physical_table="orders",
                alias="orders",
                dimensions={"region": shared_dimension},
                metrics={"count": orders_metric},
                facts={},
            ),
            "customers": SemanticTable(
                name="customers",
                physical_schema=None,
                physical_table="customers",
                alias="customers",
                dimensions={"region": shared_dimension},
                metrics={"count": customers_metric},
                facts={},
            ),
        },
        joins=[],
    )

    assert registry.dimensions == {
        "customers.region": shared_dimension,
        "orders.region": shared_dimension,
    }
    assert registry.metrics == {
        "customers.count": customers_metric,
        "orders.count": orders_metric,
    }


def test_view_level_object_mappings_are_snapshots():
    registry = SemanticViewRegistry(view_name="empty", tables={}, joins=[])

    assert registry.dimensions == {}
    assert registry.metrics == {}

    dimensions = registry.dimensions
    dimensions["temporary.value"] = SemanticObject("value", "dimension", "value")
    assert registry.dimensions == {}


def test_replace_existing(conn):
    load_semantic_yaml(conn, VALID_YAML)
    replacement = """
name: sample
tables:
  - name: orders
    base_table:
      table: orders_base
    dimensions:
      - name: country
        expr: country
"""
    load_semantic_yaml(conn, replacement)
    registry = get_semantic_view(conn, "sample")
    assert "country" in registry.tables["orders"].dimensions
    assert "region" not in registry.tables["orders"].dimensions
