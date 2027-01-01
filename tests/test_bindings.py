from datetime import datetime
from unittest import TestCase

from tests.fixtures.common import TypeC
from xsdata_pydantic.bindings import (
    AnyElement,
    DerivedElement,
    JsonParser,
    JsonSerializer,
    ParserConfig,
    SerializerConfig,
    TreeSerializer,
    XmlParser,
    XmlSerializer,
)


class BindingsTests(TestCase):
    def setUp(self):
        self.obj = TypeC(
            one="first",
            two=1.1,
            four=[
                datetime(2002, 1, 1, 12, 1),
                datetime(2003, 2, 5, 13, 5),
            ],
            any=AnyElement(
                children=[
                    AnyElement(qname="foo", text="bar"),
                    DerivedElement(
                        qname="bar",
                        value="1",
                        type="{http://www.w3.org/2001/XMLSchema}string",
                    ),
                    DerivedElement(
                        qname="bar",
                        value=2,
                        type="{http://www.w3.org/2001/XMLSchema}short",
                    ),
                ]
            ),
        )

    def test_xml_bindings(self):
        serializer = XmlSerializer(
            config=SerializerConfig(indent="  ", xml_declaration=False)
        )
        parser = XmlParser(config=ParserConfig(fail_on_unknown_attributes=True))
        ns_map = {
            "xs": "http://www.w3.org/2001/XMLSchema",
            "xsi": "http://www.w3.org/2001/XMLSchema-instance",
        }

        expected = (
            '<TypeC xmlns:xs="http://www.w3.org/2001/XMLSchema" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">\n'
            "  <one>first</one>\n"
            "  <two>1.1</two>\n"
            "  <three>true</three>\n"
            "  <four>01 January 2002 12:01</four>\n"
            "  <four>05 February 2003 13:05</four>\n"
            "  <foo>bar</foo>\n"
            '  <bar xsi:type="xs:string">1</bar>\n'
            '  <bar xsi:type="xs:short">2</bar>\n'
            "</TypeC>\n"
        )
        self.assertEqual(expected, serializer.render(self.obj, ns_map))
        self.assertEqual(self.obj, parser.from_string(expected))

    def test_tree_bindings(self):
        tree = TreeSerializer().render(self.obj).getroot()

        self.assertEqual("TypeC", tree.tag)
        self.assertEqual("first", tree.find("one").text)

    def test_json_bindings(self):
        result = JsonSerializer().render(self.obj)

        self.assertEqual(self.obj, JsonParser().from_string(result, TypeC))
