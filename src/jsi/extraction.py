"""Versioned expanded taxonomy and transparent English context rules.

This is an unevaluated candidate extractor, not a trained model or human truth.
The original eight-skill baseline remains unchanged for fair comparison.
"""

import re
from .baseline import ALIASES

VERSION = "rules-0.5"
TAXONOMY = {
    **ALIASES,
    "kubernetes": ["Kubernetes", "K8s"],
    "azure": ["Azure"],
    "gcp": ["Google Cloud", "GCP"],
    "snowflake": ["Snowflake"],
    "databricks": ["Databricks"],
    "kafka": ["Apache Kafka", "Kafka"],
    "terraform": ["Terraform"],
    "git": ["Git"],
    "linux": ["Linux"],
    "java": ["Java"],
    "scala": ["Scala"],
    "javascript": ["JavaScript"],
    "typescript": ["TypeScript"],
    "pandas": ["pandas"],
    "numpy": ["NumPy"],
    "pytorch": ["PyTorch"],
    "tensorflow": ["TensorFlow"],
    "scikit_learn": ["scikit-learn", "sklearn"],
    "mlflow": ["MLflow"],
    "hadoop": ["Hadoop"],
    "redshift": ["Redshift"],
    "bigquery": ["BigQuery"],
    "mysql": ["MySQL"],
    "mongodb": ["MongoDB"],
    "redis": ["Redis"],
    "elastic": ["Elasticsearch"],
    "flink": ["Apache Flink", "Flink"],
    "iceberg": ["Apache Iceberg"],
    "delta_lake": ["Delta Lake"],
    "dagster": ["Dagster"],
    "prefect": ["Prefect"],
    "fivetran": ["Fivetran"],
    "airbyte": ["Airbyte"],
    "power_bi": ["Power BI"],
    "tableau": ["Tableau"],
    "looker": ["Looker"],
    "fastapi": ["FastAPI"],
    "bash": ["Bash"],
    "etl": ["ETL", "ELT"],
    "ci_cd": ["CI/CD", "CI CD"],
    "c": ["C"],
    "cpp": ["C++"],
    "csharp": ["C#"],
    "html": ["HTML", "HTML5"],
    "css": ["CSS", "CSS3"],
    "react": ["React", "React.js", "ReactJS"],
    "vue": ["Vue.js", "VueJS"],
    "angular": ["Angular"],
    "nextjs": ["Next.js", "NextJS"],
    "nodejs": ["Node.js", "NodeJS"],
    "express": ["Express.js", "ExpressJS"],
    "django": ["Django"],
    "flask": ["Flask"],
    "spring": ["Spring Boot"],
    "golang": ["Golang"],
    "rust": ["Rust"],
    "ruby": ["Ruby"],
    "php": ["PHP"],
    "kotlin": ["Kotlin"],
    "swift": ["Swift"],
    "dart": ["Dart"],
    "flutter": ["Flutter"],
    "react_native": ["React Native"],
    "selenium": ["Selenium"],
    "playwright": ["Playwright"],
    "cypress": ["Cypress"],
    "pytest": ["pytest"],
    "jest": ["Jest"],
    "excel": ["Microsoft Excel", "Excel"],
    "prometheus": ["Prometheus"],
    "grafana": ["Grafana"],
    "ansible": ["Ansible"],
    "owasp": ["OWASP"],
    "siem": ["SIEM"],
}

# Product-facing groups are explicit: SQL is a language, PostgreSQL a database.
SKILL_GROUPS = {
    "Programming languages": "python java scala javascript typescript bash c cpp csharp golang rust ruby php kotlin swift dart",
    "Query languages": "sql",
    "Libraries & frameworks": "pandas numpy pytorch tensorflow scikit_learn fastapi react vue angular nextjs nodejs express django flask spring flutter react_native",
    "Web fundamentals": "html css",
    "Testing & quality": "selenium playwright cypress pytest jest",
    "Data engineering": "apache_spark airflow dbt kafka hadoop flink iceberg delta_lake dagster prefect fivetran airbyte etl",
    "Databases & storage": "postgresql snowflake redshift bigquery mysql mongodb redis elastic",
    "Cloud & DevOps": "aws azure gcp docker kubernetes terraform git linux ci_cd prometheus grafana ansible",
    "Security tools & standards": "owasp siem",
    "Analytics & ML tools": "databricks mlflow power_bi tableau looker excel",
}
SKILL_CATEGORY = {
    skill: category
    for category, skills in SKILL_GROUPS.items()
    for skill in skills.split()
}


def context(text: str, start: int, end: int) -> str:
    left = (
        max(
            text.rfind(".", 0, start),
            text.rfind(";", 0, start),
            text.rfind("\n", 0, start),
        )
        + 1
    )
    stops = [pos for sep in (".", ";", "\n") if (pos := text.find(sep, end)) >= 0]
    right = min(stops) if stops else len(text)
    return text[max(left, start - 180) : min(right, end + 180)].strip()


def classify(text: str, start: int, end: int) -> tuple[str, bool]:
    # Local negation takes precedence over a generic sentence-level requirement.
    near = text[max(0, start - 35) : min(len(text), end + 45)].lower()
    sentence = context(text, start, end).lower()
    token = re.escape(text[start:end].lower())
    negated = bool(
        re.search(r"(?:no|not|without)\s+(?:\w+\s+){0,2}" + token, near)
        or re.search(
            token + r"\s+(?:is\s+|experience\s+is\s+)?not\s+(?:required|necessary)",
            near,
        )
    )
    if negated:
        return (
            "preferred"
            if "optional" in near and "not required" not in near
            else "mentioned"
        ), True
    preferred = bool(
        re.search(r"preferred|nice.to.have|bonus|a plus|desirable|optional", sentence)
    )
    required = bool(
        re.search(
            r"\brequired\b|\bmust\b|essential|mandatory|minimum qualifications",
            sentence,
        )
    )
    if preferred and required:
        return "unclear", False
    if preferred:
        return "preferred", False
    if required:
        return "required", False
    if re.search(
        r"our stack|we use|work with|built with|platform uses|maintain", sentence
    ):
        return "mentioned", False
    return "unclear", False


def extract_candidate(text: str, language: str = "en-likely") -> list[dict]:
    mentions = []
    for skill, aliases in TAXONOMY.items():
        pattern = (
            r"(?<!\w)(?:"
            + "|".join(re.escape(a) for a in sorted(aliases, key=len, reverse=True))
            + r")(?!\w)"
        )
        if skill in {"c", "cpp", "csharp"}:
            # Do not count C inside C++/C# or Windows drive letters (C:\\...).
            # Uppercase C avoids interpreting a standalone prose letter as code.
            pattern = (
                r"(?<![\w+#])(?:"
                + "|".join(re.escape(a) for a in aliases)
                + r")(?![\w+#]|:[\\/])"
            )
        flags = 0 if skill == "c" else re.I
        if skill == "react":
            pattern += r"(?!\s+Native\b)"
        for match in re.finditer(pattern, text, flags):
            requirement, negated = (
                classify(text, match.start(), match.end())
                if language == "en-likely"
                else ("unclear", False)
            )
            mentions.append(
                {
                    "skill": skill,
                    "start": match.start(),
                    "end": match.end(),
                    "evidence": match.group(),
                    "context": context(text, match.start(), match.end()),
                    "requirement_class": requirement,
                    "negated": negated,
                    "extractor_version": VERSION,
                    "taxonomy_version": VERSION,
                    "classification_method": "english_rules"
                    if language == "en-likely"
                    else "abstain_language",
                }
            )
    return sorted(mentions, key=lambda m: (m["start"], m["skill"]))


def language_hint(text: str) -> str:
    words = re.findall(r"\b[a-zåäö]+\b", text.lower())
    english = sum(
        w
        in {
            "the",
            "and",
            "you",
            "your",
            "with",
            "our",
            "will",
            "experience",
            "are",
            "we",
        }
        for w in words
    )
    swedish = sum(
        w in {"och", "att", "du", "som", "för", "med", "är", "vi", "din", "har"}
        for w in words
    )
    return "en-likely" if english >= 4 and english > swedish * 2 else "other-or-unknown"


def seniority(title: str) -> str:
    if re.search(r"\b(senior|sr\.?|staff|principal|lead|head)\b", title, re.I):
        return "senior"
    if re.search(r"\b(junior|jr\.?|graduate|intern|entry.level)\b", title, re.I):
        return "entry"
    return "unspecified"
