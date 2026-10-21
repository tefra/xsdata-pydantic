from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

from pydantic import Field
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

    return info


def get_metadata(info: FieldInfo) -> MappingProxyType[str, Any]:
    """Return the xsdata field metadata of the pydantic field info."""
    for item in info.metadata:
        if isinstance(item, XmlMetadata):
            return item.values

    return MappingProxyType({})
