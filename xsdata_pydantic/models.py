from contextvars import ContextVar
from typing import TYPE_CHECKING, Any, dataclass_transform

import pydantic
from pydantic import (
    Field,
    GetCoreSchemaHandler,
    ModelWrapValidatorHandler,
    model_validator,
)
from pydantic_core import CoreSchema, core_schema

from xsdata_pydantic.compat import DerivedElement
from xsdata_pydantic.fields import field
from xsdata_pydantic.validators import parsed_model

# Type checkers need the private import, at runtime avoid depending on it
if TYPE_CHECKING:
    from pydantic._internal._model_construction import ModelMetaclass
else:
    ModelMetaclass = type(pydantic.BaseModel)


resolving_fields: ContextVar[bool] = ContextVar("resolving_fields", default=False)


class FieldsResolvedError(Exception):
    """Stops a model rebuild after pydantic resolves the field types."""


@dataclass_transform(kw_only_default=True, field_specifiers=(field, Field))
class XmlModelMetaclass(ModelMetaclass):
    """Lets type checkers recognize the xsdata fields."""


class BaseModel(pydantic.BaseModel, metaclass=XmlModelMetaclass):
    """Base class for the generated models.

    The parser wraps elements with an xsi:type that is not a subclass
    of the field type in a DerivedElement. Accept the wrapper as is,
    the parser has already bound its value to the xsi:type.
    """

    @model_validator(mode="wrap")
    @classmethod
    def accept_derived_element(
        cls, value: Any, handler: ModelWrapValidatorHandler[Any]
    ) -> Any:
        """Return derived elements as is, validate any other value."""
        if isinstance(value, DerivedElement):
            return value

        return handler(value)

    @classmethod
    def __get_pydantic_core_schema__(
        cls, source: Any, handler: GetCoreSchemaHandler
    ) -> CoreSchema:
        """Generate only the part of the schema the caller needs.

        Stop if that's only the field types. The parsers have validated the
        nested models already, for them it's enough to check the class.
        """
        if resolving_fields.get():
            raise FieldsResolvedError

        if parsed_model.get() not in (None, cls):
            return core_schema.is_instance_schema(
                (cls, DerivedElement), cls_repr=cls.__name__
            )

        return handler(source)

    @classmethod
    def resolve_fields(cls) -> None:
        """Resolve the field types, without building the validator.

        Validators include everything the model can reach, for big schemas
        that's gigabytes of memory. Pydantic stores the resolved fields before
        it asks for the core schema, and builds the validator on first use.
        """
        # Pydantic looks up types in the locals of this method too, the
        # underscore avoids hiding a generated class
        _token = resolving_fields.set(True)
        try:
            cls.model_rebuild()
        except FieldsResolvedError:
            pass
        finally:
            resolving_fields.reset(_token)
