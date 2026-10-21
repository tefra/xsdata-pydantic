# Common Issues

## Nested Classes

If you get value errors or forward reference errors, try to generate your models with
the flag `--unnest-classes`. This will move all nested classes to the root level.

```console
xsdata SOURCE --unnest-classes --output pydantic
```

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
