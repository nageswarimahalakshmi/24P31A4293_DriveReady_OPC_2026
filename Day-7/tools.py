import csv
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.2,
    max_retries=3,
)

VARADAIVAM_TIERS = {
    "scalp_consultation": 0,
    "trial_pack_100ml": 399,
    "therapy_pack_200ml": 699,
    "family_pack_500ml": 1499,
}


def save_inquiry(inquiry: dict, path: str = "data/varadaivam_inquiries.csv") -> None:
    """Append one founder-approved Varadaivam inquiry to disk."""
    os.makedirs(os.path.dirname(path) or "data", exist_ok=True)
    is_new = not os.path.exists(path)
    fieldnames = ["name", "email", "category", "topic", "quantity", "language", "total_inr"]
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if is_new:
            writer.writeheader()
        writer.writerow(inquiry)
