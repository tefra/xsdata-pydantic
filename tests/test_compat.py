import subprocess
import sys
import warnings
from dataclasses import MISSING
from unittest import TestCase

from pydantic import BaseModel
from xsdata.formats.dataclass.compat import class_types

from xsdata_pydantic.compat import AnyElement, DerivedElement, FieldInfo, Pydantic
from xsdata_pydantic.fields import field


class PydanticTests(TestCase):
    def setUp(self) -> None:
        super().setUp()
        self.class_type = class_types.get_type("pydantic")

    def test_class_type(self):
        self.assertIsInstance(self.class_type, Pydantic)

    def test_import_compat_first(self):
        script = (
            "import xsdata_pydantic.compat\n"
            "from xsdata.formats.dataclass.compat import class_types\n"
            "print(type(class_types.get_type('pydantic')).__name__)"
        )
        result = subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True, check=True
        )
        self.assertEqual("Pydantic\n", result.stdout)

    def test_property_any_element(self):
        self.assertIs(self.class_type.any_element, AnyElement)

    def test_property_derived_element(self):
        self.assertIs(self.class_type.derived_element, DerivedElement)

    def test_get_fields(self):
        class Model(BaseModel):
            name: str = field(metadata={"type": "Element"})
            fixed: int = field(init=False, default=1, metadata={"type": "Attribute"})
            items: list[str] = field(default_factory=list)

        result = list(self.class_type.get_fields(Model))
        expected = [
            FieldInfo(
                name="name",
                init=True,
                metadata={"type": "Element"},
                default=MISSING,
                default_factory=MISSING,
            ),
            FieldInfo(
                name="fixed",
                init=False,
                metadata={"type": "Attribute"},
                default=1,
                default_factory=MISSING,
            ),
            FieldInfo(
                name="items",
                init=True,
                metadata={},
                default=MISSING,
                default_factory=list,
            ),
        ]
        self.assertEqual(expected, result)

        with warnings.catch_warnings():
            warnings.simplefilter("error")
            result = list(self.class_type.get_fields(Model(name="a")))

        self.assertEqual(expected, result)
