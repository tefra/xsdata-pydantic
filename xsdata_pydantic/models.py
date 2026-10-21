from typing import Any

import pydantic
from pydantic import ModelWrapValidatorHandler, model_validator

from xsdata_pydantic.compat import DerivedElement


class BaseModel(pydantic.BaseModel):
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
