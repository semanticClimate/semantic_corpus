"""Constants for corpus review workflow (no magic strings)."""

REVIEW_STATUS_INCLUDE = "include"
REVIEW_STATUS_REVIEW = "review"
REVIEW_STATUS_EXCLUDE = "exclude"

VALID_REVIEW_STATUSES = (
    REVIEW_STATUS_INCLUDE,
    REVIEW_STATUS_REVIEW,
    REVIEW_STATUS_EXCLUDE,
)

DEFAULT_REVIEW_STATUS = REVIEW_STATUS_REVIEW

INDIA_LOCATION_TERMS = (
    "india",
    "indian",
    "delhi",
    "mumbai",
    "kolkata",
    "chennai",
    "bengaluru",
    "bangalore",
    "hyderabad",
    "ahmedabad",
    "lucknow",
    "kanpur",
    "patna",
    "pune",
    "jaipur",
    "uttar pradesh",
    "maharashtra",
    "west bengal",
    "tamil nadu",
    "karnataka",
)

POLLUTANT_TERMS = (
    "aqi",
    "air quality index",
    "pm2.5",
    "pm10",
    "pm 2.5",
    "pm 10",
    "particulate matter",
    "ambient air pollution",
    "air pollution",
    "no2",
    "so2",
    "o3",
    "ozone",
    "carbon monoxide",
)

HEALTH_TERMS = (
    "exposure",
    "mortality",
    "morbidity",
    "respiratory",
    "cardiovascular",
    "health",
    "epidemiology",
    "public health",
)

CLIMATE_TERMS = (
    "climate change",
    "climate",
    "global warming",
    "greenhouse gas",
    "ghg",
    "carbon dioxide",
    "co2",
    "emissions",
    "mitigation",
    "adaptation",
    "warming",
    "carbon",
    "net zero",
    "decarbonisation",
    "decarbonization",
)

# Download completeness check (see docs/prisma_flow.md).
DOWNLOAD_STATUS_COMPLETE = "complete"
DOWNLOAD_STATUS_INCOMPLETE = "incomplete"
DOWNLOAD_STATUS_UNKNOWN = "unknown"
DOWNLOAD_INCOMPLETE_PREFIX = "DOWNLOAD INCOMPLETE"

# PRISMA-like flow artefacts: prisma_flow.json / .mmd / .dot
PRISMA_FLOW_BASENAME = "prisma_flow"

# Exclusion reasons shown on the PRISMA diagram ("<reason>: <n>").
PRISMA_REASON_BEYOND_LIMIT = "beyond download limit"
PRISMA_REASON_DOWNLOAD_FAILED = "download failed"
PRISMA_REASON_FULLTEXT_UNAVAILABLE = "full text unavailable"
PRISMA_REASON_MANUAL_EXCLUDE = "excluded in manual review"
PRISMA_REASON_PENDING_REVIEW = "pending manual review"

# Value used when a classification column has not been populated yet.
UNCLASSIFIED_LABEL = ""

REVIEW_TABLE_COLUMNS = (
    "review_status",
    "score",
    "paper_id",
    "pmcid",
    "pmid",
    "doi",
    "title",
    "publication_date",
    "journal",
    "authors",
    "has_xml",
    "has_html",
    "has_pdf",
    "pdf_path",
    "query_name",
    "query_string",
    "location_terms",
    "pollutant_terms",
    "health_terms",
    "cluster_id",
    "cluster_terms",
    "encyclopedia_category",
    "encyclopedia_score",
    "encyclopedia_terms",
    "abstract_snippet",
    "review_notes",
)
