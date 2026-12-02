import csv
from pathlib import Path
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
import chromadb

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

TIERS = {
    "100ml trial pack": 399,
    "200ml therapy pack": 699,
    "500ml family pack": 1499,
}

FAQS = {
    "f1": (
        "Varadaivam Botanical Hair Oil features an authentic 24-herb cold infusion including "
        "Bhringraj, Amla, Brahmi, Hibiscus, Neem, Fenugreek, and Clove in wood-cold-pressed coconut and sesame oils."
    ),
    "f2": (
        "Prepared via traditional 72-hour Taila Paka Vidhi slow infusion in copper-lined vessels "
        "using herbs sourced from coastal Andhra Pradesh and Kerala botanical corridors."
    ),
    "f3": (
        "Apply 8-12 ml with gentle circular scalp massage (Shiroabhyanga) 2-3 times weekly; leave overnight "
        "for dry scalp or 45-60 minutes pre-wash for oily or dandruff-prone scalps."
    ),
    "f4": (
        "Ayurvedic root nourishment supports natural 90-day follicular cycles; Varadaivam never promises "
        "miraculous overnight baldness cures."
    ),
    "f5": (
        "Every batch is independently NABL lab tested for heavy metals and pesticides, manufactured in an "
        "AYUSH-licensed GMP facility with 0% mineral oil, parabens, or silicones, and has a 24-month shelf life."
    ),
    "f6": (
        "Orders ship within 24 hours across India (3-5 business days delivery, free shipping above Rs 699), "
        "with bilingual English and Telugu support and complimentary 1-on-1 scalp consultations."
    ),
}

client = chromadb.PersistentClient(path="data/chroma")
faq = client.get_or_create_collection(name="varadaivam_faq")
faq.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))


@tool
def get_pack_fee(tier: str) -> str:
    """Return the fee in INR for a Varadaivam Botanical Hair Oil bottle pack."""
    fee = TIERS.get(tier.lower().strip())
    return f"Rs {fee}" if fee is not None else f"Unknown pack. Available: {', '.join(TIERS.keys())}"


@tool
def check_desk_status() -> str:
    """Check Varadaivam Ayurvedic consultation desk and order portal availability."""
    return "varadaivam.com order portal is open 24/7; live Ayurvedic consultations run Mon-Sat, 9 AM - 7 PM IST."


@tool
def search_varadaivam_faq(query: str) -> str:
    """Search Varadaivam FAQs on 24 botanical herbs, usage routines, NABL lab testing, AYUSH compliance, and shipping."""
    res = faq.query(query_texts=[query], n_results=2)
    docs = res.get("documents", [[]])[0]
    return "\n".join(docs) if docs else "No matching FAQ found."


def save_inquiry(inquiry: dict) -> None:
    Path("data").mkdir(exist_ok=True)
    path = Path("data/inquiries.csv")
    write_header = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "tier", "packs", "date", "consultation", "total"])
        if write_header:
            writer.writeheader()
        writer.writerow(inquiry)
