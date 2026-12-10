"""Validate stored extraction rules before the worker applies them.

Rules are JSON *data*, not code. These models are the gate every set of rules must pass,
whether a human wrote it or Llama did.
"""

from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field
from selectolax.lexbor import LexborHTMLParser, SelectolaxError

FieldType = Literal["text", "number", "exists"]


def _check_selector(selector: str) -> str:
    """Reject a selector the extractor can't parse, so bad rules fail when saved, not mid-run."""
    try:
        # Lexbor parses the selector before it looks at the page, so an empty page is enough.
        LexborHTMLParser("").css(selector)
    except SelectolaxError as exc:
        raise ValueError(f"not a valid CSS selector: {selector!r}") from exc
    return selector


Selector = Annotated[str, AfterValidator(_check_selector)]


class FieldRule(BaseModel):
    model_config = ConfigDict(extra="forbid")

    selector: Selector
    type: FieldType
    strip_prefix: str | None = None


class Rules(BaseModel):
    model_config = ConfigDict(extra="forbid")

    row_selector: Selector
    fields: dict[str, FieldRule] = Field(min_length=1)


class FieldSpec(BaseModel):
    """One field the user asked for ("price as a number"). Llama turns these into FieldRules."""

    model_config = ConfigDict(extra="forbid")

    # Snake-case names keep them safe as JSON keys, DB keys and table column headers.
    name: str = Field(pattern=r"^[a-z][a-z0-9_]{0,39}$")
    type: FieldType = "text"
    description: str = Field(default="", max_length=200)
