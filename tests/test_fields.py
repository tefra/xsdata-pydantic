from unittest import TestCase

from pydantic import BaseModel

from xsdata_pydantic.fields import XmlMetadata, field, get_metadata


class FieldsTests(TestCase):
    def test_field(self):
        info = field(metadata={"type": "Element"}, default=1, init=False)

        self.assertEqual(1, info.default)
        self.assertFalse(info.init)
        self.assertEqual([XmlMetadata({"type": "Element"})], info.metadata)
        self.assertEqual([], field().metadata)

    def test_get_metadata(self):
        class Parent(BaseModel):
            name: str = field(metadata={"type": "Element"}, max_length=5)
            value: str = field()

        class Child(Parent):
            pass

        fields = Child.model_fields
        self.assertEqual({"type": "Element"}, get_metadata(fields["name"]))
        self.assertEqual({}, get_metadata(fields["value"]))
