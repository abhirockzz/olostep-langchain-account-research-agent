"""Structured output: one Account per company, and the final list of accounts."""

from typing import Literal

from pydantic import BaseModel, Field


class Account(BaseModel):
    """What we found about one company, scored against the user's criteria."""

    domain: str = Field(description="The company's domain, e.g. olostep.com")
    company: str = Field(description="Company name")
    what_they_do: str = Field(description="One sentence on what the company does")
    stage_or_size: str = Field(description="Funding stage or team size, or 'unknown'")
    pricing_model: str = Field(
        description="e.g. usage-based, per seat, free tier + paid plans, or 'unknown'"
    )
    hiring_signal: str = Field(
        description="Roles they're hiring for that matter to the criteria, or 'none found'"
    )
    fit: Literal["strong", "possible", "weak"] = Field(
        description="How well the company matches the criteria"
    )
    reason: str = Field(description="One or two sentences explaining the fit, citing what the pages said")
    sources: list[str] = Field(description="URLs of the pages the facts came from")


class AccountList(BaseModel):
    """The final result: one entry per company researched."""

    search_query: str | None = Field(
        description="The search query used to find the companies, or null if the user gave domains"
    )
    note: str | None = Field(
        description="Anything the user should know, e.g. that the search found fewer than 3 companies; otherwise null"
    )
    accounts: list[Account]
