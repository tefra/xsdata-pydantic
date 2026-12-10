from unittest import TestCase
from xml.etree.ElementTree import QName

from pydantic import BaseModel
from xsdata.models.datatype import XmlDuration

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

        for mode in ("validation", "serialization"):
            schema = Model.model_json_schema(mode=mode)
            self.assertEqual(
                {"title": "Duration", "type": "string"},
                schema["properties"]["duration"],
            )
