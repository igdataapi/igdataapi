"""LangChain tools for igdataapi.com, an API for public Instagram data.

    from langchain_igdataapi import IgdataapiToolkit

    tools = IgdataapiToolkit.from_api_key().get_tools()

Read-only by design. No posting, no likes, no direct messages, no private data,
no Instagram login: only what a logged-out visitor of instagram.com sees.
Not affiliated with or endorsed by Instagram or Meta.
Docs: https://igdataapi.com/docs
"""

from .client import IgdataapiAuthError, IgdataapiClient, IgdataapiError
from .toolkit import IgdataapiToolkit
from .tools import (
    ALL_TOOLS,
    GetBalance,
    GetPost,
    GetPostComments,
    GetPosts,
    GetUser,
    GetUserPosts,
    GetUsers,
    GetUsersPosts,
)

__version__ = "0.1.0"

__all__ = [
    "ALL_TOOLS",
    "GetBalance",
    "GetPost",
    "GetPostComments",
    "GetPosts",
    "GetUser",
    "GetUserPosts",
    "GetUsers",
    "GetUsersPosts",
    "IgdataapiAuthError",
    "IgdataapiClient",
    "IgdataapiError",
    "IgdataapiToolkit",
    "__version__",
]
