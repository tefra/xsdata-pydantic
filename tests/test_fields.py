from unittest import TestCase

from pydantic import BaseModel, ValidationError

from xsdata_pydantic.fields import field, get_metadata


class FieldsTests(TestCase):
    def test_field(self):
        info = field(metadata={"type": "Element"}, default=1, init=False)

        self.assertEqual(1, info.default)
        self.assertFalse(info.init)
        self.assertEqual({"type": "Element"}, get_metadata(info))
        self.assertEqual([], field().metadata)

    def test_field_with_fixed_value(self):
        class Model(BaseModel):
            country: str = field(init=False, default="US")
            number: float = field(init=False, default=float("nan"))
            tokens: list[str] = field(init=False, default_factory=lambda: ["a"])

        obj = Model.model_validate(Model().model_dump())
        self.assertEqual("US", obj.country)

        with self.assertRaises(ValidationError) as cm:
            Model(country="UK", number=1.0, tokens=["b"])

        self.assertEqual(
            [("country",), ("number",), ("tokens",)],
            [err["loc"] for err in cm.exception.errors()],
        )

    def test_get_metadata(self):
        class Parent(BaseModel):
            name: str = field(metadata={"type": "Element"}, max_length=5)
            value: str = field()

        class Child(Parent):
            pass

        fields = Child.model_fields
        self.assertEqual({"type": "Element"}, get_metadata(fields["name"]))
        self.assertEqual({}, get_metadata(fields["value"]))
