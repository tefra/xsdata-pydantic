from unittest import TestCase

from xsdata_pydantic.compat import DerivedElement
from xsdata_pydantic.fields import field
from xsdata_pydantic.models import BaseModel


class BaseModelTests(TestCase):
    def test_accept_derived_element(self):
        class Item(BaseModel):
            name: str = field()

        class Other(BaseModel):
            code: int = field()

        class Order(BaseModel):
            item: Item = field()

        derived = DerivedElement(qname="item", value=Other(code=1), type="other")

        self.assertIs(derived, Order(item=derived).item)
        self.assertEqual(Item(name="a"), Order(item={"name": "a"}).item)
