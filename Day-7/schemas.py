from typing import Literal, Optional
from typing_extensions import TypedDict
from pydantic import BaseModel, Field


class VaradaivamInquiry(BaseModel):
    """Validated hand-off object passed from Intake Support to Founder Approval & Operations."""
    name: Optional[str] = Field(
        default=None,
        description="Full name ONLY if explicitly stated by the user; otherwise None",
    )
    email: Optional[str] = Field(
        default=None,
        description="Contact email ONLY if explicitly stated by the user; otherwise None",
    )
    category: Literal[
        "scalp_consultation",
        "trial_pack_100ml",
        "therapy_pack_200ml",
        "family_pack_500ml",
    ] = Field(description="Type of Varadaivam Ayurvedic Hair Wellness request")
    topic: str = Field(description="Hair concern, botanical herb question, or order notes")
    quantity: int = Field(default=1, ge=1, description="Number of bottles or consultation slots")
    language: Literal["English", "Telugu"] = Field(default="English")


class VaradaivamState(TypedDict, total=False):
    message: str
    inquiry: dict
    approved: bool
    reply: str
