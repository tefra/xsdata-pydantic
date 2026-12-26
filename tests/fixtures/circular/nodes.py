from __future__ import annotations

from pydantic import ConfigDict

from xsdata_pydantic.fields import field
from xsdata_pydantic.models import BaseModel


class Node(BaseModel):
    model_config = ConfigDict(defer_build=True)

    leaf: None | Leaf = field(default=None)


class Leaf(BaseModel):
    model_config = ConfigDict(defer_build=True)

    value: int = field()
    parent: None | Node = field(default=None)


Node.resolve_fields()
