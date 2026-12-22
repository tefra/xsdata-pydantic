from typing import TYPE_CHECKING, Any, dataclass_transform

import pydantic
from pydantic import Field, ModelWrapValidatorHandler, model_validator

from xsdata_pydantic.compat import DerivedElement
from xsdata_pydantic.fields import field

# Type checkers need the private import, at runtime avoid depending on it
if TYPE_CHECKING:
    from pydantic._internal._model_construction import ModelMetaclass
else:
    ModelMetaclass = type(pydantic.BaseModel)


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
