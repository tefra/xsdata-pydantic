from collections.abc import Mapping
from dataclasses import dataclass
from functools import partial
from types import MappingProxyType
from typing import Any

from pydantic import AfterValidator, Field
from pydantic.fields import FieldInfo


@dataclass(frozen=True)
class XmlMetadata:
    """The xsdata field metadata.

    Pydantic keeps unknown objects in the field info metadata list
    and ignores them during validation, so the field metadata
    survives model inheritance and rebuilds.

    Args:
        values: The xsdata field metadata mapping
    """

    values: MappingProxyType[str, Any]


def field(metadata: Mapping[str, Any] | None = None, **kwargs: Any) -> Any:
    """Create a pydantic field with the xsdata field metadata.

    Args:
        metadata: The xsdata field metadata mapping
        **kwargs: The pydantic field arguments
    """
    info = Field(**kwargs)
    if metadata:
        info.metadata.append(XmlMetadata(MappingProxyType(dict(metadata))))

    if info.init is False:
        info.metadata.append(AfterValidator(partial(validate_fixed, info)))

    return info


def validate_fixed(info: FieldInfo, value: Any) -> Any:
    # Pydantic ignores init=False on models, and rejecting the field
    # altogether would break validating the output of model_dump
    default = info.get_default(call_default_factory=True)
    # Nan values are never equal, compare their representation
    if value != default and repr(value) != repr(default):
        raise ValueError(f"Fixed value mismatch, `{default} != {value}`")

    return value


def get_metadata(info: FieldInfo) -> MappingProxyType[str, Any]:
    """Return the xsdata field metadata of the pydantic field info."""
    for item in info.metadata:
        if isinstance(item, XmlMetadata):
            return item.values

    return MappingProxyType({})
