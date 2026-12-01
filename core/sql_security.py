import re
import sqlparse

BLOCKED_KEYWORDS = {
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE",
    "CREATE", "REPLACE", "GRANT", "REVOKE", "CALL", "EXECUTE",
    "LOAD", "OUTFILE", "DUMPFILE", "INTO"
}


def clean_sql(sql_query: str) -> str:
    cleaned = sql_query.strip()
    cleaned = re.sub(r"^```(?:sql)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"```$", "", cleaned).strip()
    return cleaned.rstrip(";").strip()


def validate_read_only_sql(sql_query: str) -> tuple[bool, str]:
    cleaned = clean_sql(sql_query)
    statements = [s for s in sqlparse.parse(cleaned) if str(s).strip()]
    if len(statements) != 1:
        return False, "Exactly one SQL statement is allowed."

    normalized = re.sub(r"\s+", " ", cleaned.upper()).strip()
    if not normalized.startswith(("SELECT ", "WITH ")):
        return False, "Only SELECT or WITH queries are allowed."
    if ";" in cleaned:
        return False, "Multiple statements are not allowed."
    if "--" in cleaned or "/*" in cleaned or "#" in cleaned:
        return False, "SQL comments are not allowed."

    for keyword in BLOCKED_KEYWORDS:
        if re.search(rf"\b{keyword}\b", normalized):
            return False, f"Blocked SQL keyword detected: {keyword}"
    if re.search(r"\bINFORMATION_SCHEMA\b", normalized):
        return False, "Direct information_schema access is not allowed."
    return True, ""
