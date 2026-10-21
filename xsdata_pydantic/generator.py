from pydantic import BaseModel
from xsdata.codegen.models import Class
from xsdata.formats.dataclass.filters import Filters
from xsdata.formats.dataclass.generator import DataclassGenerator
from xsdata.models.config import GeneratorConfig

reserved_names = {
    name
    for name in (*dir(BaseModel), *dir(type(BaseModel)))
    if not name.startswith("_")
}


class PydanticGenerator(DataclassGenerator):
    """Python pydantic dataclasses code generator."""

    @classmethod
    def init_filters(cls, config: GeneratorConfig) -> Filters:
        return PydanticFilters(config)


class PydanticFilters(Filters):
    def __init__(self, config: GeneratorConfig):
        super().__init__(config)
        self.default_class_annotation = None

    def field_name(self, name: str, class_name: str) -> str:
        """Field name filter.

        Suffix names that clash with the BaseModel or its metaclass
        attributes, e.g. `register` from ABCMeta. Subclasses resolve
        inherited fields with getattr, which returns the clashing
        attribute instead of the field.
        """
        result = super().field_name(name, class_name)
        if result in reserved_names:
            return super().field_name(f"{name}_{self.field_safe_prefix}", class_name)

        return result

    def post_meta_hook(self, obj: Class) -> str | None:
        return "model_config = ConfigDict(defer_build=True)"

    def class_bases(self, obj: Class, class_name: str) -> list[str]:
        result = super().class_bases(obj, class_name)

        if not obj.extensions:
            result.insert(0, "BaseModel")
        return result

    @classmethod
    def build_import_patterns(cls) -> dict[str, dict]:
        patterns = super().build_import_patterns()
        patterns.update(
            {
                "dataclasses": {},
                "xsdata_pydantic.fields": {"field": [" = field("]},
                "pydantic": {
                    "BaseModel": ["(BaseModel"],
                    "ConfigDict": ["model_config = ConfigDict("],
                },
            }
        )

        return {key: patterns[key] for key in sorted(patterns)}
