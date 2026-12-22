"""Pydantic core schemas for the xsdata data types."""

from collections.abc import Callable
from typing import Any
from xml.etree.ElementTree import QName

from pydantic_core import core_schema
from xsdata.formats.converter import converter
from xsdata.models.datatype import XmlDate, XmlDateTime, XmlDuration, XmlPeriod, XmlTime


def set_validator(data_type: Any):
    def validator(
        cls: Any,
        _source_type: Any,
        _handler: Callable[[Any], core_schema.CoreSchema],
    ) -> core_schema.CoreSchema:
        conv = converter.type_converter(data_type)
        instance_schema = core_schema.is_instance_schema(data_type)

        def parse(value: Any) -> Any:
            return conv.deserialize(value) if isinstance(value, str) else value

        return core_schema.json_or_python_schema(
            json_schema=core_schema.chain_schema(
                [
                    core_schema.str_schema(),
                    core_schema.no_info_plain_validator_function(conv.deserialize),
                ]
            ),
            python_schema=core_schema.lax_or_strict_schema(
                lax_schema=core_schema.no_info_before_validator_function(
                    parse, instance_schema
                ),
                strict_schema=instance_schema,
            ),
            serialization=core_schema.plain_serializer_function_ser_schema(
                conv.serialize, return_schema=core_schema.str_schema()
            ),
        )

    setattr(data_type, "__get_pydantic_core_schema__", classmethod(validator))  # noqa


for data_type in (XmlDate, XmlDateTime, XmlTime, XmlDuration, XmlPeriod, QName):
    set_validator(data_type)
