"""Varadaivam Botanical & Ayurvedic Hair Oil Knowledge Base and Embeddings Retrieval.

Provides semantic retrieval over Varadaivam institutional knowledge entries using
SentenceTransformer('all-MiniLM-L6-v2') with normalized cosine dot-product similarity,
coupled with an automatic lexical word-overlap fallback for resilient execution.
"""

from typing import List, Dict
import numpy as np

# Structured Knowledge Base covering the 5 core domains of Varadaivam
VARADAIVAM_FACTS: Dict[str, str] = {
    # 1. Core formulation & the 24 botanical ingredients
    "brand_overview": (
        "Varadaivam is an institutional botanical and Ayurvedic hair wellness brand specializing in "
        "traditional slow-cooked, cold-infused hair oils crafted strictly in accordance with classical "
        "Ayurvedic Taila Paka Vidhi."
    ),
    "core_formulation_24_herbs": (
        "Varadaivam Botanical Hair Oil features an authentic 24-herb botanical formulation including "
        "Bhringraj (Eclipta alba), Amla (Emblica officinalis), Brahmi (Bacopa monnieri), Hibiscus (Rosa-sinensis), "
        "Neem (Azadirachta indica), Fenugreek (Methi), Clove (Lavanga), Shikakai, Jatamansi, Mulethi (Licorice), "
        "Nagarmotha, Tulsi, Curry Leaves, Rose Petals, Vetiver (Khus), Lodhra, Manjistha, Baheda, Haritaki, "
        "Gunja, Kalonji (Black Seed), Camphor, Coconut Milk, and pure Essential Lavender."
    ),
    "base_oils": (
        "The base of Varadaivam Hair Oil is a synergistic dual blend of wood-cold-pressed virgin coconut oil "
        "and cold-pressed unrefined black sesame oil, rich in omega fatty acids, Vitamin E, and lauric acid "
        "that deeply penetrates the hair shaft down to the cortex."
    ),
    "bhringraj_benefit": (
        "Bhringraj, revered as the 'King of Hair' (Keshraj) in Ayurveda, activates hair follicle microcirculation, "
        "delays premature melanin loss (greying), and extends the anagen (growth) phase of hair."
    ),
    "amla_hibiscus_benefit": (
        "Amla delivers bio-available Vitamin C and antioxidants to strengthen hair roots, while red hibiscus "
        "petals and leaves contain natural amino acids and mucilage that condition strands, prevent split ends, and add luster."
    ),
    "brahmi_jatamansi_benefit": (
        "Brahmi and Jatamansi soothe the central nervous system, alleviate stress-induced cortisol spikes that trigger telogen effluvium, "
        "and calm an irritated, itchy scalp."
    ),
    "clove_neem_dandruff_benefit": (
        "Clove (Lavanga) and Neem provide potent antifungal eugenol and azadirachtin compounds that eradicate Malassezia furfur "
        "dandruff flakes, eliminate microbial buildup, and unclog suffocated scalp pores."
    ),
    "fenugreek_kalonji_benefit": (
        "Fenugreek (Methi) seeds and Kalonji (Black Seed) provide rich phytoestrogens, lecithin, and thymoquinone that curb DHT binding "
        "at the hair follicle, dramatically reducing hair thinning and postpartum shedding."
    ),

    # 2. Usage instructions & application techniques
    "usage_frequency": (
        "Varadaivam recommends applying the oil 2 to 3 times a week consistently for a minimum cycle of 90 days "
        "to witness noticeable root density strengthening and reduction in hair shedding."
    ),
    "application_method": (
        "Dispense 8-12 ml of Varadaivam oil into palms. Part hair into sections and apply directly onto the scalp with fingertips "
        "using gentle circular acupressure motions (Shiroabhyanga) for 5-10 minutes. Distribute remaining oil across hair lengths."
    ),
    "overnight_vs_prewash": (
        "For deep root therapy and dry scalp, leave the oil overnight wrapped in a silk scarf or cotton towel, then wash next morning. "
        "For oily scalps or active dandruff, apply 45 to 60 minutes prior to hair wash as a pre-wash deep conditioning treatment."
    ),
    "wash_instructions": (
        "Rinse off using lukewarm water and a mild, sulphate-free herbal shampoo or traditional Shikakai wash. "
        "Avoid steaming hot water, which strips natural sebum and weakens keratin bonds."
    ),

    # 3. Quality assurance, lab testing & compliance
    "lab_testing_nabl": (
        "Every production batch of Varadaivam is independently tested by an accredited NABL third-party laboratory "
        "for heavy metals (Lead, Mercury, Arsenic, Cadmium), microbial limits, and pesticide residues with zero-tolerance limits."
    ),
    "ayush_compliance": (
        "Varadaivam is formulated in an AYUSH-licensed and GMP-certified manufacturing facility, meeting all standard "
        "pharmacopeial benchmarks of Ayurvedic classical taila preparations."
    ),
    "zero_chemical_policy": (
        "Varadaivam operates under a strict clean-beauty guarantee: zero mineral oil, zero parabens, zero silicones, "
        "zero synthetic dyes, zero artificial preservatives, and zero artificial perfumes or phthalates."
    ),
    "shelf_life_storage": (
        "Varadaivam Hair Oil has a certified shelf life of 24 months from the manufacturing date. "
        "Store in a cool, dry place away from direct sunlight. Cloudiness at temperatures below 24°C is natural due to pure virgin coconut oil."
    ),

    # 4. Pricing, bottle sizes, shipping & wholesale
    "catalogue_pricing": (
        "Varadaivam is available in 3 standard bottle sizes: 100ml trial pack at Rs 399, 200ml regular therapy pack at Rs 699, "
        "and 500ml family wellness pack at Rs 1499. Personalized scalp consultation is complimentary with any bottle inquiry."
    ),
    "shipping_delivery": (
        "Orders are dispatched within 24 hours via express surface courier across India, arriving within 3 to 5 business days. "
        "Free shipping is offered on all orders above Rs 699."
    ),
    "consultation_policy": (
        "Varadaivam offers complimentary 1-on-1 Ayurvedic hair & scalp consultations where an Ayurvedic wellness consultant "
        "reviews scalp type (Vata dry, Pitta inflamed, Kapha oily) and tailors a custom oiling regimen."
    ),
    "wholesale_inquiry": (
        "Wholesale, Ayurvedic spa, and salon distribution packages are available starting at a minimum order quantity (MOQ) "
        "of 25 units with tiered institutional pricing."
    ),

    # 5. Brand origin & slow-infusion preparation process
    "brand_origin_heritage": (
        "Varadaivam originates from the lush coastal and Eastern Ghats herbal corridors of Andhra Pradesh and Kerala, founded to restore "
        "authentic, non-commercialized Ayurvedic herbal preparation traditions."
    ),
    "preparation_process": (
        "The preparation follows the traditional 3-stage Taila Paka Vidhi: freshly ground herb paste (Kalka), decoction (Kwatha), "
        "and cold-pressed oils (Sneha Dravya) simmered over low fire in copper-lined vessels for 72 hours until moisture evaporates "
        "and therapeutic phyto-actives transfer completely into the lipid medium."
    ),
    "fallback_rule": (
        "If a customer inquiry falls outside verified Varadaivam botanical facts, catalogue products, or consultation procedures, "
        "the assistant must politely say: \"I'll check with the Varadaivam Ayurvedic wellness team.\""
    ),
    "bilingual_support": (
        "Varadaivam AI assistant natively supports both English and Telugu queries, providing culturally warm, accurate botanical advice."
    )
}

_fact_keys = list(VARADAIVAM_FACTS.keys())
_fact_docs = list(VARADAIVAM_FACTS.values())

# Resilient retrieval setup: Semantic SentenceTransformer with Word-Overlap Fallback
try:
    from sentence_transformers import SentenceTransformer
    _embedder = SentenceTransformer("all-MiniLM-L6-v2")
    _fact_vecs = _embedder.encode(_fact_docs, normalize_embeddings=True)

    def retrieve_varadaivam_kb(query: str, k: int = 3) -> List[str]:
        """Perform semantic cosine retrieval over Varadaivam knowledge facts."""
        q_vec = _embedder.encode([query], normalize_embeddings=True)[0]
        scores = _fact_vecs @ q_vec
        top_idx = np.argsort(scores)[::-1][:k]
        return [_fact_docs[i] for i in top_idx]

except Exception as e:
    # Safe fallback if sentence-transformers / PyTorch / model download is unavailable
    def retrieve_varadaivam_kb(query: str, k: int = 3) -> List[str]:
        """Word-overlap fallback retrieval."""
        q_words = set(query.lower().split())
        ranked = sorted(
            _fact_docs,
            key=lambda doc: len(q_words & set(doc.lower().split())),
            reverse=True,
        )
        return ranked[:k]
