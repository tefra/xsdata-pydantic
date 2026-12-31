# xsdata-pydantic: pydantic models for your XML

[![Tests](https://github.com/tefra/xsdata-pydantic/workflows/tests/badge.svg)](https://github.com/tefra/xsdata-pydantic/actions)
[![Coverage](https://codecov.io/gh/tefra/xsdata-pydantic/branch/main/graph/badge.svg)](https://codecov.io/gh/tefra/xsdata-pydantic)
[![PyPI](https://img.shields.io/pypi/v/xsdata-pydantic.svg)](https://pypi.org/project/xsdata-pydantic/)
[![Python versions](https://img.shields.io/pypi/pyversions/xsdata-pydantic.svg)](https://pypi.org/project/xsdata-pydantic/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/tefra/xsdata-pydantic/blob/main/LICENSE)

Generate [pydantic](https://docs.pydantic.dev/) models from XML schemas, and read and
write XML and JSON with them.

This is a plugin for [xsdata](https://github.com/tefra/xsdata). It also generates the
models from WSDL and DTD files, or from your XML and JSON documents.

## Getting started

Install the plugin and generate the models of a schema, from a file or a URL:

```console
$ pip install "xsdata-pydantic[cli,lxml]"
$ xsdata generate https://raw.githubusercontent.com/tefra/xsdata/main/tests/fixtures/xsd/books/schema.xsd --package books --output pydantic
```

You get pydantic models, shortened here:

```python
class BookForm(BaseModel):
    author: str = field(...)
    title: str = field(...)
    genre: str = field(...)
    price: float = field(...)
    pub_date: XmlDate = field(...)
    review: str = field(...)
    id: str | None = field(...)
    lang: str = field(...)
```

Read a document, change it and write it again:

```python
from books import Books
from xsdata_pydantic.bindings import XmlParser, XmlSerializer

xml = """
<b:books xmlns:b="urn:books">
  <book id="bk001">
    <author>Hightower, Kim</author>
    <title>The First Book</title>
    <genre>Fiction</genre>
    <price>44.95</price>
    <pub_date>2000-10-01</pub_date>
    <review>An amazing story of nothing.</review>
  </book>
</b:books>"""

books = XmlParser().from_string(xml.strip(), Books)
print(books.book[0].title, books.book[0].price)
# The First Book 44.95

books.book[0].price = 39.95
print(XmlSerializer().render(books, ns_map={"b": "urn:books"}))
```

Pydantic checks the types, so a wrong value stops the parser:

```python
XmlParser().from_string(xml.strip().replace("44.95", "free"), Books)
# ValidationError: 1 validation error for function-wrap[accept_derived_element()]
# price
#   Input should be a valid number, unable to parse string as a number
```

## Next steps

- [All the ways to generate models](https://xsdata.readthedocs.io/en/latest/codegen/intro/),
  and the
  [options for the generated code](https://xsdata.readthedocs.io/en/latest/codegen/config/)
- [Parsers, serializers and the SOAP client](https://xsdata-pydantic.readthedocs.io/en/latest/bindings/)
- [What is different with pydantic](https://xsdata-pydantic.readthedocs.io/en/latest/issues/)
- [Convert XML to JSON](https://xsdata.readthedocs.io/en/latest/guides/xml_to_json/) and
  [other guides](https://xsdata.readthedocs.io/en/latest/guides/model_methods/)

## Tested with real standards

Every commit is checked against the
[W3C XML Schema 1.1 test suite](https://github.com/tefra/xsdata-w3c-tests) and against
[real-world standards](https://xsdata.readthedocs.io/en/latest/samples/) like NeTEx,
SIRI, UBL, HL7 CDA, AUTOSAR and BPMN.

## Changelog: 27.1 (2027-01-01)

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
