---
title: Common issues with generated pydantic models
description:
  Forward reference errors, renamed fields, missing validators and dates in the dumped
  data of pydantic models that are generated from an XML schema.
---

# Common Issues

## Nested Classes

If you get value errors or forward reference errors, try to generate your models with
the flag `--unnest-classes`. This will move all nested classes to the root level.

```console
xsdata generate SOURCE --unnest-classes --output pydantic
```

## Renamed Fields and Classes

The generator suffixes names that clash with pydantic, the xml names stay the same.

- Fields named after `BaseModel` attributes, e.g. `register` becomes `register_value`
- Classes named `Config`, which pydantic rejects next to `model_config`, become
  `ConfigType`
- Classes named `BaseModel` or `ConfigDict`, which would hide the imports of the models,
  become `BaseModelType` and `ConfigDictType`

## Missing Validators

The plugin registers the pydantic validators for the xsdata builtin types like
XmlDuration or XmlDate, when any `xsdata_pydantic` module is imported. The generated
models import `xsdata_pydantic.fields`, so they always have them.

Hand-written models need to import the plugin before using these types.

```python
from pydantic import BaseModel
from xsdata.models.datatype import XmlDuration

import xsdata_pydantic  # noqa: F401 registers the validators


class DurationRangeMatcherType(BaseModel):
    begin: XmlDuration


print(DurationRangeMatcherType(begin=XmlDuration("PT3S")))
```

## Schema Restrictions

The schema restrictions, e.g. `min_inclusive` or `pattern`, are only part of the field
metadata. Pydantic validates the field types, but not the restrictions.

## Dates in Dumped Models

The xsdata builtin types like XmlDateTime allow values that the python types can't hold,
so `model_dump` returns them as strings and `model_validate` accepts them back. Use
`to_datetime` if you need the python type.

```python
from xsdata.models.datatype import XmlDateTime

XmlDateTime.from_string("2024-01-02T03:04:05").to_datetime()
```

## Fixed Values

Fields with a fixed value in the schema only accept that value, anything else raises a
`ValidationError`. You can leave them out when you create a model.
