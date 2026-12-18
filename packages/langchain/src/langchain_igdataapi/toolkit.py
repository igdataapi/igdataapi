"""The whole read surface as one toolkit."""

from __future__ import annotations

from typing import Iterable

from langchain_core.tools import BaseTool
from langchain_core.tools.base import BaseToolkit
from pydantic import ConfigDict

from .client import IgdataapiClient
from .tools import ALL_TOOLS


class IgdataapiToolkit(BaseToolkit):
    """Every read tool, sharing one client and one credit budget.

    Example:
        >>> from langchain_igdataapi import IgdataapiToolkit
        >>> toolkit = IgdataapiToolkit.from_api_key()
        >>> tools = toolkit.get_tools()

    Args:
        client: A configured :class:`IgdataapiClient`.
        include: Tool names to keep. ``None`` keeps them all.
        exclude: Tool names to drop, applied after ``include``.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    client: IgdataapiClient
    include: tuple[str, ...] | None = None
    exclude: tuple[str, ...] = ()

    @classmethod
    def from_api_key(
        cls,
        api_key: str | None = None,
        *,
        include: Iterable[str] | None = None,
        exclude: Iterable[str] = (),
        **client_kwargs: object,
    ) -> "IgdataapiToolkit":
        """Build a toolkit from a key, or from ``IGDATAAPI_KEY``."""
        return cls(
            client=IgdataapiClient(api_key, **client_kwargs),  # type: ignore[arg-type]
            include=tuple(include) if include is not None else None,
            exclude=tuple(exclude),
        )

    def get_tools(self) -> list[BaseTool]:
        tools = [tool(client=self.client) for tool in ALL_TOOLS]
        if self.include is not None:
            wanted = set(self.include)
            tools = [t for t in tools if t.name in wanted]
        if self.exclude:
            unwanted = set(self.exclude)
            tools = [t for t in tools if t.name not in unwanted]
        return tools
