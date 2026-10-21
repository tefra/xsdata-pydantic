import os
from pathlib import Path

from click.testing import CliRunner
from xsdata.cli import cli
from xsdata.models.config import GeneratorConfig
from xsdata.utils.testing import FactoryTestCase

from xsdata_pydantic.generator import PydanticFilters, PydanticGenerator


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


class PydanticFiltersTests(FactoryTestCase):
    def setUp(self):
        super().setUp()
        self.filters = PydanticFilters(GeneratorConfig())

    def test_field_name(self):
        self.assertEqual("register_value", self.filters.field_name("register", "A"))
        self.assertEqual("mro_value", self.filters.field_name("mro", "A"))
        self.assertEqual("validate_value", self.filters.field_name("validate", "A"))
        self.assertEqual("model", self.filters.field_name("model", "A"))
        self.assertEqual("for_value", self.filters.field_name("for", "A"))
