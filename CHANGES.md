## 26.12 (2026-12-13)

- Support xsdata 26.11 and drop support for Python < 3.11
- Fix fixed and prohibited fields, they are now excluded from init
- Fix fields named after BaseModel attributes, e.g. `register`, `validate`
- Fix subclasses of models with circular references in other modules
- Fix circular import when importing `xsdata_pydantic.compat` first
- Generated models extend `xsdata_pydantic.models.BaseModel`, which accepts derived
  elements with an xsi:type that is not a subclass of the field type
- Register the xsdata data types on any `xsdata_pydantic` import
- Fix prepended class extensions, they now come before the BaseModel
- Fix JSON schema generation for the xsdata data types, e.g. `XmlDateTime`
- Fix classes named `Config`, they are now suffixed, e.g. `ConfigType`
- Fix pydantic 2.11 deprecation warning for `model_fields` on serialization
- Run the samples and W3C suites in CI

## 24.5 (2024-05-08)

- Support pydantic v2 models

## 22.10 ((2022-10-02)

- Initial Release
