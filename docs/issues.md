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
