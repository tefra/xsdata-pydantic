## 27.1 (2027-01-01)

**Breaking changes**

- Reject values that differ from the fixed value of a field
  ([#58](https://github.com/tefra/xsdata-pydantic/pull/58))
- Require pydantic 2.11 ([#64](https://github.com/tefra/xsdata-pydantic/pull/64))
- Let type checkers recognize the xsdata fields, they may report new errors, and the new
  metaclass conflicts with models like SQLModel
  ([#59](https://github.com/tefra/xsdata-pydantic/pull/59))

**Features**

- Add the `TreeSerializer` shortcut
  ([#62](https://github.com/tefra/xsdata-pydantic/pull/62))
- Add the configs, `AnyElement` and `DerivedElement` to `xsdata_pydantic.bindings`
  ([#68](https://github.com/tefra/xsdata-pydantic/pull/68))

**Fixes**

- Fix running out of memory with big schemas like NeTEx, generate the models again to
  import them with less memory ([#64](https://github.com/tefra/xsdata-pydantic/pull/64))
- Generate frozen models with the frozen option
  ([#58](https://github.com/tefra/xsdata-pydantic/pull/58))
- Accept strings for the xsdata data types, e.g. `XmlDateTime`
  ([#58](https://github.com/tefra/xsdata-pydantic/pull/58))
- Rename classes named `BaseModel` and `ConfigDict`, the generated code failed
  ([#67](https://github.com/tefra/xsdata-pydantic/pull/67))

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
