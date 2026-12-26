from contextvars import ContextVar
from functools import cache

from pydantic import TypeAdapter
from xsdata.formats.types import T

parsed_model: ContextVar[type | None] = ContextVar("parsed_model", default=None)


@cache
def parser_validator(clazz: type[T]) -> TypeAdapter[T]:
    """Build a validator that only checks the class of nested models.

    A full validator includes a copy of every model the class can reach.
    The parsers don't need it, they validate nested models first.
    """
    token = parsed_model.set(clazz)
    try:
        adapter = TypeAdapter(clazz)
        # The models defer building their validators
        adapter.rebuild()
    finally:
        parsed_model.reset(token)

    return adapter
