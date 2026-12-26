from collections.abc import Iterator
from dataclasses import MISSING, dataclass
from types import MappingProxyType
from typing import Any, Generic, TypeVar

from pydantic import BaseModel
from pydantic_core import PydanticUndefined
from xsdata.formats.dataclass.compat import Dataclasses, class_types
from xsdata.formats.dataclass.models.elements import XmlType

from xsdata_pydantic.fields import field, get_metadata
from xsdata_pydantic.validators import parser_validator

T = TypeVar("T", bound=object)


@dataclass(slots=True)
class FieldInfo:
    name: str
    init: bool
    metadata: MappingProxyType[Any, Any]
    default: Any
    default_factory: Any


class AnyElement(BaseModel):
    """
    Generic model to bind xml document data to wildcard fields.

    :param qname: The element's qualified name
    :param text: The element's text content
    :param tail: The element's tail content
    :param children: The element's list of child elements.
    :param attributes: The element's key-value attribute mappings.
    """

    qname: str | None = field(default=None)
    text: str | None = field(default=None)
    tail: str | None = field(default=None)
    children: list[object] = field(
        default_factory=list, metadata={"type": XmlType.WILDCARD}
    )
    attributes: dict[str, str] = field(
        default_factory=dict, metadata={"type": XmlType.ATTRIBUTES}
    )


class DerivedElement(BaseModel, Generic[T]):
    """
    Generic model wrapper for type substituted elements.

    Example: eg. <b xsi:type="a">...</b>

    :param qname: The element's qualified name
    :param value: The wrapped value
    :param type: The real xsi:type
    """

    qname: str
    value: T
    type: str | None = None


class Pydantic(Dataclasses):
    @property
    def any_element(self) -> type:
        return AnyElement

    @property
    def derived_element(self) -> type:
        return DerivedElement

    def is_model(self, obj: Any) -> bool:
        clazz = obj if isinstance(obj, type) else type(obj)

        return issubclass(clazz, BaseModel)

    def create(self, clazz: Any, params: dict[str, Any]) -> Any:
        return parser_validator(clazz).validate_python(params)

    def get_fields(self, obj: Any) -> Iterator[FieldInfo]:
        clazz = type(obj) if isinstance(obj, BaseModel) else obj
        for name, info in clazz.model_fields.items():
            yield FieldInfo(
                name=name,
                init=info.init is not False,
                metadata=get_metadata(info),
                default=info.default
                if info.default is not PydanticUndefined
                else MISSING,
                default_factory=info.default_factory
                if info.default_factory
                else MISSING,
            )


class_types.register("pydantic", Pydantic())
