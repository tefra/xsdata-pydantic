from __future__ import annotations

from pydantic import ConfigDict

from tests.fixtures.circular.nodes import Node


class SubNode(Node):
    model_config = ConfigDict(defer_build=True)
