from unittest import TestCase

from pydantic import ConfigDict, ValidationError, model_validator

from tests.fixtures.circular.nodes import Leaf, Node
from xsdata_pydantic.compat import AnyElement, DerivedElement, Pydantic
from xsdata_pydantic.fields import field
from xsdata_pydantic.models import BaseModel
from xsdata_pydantic.validators import parser_validator


class ValidatorsTests(TestCase):
    def setUp(self):
        self.create = Pydantic().create

    def test_create(self):
        leaf = self.create(Leaf, {"value": "3"})
        derived = DerivedElement(qname="a", value=leaf)

        self.assertEqual(3, leaf.value)
        self.assertIs(leaf, self.create(Node, {"leaf": leaf}).leaf)
        self.assertIs(derived, self.create(Node, {"leaf": derived}).leaf)
        self.assertEqual(AnyElement(text="a"), self.create(AnyElement, {"text": "a"}))

    def test_create_with_invalid_params(self):
        for clazz, params in (
            (Leaf, {}),
            (Leaf, {"value": "a"}),
            (Node, {"leaf": Node()}),
            (Node, {"leaf": {"value": 1}}),
        ):
            with self.subTest(params=params), self.assertRaises(ValidationError):
                self.create(clazz, params)

    def test_create_with_custom_model(self):
        class Item(BaseModel):
            model_config = ConfigDict(defer_build=True)
            name: str = field()
            note: str = field(default="")

            def __init__(self, **kwargs):
                super().__init__(**{"note": "init", **kwargs})

            @model_validator(mode="after")
            def check(self):
                if self.name == "bad":
                    raise ValueError("bad name")
                return self

        self.assertEqual("init", self.create(Item, {"name": "a"}).note)
        with self.assertRaises(ValidationError):
            self.create(Item, {"name": "bad"})

    def test_parser_validator_leaves_the_model_unchanged(self):
        class Child(BaseModel):
            model_config = ConfigDict(defer_build=True)
            value: int = field()

        class Parent(BaseModel):
            model_config = ConfigDict(defer_build=True)
            child: Child = field()

        parser_validator(Parent)

        self.assertFalse(Parent.__pydantic_complete__)
        self.assertEqual(1, Parent(child={"value": 1}).child.value)
        self.assertIn("Child", Parent.model_json_schema()["$defs"])
