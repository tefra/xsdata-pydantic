---
title: Parse XML and JSON into pydantic models
description:
  Read and write XML and JSON with pydantic models, and call SOAP services with typed
  requests and responses.
---

# Data Bindings

All the xsdata
[data bindings](https://xsdata.readthedocs.io/en/latest/data_binding/basics/) are
available. There is an extra requirement to specify the class type of the data models to
the [XmlContext][xsdata.formats.dataclass.context.XmlContext] that among other stuff
also acts as a compatibility layer between dataclasses and pydantic models.

## Specify ClassType

```python
>>> from xsdata.formats.dataclass.parsers import XmlParser
>>> from xsdata.formats.dataclass.parsers import JsonParser
>>> from xsdata.formats.dataclass.serializers import XmlSerializer
>>> from xsdata.formats.dataclass.serializers import JsonSerializer
>>> from xsdata.formats.dataclass.context import XmlContext
...
>>> context = XmlContext(class_type="pydantic")  # Specify class type pydantic
>>> xml_parser = XmlParser(context=context)
>>> xml_serializer = XmlSerializer(context=context)
>>> json_parser = JsonParser(context=context)
>>> json_serializer = JsonSerializer(context=context)
```

## Binding Shortcuts

For convenience this plugin comes with subclasses for all the xsdata binding modules
with the pydantic context auto initialized.

```python
>>> from xsdata_pydantic.bindings import XmlParser, XmlSerializer
>>> from xsdata_pydantic.bindings import JsonParser, JsonSerializer
>>> from xsdata_pydantic.bindings import DictDecoder, DictEncoder
>>> from xsdata_pydantic.bindings import PycodeSerializer, TreeParser, UserXmlParser
>>> from xsdata_pydantic.bindings import TreeSerializer  # requires lxml
>>> from xsdata_pydantic.bindings import ParserConfig, SerializerConfig, XmlContext
>>> from xsdata_pydantic.bindings import AnyElement, DerivedElement
```

## Validation

The parsers validate every model when they build it, starting from the innermost
elements. They use smaller validators for this, that only check the class of the nested
models. Big schemas like NeTEx run out of memory without them.

Creating models yourself or with `model_validate` still uses the full pydantic
validators. A custom
[class_factory](https://xsdata.readthedocs.io/en/latest/data_binding/basics/#class_factory)
replaces the smaller validators.

## SOAP Client

The xsdata [client](https://xsdata.readthedocs.io/en/latest/codegen/wsdl_modeling/)
binds dataclasses by default, so `Client.from_service` doesn't accept pydantic models.
Create the client with the pydantic serializer instead, it uses the same context to
parse the response.

```python
from calculator import Add, CalculatorSoapAdd, CalculatorSoapAddInput
from xsdata.formats.dataclass.client import Client, Config
from xsdata_pydantic.bindings import XmlSerializer

config = Config.from_service(CalculatorSoapAdd)
client = Client(config=config, serializer=XmlSerializer())

body = CalculatorSoapAddInput.Body(add=Add(int_a=3, int_b=4))
response = client.send(CalculatorSoapAddInput(body=body))
response.body.add_response.add_result
# 7
```

The `calculator` package is [generated from the WSDL](codegen.md#example-from-wsdl).
