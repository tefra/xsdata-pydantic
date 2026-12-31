from xsdata.codegen.models import Class
from xsdata.codegen.resolver import DependenciesResolver
from xsdata.formats.dataclass.filters import Filters
from xsdata.formats.dataclass.generator import DataclassGenerator
from xsdata.models.config import ExtensionType, GeneratorConfig, OutputFormat

from xsdata_pydantic.models import BaseModel

imported_names = {"BaseModel", "ConfigDict"}
reserved_names = imported_names.union(
    name
    for name in (*dir(BaseModel), *dir(type(BaseModel)))
    if not name.startswith("_")
)


def circular_classes(classes: list[Class]) -> list[Class]:
    """Return the classes with circular references.

    Includes the classes that extend them in the same module, since
    they copy the fields before they are resolved.
    """
    found = {obj.qname for obj in classes if has_circular_ref(obj)}
    pending = [obj for obj in classes if obj.qname not in found]
    while True:
        matches = [
            obj
            for obj in pending
            if any(ext.type.qname in found for ext in obj.extensions)
        ]
        if not matches:
            break

        for obj in matches:
            found.add(obj.qname)
            pending.remove(obj)

    return [obj for obj in classes if obj.qname in found]


def has_circular_ref(obj: Class) -> bool:
    """Return whether any field of the class has a circular reference."""
    for attr in obj.attrs:
        if attr.is_circular_ref:
            return True

        if any(choice.is_circular_ref for choice in attr.choices):
            return True

    return False


class PydanticGenerator(DataclassGenerator):
    """Python pydantic dataclasses code generator."""

    @classmethod
    def init_filters(cls, config: GeneratorConfig) -> Filters:
        return PydanticFilters(config)

    def render_module(
        self,
        resolver: DependenciesResolver,
        classes: list[Class],
    ) -> str:
        """Render the module and resolve the fields with circular references.

        Pydantic can't resolve circular references until the module
        defines every class. Subclasses in other modules copy the
        unresolved fields and evaluate them in their own module, where
        the referenced names don't exist. Resolve the fields at the end
        of the module, before any other module subclasses the models.
        """
        output = super().render_module(resolver, classes)
        names = [self.filters.class_name(obj.name) for obj in circular_classes(classes)]
        if not names:
            return output

        resolves = "\n".join(f"{name}.resolve_fields()" for name in names)
        return f"{output.rstrip()}\n\n\n{resolves}\n"


class PydanticFilters(Filters):
    @classmethod
    def build_class_annotation(cls, fmt: OutputFormat) -> str:
        """Pydantic models don't need a class decorator."""
        return ""

    def class_name(self, name: str) -> str:
        """Class name filter.

        Suffix the names that clash with the imports, and `Config`,
        which pydantic rejects next to the `model_config`.
        """
        result = super().class_name(name)
        if result == "Config" or result in imported_names:
            return super().class_name(f"{name}_{self.class_safe_prefix}")

        return result

    def field_name(self, name: str, class_name: str) -> str:
        """Field name filter.

        Suffix names that clash with the imports, the BaseModel or its
        metaclass attributes, e.g. `register` from ABCMeta. Subclasses resolve
        inherited fields with getattr, which returns the clashing
        attribute instead of the field.
        """
        result = super().field_name(name, class_name)
        if result in reserved_names:
            return super().field_name(f"{name}_{self.field_safe_prefix}", class_name)

        return result

    def post_meta_hook(self, obj: Class) -> str | None:
        if self.format.frozen:
            return "model_config = ConfigDict(defer_build=True, frozen=True)"

        return "model_config = ConfigDict(defer_build=True)"

    def class_bases(self, obj: Class, class_name: str) -> list[str]:
        """Class bases filter.

        Classes without extensions extend the BaseModel, after the
        prepended class extensions and before the appended ones.
        """
        result = super().class_bases(obj, class_name)
        if obj.extensions:
            return result

        prepended = {
            ext.func_name
            for ext in self.extensions[ExtensionType.CLASS]
            if ext.prepend and ext.pattern.match(class_name)
        }
        result.insert(len(prepended), "BaseModel")
        return result

    @classmethod
    def build_import_patterns(cls) -> dict[str, dict]:
        patterns = super().build_import_patterns()
        patterns.update(
            {
                "dataclasses": {},
                "xsdata_pydantic.fields": {"field": [" = field("]},
                "pydantic": {"ConfigDict": ["model_config = ConfigDict("]},
                "xsdata_pydantic.models": {"BaseModel": ["(BaseModel", ", BaseModel"]},
            }
        )

        return {key: patterns[key] for key in sorted(patterns)}
