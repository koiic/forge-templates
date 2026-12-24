"""Every combination of options that forge supports."""

VARIANTS: dict[str, list[str]] = {
    "cli": ["cli"],
    "cli-publish": ["cli", "--publish"],
    "api-postgres-jwt": ["api"],
    "api-postgres-none": ["api", "--auth", "none"],
    "api-sqlite-jwt": ["api", "--db", "sqlite"],
    "api-sqlite-none": ["api", "--db", "sqlite", "--auth", "none"],
    "rag-jwt": ["rag"],
    "rag-none": ["rag", "--auth", "none"],
    "fullstack-jwt": ["fullstack"],
    "fullstack-none": ["fullstack", "--auth", "none"],
    "data": ["data"],
    "devops": ["devops"],
    "fde": ["fde"],
}
