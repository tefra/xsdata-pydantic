import os
from pathlib import Path
from unittest import mock

from click.testing import CliRunner
from xsdata.cli import cli
from xsdata.codegen.resolver import DependenciesResolver
from xsdata.formats.dataclass.generator import DataclassGenerator
from xsdata.formats.dataclass.serializers.config import SerializerConfig
from xsdata.models.config import ExtensionType, GeneratorConfig, GeneratorExtension
from xsdata.utils.testing import (
    AttrFactory,
    AttrTypeFactory,
    ClassFactory,
    ExtensionFactory,
    FactoryTestCase,
    load_class,
)
from xsdata.utils.text import original_case

from xsdata_pydantic.bindings import XmlParser, XmlSerializer
from xsdata_pydantic.generator import (
    PydanticFilters,
    PydanticGenerator,
    circular_classes,
    has_circular_ref,
)


class PydanticGeneratorTests(FactoryTestCase):
    def setUp(self):
        super().setUp()
        config = GeneratorConfig()
        self.generator = PydanticGenerator(config)

    def test_complete(self):
        runner = CliRunner()
        schema = Path(__file__).parent.joinpath("fixtures/schemas/po.xsd")
        os.chdir(Path(__file__).parent.parent)

        result = runner.invoke(
            cli,
            [
                "generate",
                str(schema),
                "--package",
                "tests.fixtures.po.models",
                "--structure-style=single-package",
                "--output",
                "pydantic",
                "--config",
                "tests/fixtures/pydantic.conf.xml",
            ],
            catch_exceptions=True,
        )

        self.assertIsNone(result.exception)

        clazz = load_class(result.output, "PurchaseOrder")
        sample = schema.with_suffix(".xml").read_text()
        serializer = XmlSerializer(config=SerializerConfig(indent="  "))
        obj = XmlParser().from_string(sample, clazz)

        self.assertEqual(sample, serializer.render(obj, ns_map={None: "foo"}))

    @mock.patch.object(DataclassGenerator, "render_module", return_value="output\n")
    def test_render_module(self, *args):
        resolver = DependenciesResolver({})
        circular = AttrTypeFactory.create(qname="a", circular=True)
        classes = [
            ClassFactory.create(
                qname="a", attrs=[AttrFactory.create(types=[circular])]
            ),
            ClassFactory.create(qname="b"),
        ]

        result = self.generator.render_module(resolver, classes)

        self.assertEqual("output\n\n\nA.resolve_fields()\n", result)
        self.assertEqual(
            "output\n", self.generator.render_module(resolver, classes[1:])
        )


class CircularClassesTests(FactoryTestCase):
    def test_circular_classes(self):
        circular = AttrTypeFactory.create(qname="a", circular=True)
        first = ClassFactory.create(
            qname="a", attrs=[AttrFactory.create(types=[circular])]
        )
        second = ClassFactory.create(qname="b")
        third = ClassFactory.create(
            qname="c",
            extensions=[ExtensionFactory.reference("d")],
        )
        fourth = ClassFactory.create(
            qname="d",
            extensions=[ExtensionFactory.reference("a")],
        )

        result = circular_classes([first, second, third, fourth])

        self.assertEqual([first, third, fourth], result)

    def test_has_circular_ref(self):
        circular = AttrTypeFactory.create(qname="a", circular=True)
        obj = ClassFactory.create(attrs=[AttrFactory.create()])
        self.assertFalse(has_circular_ref(obj))

        obj.attrs.append(
            AttrFactory.create(choices=[AttrFactory.create(types=[circular])])
        )
        self.assertTrue(has_circular_ref(obj))

        obj.attrs = [AttrFactory.create(types=[circular.clone()])]
        self.assertTrue(has_circular_ref(obj))


class PydanticFiltersTests(FactoryTestCase):
    def setUp(self):
        super().setUp()
        self.filters = PydanticFilters(GeneratorConfig())

    def test_class_name(self):
        self.assertEqual("ConfigType", self.filters.class_name("config"))
        self.assertEqual("Configs", self.filters.class_name("configs"))
        self.assertEqual("BaseModelType", self.filters.class_name("BaseModel"))
        self.assertEqual("ConfigDictType", self.filters.class_name("ConfigDict"))

    def test_field_name(self):
        self.assertEqual("register_value", self.filters.field_name("register", "A"))
        self.assertEqual("mro_value", self.filters.field_name("mro", "A"))
        self.assertEqual("validate_value", self.filters.field_name("validate", "A"))
        self.assertEqual("model", self.filters.field_name("model", "A"))
        self.assertEqual("for_value", self.filters.field_name("for", "A"))

        self.filters.field_case = original_case
        self.assertEqual("BaseModel_value", self.filters.field_name("BaseModel", "A"))

    def test_post_meta_hook(self):
        obj = ClassFactory.create()
        self.assertEqual(
            "model_config = ConfigDict(defer_build=True)",
            self.filters.post_meta_hook(obj),
        )

        self.filters.format.frozen = True
        self.assertEqual(
            "model_config = ConfigDict(defer_build=True, frozen=True)",
            self.filters.post_meta_hook(obj),
        )

    def test_class_bases(self):
        etp = ExtensionType.CLASS
        self.filters.extensions[etp] = [
            GeneratorExtension(
                type=etp, class_name="A", import_string="m.First", prepend=True
            ),
            GeneratorExtension(
                type=etp, class_name="A", import_string="m.Last", prepend=False
            ),
        ]
        obj = ClassFactory.create()

        self.assertEqual(
            ["First", "BaseModel", "Last"], self.filters.class_bases(obj, "A")
        )
        self.assertEqual(["BaseModel"], self.filters.class_bases(obj, "B"))

        obj.extensions = [ExtensionFactory.reference("c")]
        self.assertEqual(["C"], self.filters.class_bases(obj, "A"))
