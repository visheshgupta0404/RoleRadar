"""Boundary-aware dictionary baseline; offsets refer to supplied clean text."""

import re

TAXONOMY_VERSION = "pilot-0.1"
ALIASES = {
    "python": ["Python"],
    "sql": ["SQL"],
    "postgresql": ["PostgreSQL", "Postgres"],
    "apache_spark": ["Apache Spark", "Spark", "PySpark"],
    "airflow": ["Apache Airflow", "Airflow"],
    "dbt": ["dbt"],
    "aws": ["Amazon Web Services", "AWS"],
    "docker": ["Docker"],
}


def extract(text):
    mentions = []
    for skill, aliases in ALIASES.items():
        pattern = (
            r"(?<!\w)(?:"
            + "|".join(re.escape(a) for a in sorted(aliases, key=len, reverse=True))
            + r")(?!\w)"
        )
        for match in re.finditer(pattern, text, re.I):
            mentions.append(
                {
                    "skill": skill,
                    "start": match.start(),
                    "end": match.end(),
                    "evidence": match.group(),
                    "requirement_class": "unclear",
                    "taxonomy_version": TAXONOMY_VERSION,
                }
            )
    return sorted(mentions, key=lambda m: (m["start"], m["skill"]))
