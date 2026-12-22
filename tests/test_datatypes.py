from unittest import TestCase
from xml.etree.ElementTree import QName

from pydantic import BaseModel, ValidationError
from xsdata.models.datatype import XmlDate, XmlDuration

from xsdata_pydantic.fields import field


class DatatypesTests(TestCase):
    def test_set_validator(self):
        class Model(BaseModel):
            duration: XmlDuration = field()
            qname: QName = field()

        obj = Model.model_validate_json('{"duration": "P1D", "qname": "{a}b"}')

        self.assertEqual(XmlDuration("P1D"), obj.duration)
        self.assertEqual(QName("{a}b"), obj.qname)
        self.assertEqual('{"duration":"P1D","qname":"{a}b"}', obj.model_dump_json())
        self.assertEqual(obj, Model.model_validate(obj.model_dump()))

        for mode in ("validation", "serialization"):
            schema = Model.model_json_schema(mode=mode)
            self.assertEqual(
                {"title": "Duration", "type": "string"},
                schema["properties"]["duration"],
            )

    def test_set_validator_with_strings(self):
        class Model(BaseModel):
            value: XmlDate | str = field()
            date: XmlDate | None = field(default=None)

        self.assertEqual("2020-01-02", Model(value="2020-01-02").value)

        with self.assertRaises(ValidationError) as cm:
            Model(value="a", date="nope")

        self.assertEqual([("date",)], [err["loc"] for err in cm.exception.errors()])

        with self.assertRaises(ValidationError):
            Model.model_validate({"value": "a", "date": "2020-01-02"}, strict=True)
