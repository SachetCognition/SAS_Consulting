"""Unit tests for schema registry."""
import pytest
from pyspark.sql.types import StructType
from src.ingestion.schema_registry import get_schema, SCHEMAS


class TestSchemaRegistry:
    def test_get_adsl(self):
        schema = get_schema("adsl")
        assert isinstance(schema, StructType)
        field_names = [f.name for f in schema.fields]
        assert "usubjid" in field_names
        assert "trt01p" in field_names

    def test_get_adlbc(self):
        schema = get_schema("adlbc")
        field_names = [f.name for f in schema.fields]
        assert "paramcd" in field_names
        assert "aval" in field_names

    def test_get_adtte(self):
        schema = get_schema("adtte")
        field_names = [f.name for f in schema.fields]
        assert "cnsr" in field_names
        assert "evntdesc" in field_names

    def test_case_insensitive(self):
        schema = get_schema("ADSL")
        assert isinstance(schema, StructType)

    def test_unknown_domain_raises(self):
        with pytest.raises(KeyError):
            get_schema("unknown_domain")

    def test_all_schemas_registered(self):
        assert "adsl" in SCHEMAS
        assert "adlbc" in SCHEMAS
        assert "adtte" in SCHEMAS
