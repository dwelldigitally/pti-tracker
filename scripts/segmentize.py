#!/usr/bin/env python3
"""
segmentize.py — draft the segment taxonomy + program-field -> segment mapping.

Competition is program-to-program. To make "program matching" reliable we group
the ~300 messy PTIRU program-field (CIP) labels into a curated set of market
SEGMENTS. A school belongs to EVERY segment its programs touch (multi-segment,
no forced primary). Competitors in a segment = other schools with a program in it.

This script auto-assigns each field to a segment by keyword rules (first match
wins; order = most specific first) and FLAGS anything it can't confidently place
as UNMAPPED for human review. It writes two editable, git-tracked artifacts:

    data/segments/segments.csv          the segment list (+ news search query)
    data/segments/cip_segment_map.csv   field-label -> segment, with counts + review flag

Re-run after editing the rules. The loader (load_segments.py) reads the CSVs.
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANDSCAPE = ROOT / "data" / "segments" / "_cip_landscape.csv"
SEG_CSV = ROOT / "data" / "segments" / "segments.csv"
MAP_CSV = ROOT / "data" / "segments" / "cip_segment_map.csv"

# segment_key -> (label, google-news search query for the industry-news stage)
SEGMENTS = {
    "fashion":              ("Fashion & Apparel", "fashion design apparel industry Canada"),
    "beauty":               ("Beauty & Esthetics", "esthetics cosmetology beauty industry Canada"),
    "aviation":             ("Aviation & Flight", "pilot training aviation school Canada"),
    "culinary":             ("Culinary & Baking", "culinary school chef baking Canada"),
    "hospitality_tourism":  ("Hospitality & Tourism", "hospitality tourism hotel industry Canada"),
    "health_support":       ("Health Care & Medical Support", "health care assistant medical training BC"),
    "complementary_med":    ("Traditional & Complementary Medicine", "acupuncture massage therapy traditional Chinese medicine Canada"),
    "counselling_social":   ("Counselling & Social Services", "addictions counselling social services BC"),
    "fitness_recreation":   ("Fitness & Recreation", "fitness yoga personal trainer certification Canada"),
    "it_software":          ("IT & Software", "tech bootcamp software developer training Canada"),
    "digital_media_design": ("Digital Media & Design", "graphic design animation digital media school Canada"),
    "performing_arts_film": ("Film, Recording & Performing Arts", "film acting music recording arts school Canada"),
    "education_childhood":  ("Early Childhood & Education", "early childhood educator ECE training BC"),
    "languages":            ("Languages & ESL", "ESL English language school Canada international students"),
    "business_mgmt":        ("Business & Management", "business management diploma career college Canada"),
    "accounting_finance":   ("Accounting & Finance", "accounting bookkeeping payroll training Canada"),
    "marketing_sales":      ("Marketing & Sales", "digital marketing sales training Canada"),
    "office_admin":         ("Office & Administration", "administrative assistant office training Canada"),
    "hr":                   ("Human Resources", "human resources HR certificate Canada"),
    "supply_chain":         ("Supply Chain & Logistics", "supply chain logistics training Canada"),
    "trades_construction":  ("Skilled Trades & Construction", "trades training electrician construction BC"),
    "transportation_marine":("Transportation & Marine", "marine training commercial diver Canada"),
    "legal_protective":     ("Legal & Protective Services", "paralegal security training Canada"),
    "animals_environment":  ("Animals & Environment", "veterinary assistant animal care training Canada"),
    "UNMAPPED":             ("UNMAPPED - needs review", ""),
}

# Ordered (segment_key, [keyword substrings]). FIRST match wins, so the most
# specific / industry rules come BEFORE generic business/office/marketing ones.
RULES = [
    ("fashion", ["fashion", "apparel", "costume", "jewellery", "jewelry"]),
    ("beauty", ["aesthetician", "esthetician", "cosmetolog", "nail technician",
                "makeup", "facial", "hair styling", "hair design", "skin care", "barber"]),
    ("aviation", ["pilot", "flight", "aviation", "aerospace", "aeronautic", "airframe",
                  "aircraft", "air transportation", "airway"]),
    ("culinary", ["culinary", "chef", "baking", "pastry", "cooking", "institutional food"]),
    ("hospitality_tourism", ["hospitality", "hotel", "motel", "tourism", "travel",
                             "restaurant", "resort", "event planning", "meeting and event",
                             "food service", "dining room", "waiter"]),
    # health BEFORE office/business so "medical office" lands in health
    ("health_support", ["medical", "dental", "nursing", "nurse", "pharmacy", "health aide",
                        "clinical", "paramedic", "emergency medical", "emergency care attendant",
                        "optician", "cardiovascular", "radiologic", "sterile processing",
                        "health unit", "veterinary", "occupational therap", "health information",
                        "patient care", "health/health care", "health and medical administrative",
                        "dietetic", "nutrition", "pre-nursing", "long term care", "chiropractic",
                        "health and wellness", "occupational health", "wellness"]),
    ("complementary_med", ["acupuncture", "oriental medicine", "chinese medicine", "herbal",
                           "massage", "naturopath", "osteopath", "asian bodywork", "somatic",
                           "holistic", "hypnotherap", "alternative and complementary",
                           "mind-body", "aromatherapy"]),
    ("counselling_social", ["counsel", "psychology", "social work", "mental health",
                            "marriage and family", "art therapy", "family and community",
                            "community health", "developmental services", "gerontology",
                            "vocational rehabilitation", "human services", "crisis",
                            "substance abuse", "addiction", "community organization",
                            "mental and social", "social and allied"]),
    ("fitness_recreation", ["yoga", "fitness", "physical education", "parks, recreation",
                            "recreation", "leisure", "sport and fitness", "kinesiology",
                            "exercise", "athletic"]),
    ("languages", ["second language", "esl", "teaching english", "language interpretation",
                   "translation", "literatures and linguistics", "intercultural communication",
                   "french as a"]),
    ("education_childhood", ["early childhood", "teaching assistant", "montessori", "waldorf",
                             "child care provider", "teacher education", "adult and continuing education",
                             "teaching of individuals", "music pedagogy", "education/teaching",
                             "drama and dance teacher", "education"]),
    ("it_software", ["computer", "information technology", "information systems", "software",
                     "networking", "programming", "database", "data modelling", "data processing",
                     "artificial intelligence", "management information", "information assurance",
                     "information science", "system administration", "systems analyst",
                     "lan/wan", "it administration", "information sciences",
                     "telecommunications", "communications systems"]),
    ("digital_media_design", ["web page", "web/multimedia", "graphic design", "animation",
                              "multimedia", "digital arts", "game and interactive", "illustration",
                              "commercial and advertising art", "design and visual",
                              "industrial and product design", "computer graphics", "intermedia",
                              "digital communication", "modeling, virtual", "fine/studio arts",
                              "art/art studies", "drawing", "crafts/craft design",
                              "visual and performing arts", "digital arts, general",
                              "interior design", "interior"]),
    ("performing_arts_film", ["acting", "recording arts", "cinematograph", "film/video",
                              "playwriting", "screenwriting", "music", "musical theatre",
                              "dance", "ballet", "drama", "photography", "broadcast journalism",
                              "theatre"]),
    ("supply_chain", ["logistics", "supply chain", "warehousing", "warehouse", "inventory",
                      "traffic, customs", "parts, warehousing", "parts and warehousing"]),
    ("hr", ["human resources"]),
    ("accounting_finance", ["accounting", "bookkeeping", "finance", "insurance"]),
    ("legal_protective", ["legal", "paralegal", "criminal justice", "police",
                          "security and protective", "security system", "protective services",
                          "security, other"]),
    ("transportation_marine", ["nautical", "merchant marine", "marine", "diver", "maritime"]),
    ("trades_construction", ["electrician", "carpentry", "construction", "welding", "plumb",
                             "hvac", "heating, ventilation", "heating, air conditioning",
                             "refrigeration", "autobody", "automotive", "automobile", "machine tool",
                             "industrial mechanics", "drafting", "cad/cadd", "architectural",
                             "building construction", "building/", "heavy equipment", "crane",
                             "quality control", "energy management", "solar", "alternative fuel",
                             "nuclear engineering", "automation engineer", "engineering design",
                             "engineering technology", "machinist", "maintenance technology",
                             "landscaping", "groundskeeping", "engineering, other",
                             "architecture", "architectural sciences"]),
    ("animals_environment", ["animal", "equine", "equestrian", "horse", "aquaculture",
                             "agricultur", "agroecology", "ecology", "natural resources",
                             "sustainability", "dog/pet"]),
    # generic buckets LAST
    ("marketing_sales", ["marketing", "sales", "retail", "merchandis", "advertising",
                         "public relations", "e-commerce", "customer service", "call centre",
                         "consumer", "selling"]),
    ("office_admin", ["administrative assistant", "secretarial", "secretary", "office occupations",
                      "clerical", "receptionist", "reception", "data entry", "executive assistant",
                      "general office", "office management", "office automation",
                      "business operations support", "transcription"]),
    ("business_mgmt", ["business administration", "business/commerce", "business/management",
                       "business, management", "commerce", "entrepreneur", "project management",
                       "organizational leadership", "public administration", "non-profit",
                       "international business", "management and operations", "office management and supervision",
                       "business/corporate communications", "management", "business",
                       "leadership"]),
]


def assign(cip: str) -> str:
    low = cip.lower()
    for seg, kws in RULES:
        if any(k in low for k in kws):
            return seg
    return "UNMAPPED"


def main() -> None:
    if not LANDSCAPE.exists():
        raise SystemExit(f"Run the landscape export first; {LANDSCAPE} missing.")
    with LANDSCAPE.open(encoding="utf-8") as f:
        fields = list(csv.DictReader(f))

    SEG_CSV.parent.mkdir(parents=True, exist_ok=True)
    with SEG_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["segment_key", "label", "news_query"])
        for key, (label, q) in SEGMENTS.items():
            if key != "UNMAPPED":
                w.writerow([key, label, q])

    mapped = unmapped = 0
    rows = []
    for r in fields:
        cip = r["cip_label"]
        if cip in ("(blank)",) or "not yet assigned" in cip.lower() or "no cip" in cip.lower():
            seg = "UNMAPPED"
        else:
            seg = assign(cip)
        review = 1 if seg == "UNMAPPED" else 0
        unmapped += review
        mapped += 1 - review
        rows.append([cip, seg, r["programs"], r["schools"], review])

    rows.sort(key=lambda x: (x[1] == "UNMAPPED", x[1], -int(x[2])))
    with MAP_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["cip_label", "segment_key", "programs", "schools", "needs_review"])
        w.writerows(rows)

    print(f"Fields: {len(fields)} | auto-mapped: {mapped} | UNMAPPED (review): {unmapped}")
    print(f"  segments.csv      -> {SEG_CSV}")
    print(f"  cip_segment_map.csv -> {MAP_CSV}")
    if unmapped:
        print("\nUNMAPPED fields to review:")
        for cip, seg, progs, schools, _ in rows:
            if seg == "UNMAPPED":
                print(f"  ({progs:>3}p {schools:>2}s)  {cip}")


if __name__ == "__main__":
    main()
