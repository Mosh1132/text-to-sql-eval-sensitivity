"""
prompt_builder.py

Utilities for building Text-to-SQL prompts for different models and
schema serialization strategies (Spider + BIRD).

This module is deliberately model-agnostic: it just returns strings.
Your `run_inference.py` will be responsible for actually sending
these strings to GPT-4, GPT-3.5, Llama, etc.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Any, Iterable, Optional


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class Schema:
    """
    Minimal schema representation used by the prompt builder.

    Attributes
    ----------
    db_id : str
        Identifier of the database (Spider/BIRD db_id).
    tables : Dict[str, List[str]]
        Mapping from table name -> list of column names.
    """
    db_id: str
    tables: Dict[str, List[str]]


# ---------------------------------------------------------------------------
# Schema parsing helpers
# ---------------------------------------------------------------------------

def build_schema_from_spider_tables(db_obj: Dict[str, Any]) -> Schema:
    """
    Convert a single Spider tables.json entry into a Schema.

    Parameters
    ----------
    db_obj : dict
        One element from tables.json with keys like:
        - 'db_id'
        - 'table_names_original'
        - 'column_names_original' (list of [table_idx, column_name])

    Returns
    -------
    Schema
    """
    db_id = db_obj["db_id"]
    table_names = db_obj["table_names_original"]
    column_specs = db_obj["column_names_original"]  # list of [table_idx, col_name]

    tables: Dict[str, List[str]] = {t: [] for t in table_names}
    for table_idx, col_name in column_specs:
        # table_idx == -1 is the * dummy table for all columns
        if table_idx == -1:
            continue
        table = table_names[table_idx]
        tables[table].append(col_name)

    return Schema(db_id=db_id, tables=tables)


def find_spider_db(tables_json: Iterable[Dict[str, Any]], db_id: str) -> Dict[str, Any]:
    """
    Utility: find the Spider tables.json record for a given db_id.
    """
    for db in tables_json:
        if db.get("db_id") == db_id:
            return db
    raise KeyError(f"Database {db_id!r} not found in Spider tables.json")


# NOTE: For BIRD, schema format can vary slightly by release.
# We keep this generic; you can adapt the key names if needed.
def build_schema_from_bird_schema(bird_schema_entry: Dict[str, Any]) -> Schema:
    """
    Convert a BIRD schema entry into a Schema.

    Expected structure (may vary slightly by release):
    - 'db_id': str
    - 'table_names': List[str]
    - 'column_names': List[List[Any]] or similar

    If your actual BIRD schema JSON uses different keys, adjust them here.
    """
    db_id = bird_schema_entry["db_id"]

    # Adjust these keys to match your actual bird_schema.json structure
    table_names = bird_schema_entry.get("table_names") or bird_schema_entry.get("db_table_names")
    column_specs = bird_schema_entry.get("column_names") or bird_schema_entry.get("db_column_names")

    if table_names is None or column_specs is None:
        raise ValueError(
            "build_schema_from_bird_schema: could not find expected keys "
            "('table_names'/'db_table_names', 'column_names'/'db_column_names'). "
            "Please inspect bird_schema.json and update this function."
        )

    tables: Dict[str, List[str]] = {t: [] for t in table_names}

    # Common pattern: column_specs is [[table_idx, col_name], ...]
    first = column_specs[0]
    if isinstance(first, list) and len(first) >= 2 and isinstance(first[0], int):
        for table_idx, col_name, *rest in column_specs:
            if table_idx == -1:
                continue
            table = table_names[table_idx]
            tables[table].append(col_name)
    else:
        # Fallback: assume dict mapping or different layout; keep as-is
        # (user can refine if needed)
        for t in table_names:
            tables.setdefault(t, [])

    return Schema(db_id=db_id, tables=tables)


# ---------------------------------------------------------------------------
# Schema serialization
# ---------------------------------------------------------------------------

def format_schema_simple(schema: Schema) -> str:
    """
    Render a schema as a simple "table(column1, column2, ...)" listing.

    Example:
        department(head_id, head_name, age)
        employee(emp_id, emp_name, dept_id)
    """
    lines: List[str] = []
    for table, cols in schema.tables.items():
        cols_str = ", ".join(cols)
        lines.append(f"{table}({cols_str})")
    return "\n".join(lines)


def format_schema_with_comments(schema: Schema) -> str:
    """
    Slightly more verbose schema, with bullets and one-table-per-line.
    Useful for models like GPT-4 where readability matters.
    """
    lines: List[str] = [f"Database: {schema.db_id}", ""]
    for table, cols in schema.tables.items():
        lines.append(f"Table {table}:")
        lines.append("  Columns: " + ", ".join(cols))
        lines.append("")
    return "\n".join(lines).strip()


# ---------------------------------------------------------------------------
# Prompt templates
# ---------------------------------------------------------------------------

BASE_INSTRUCTIONS = (
    "You are an expert data analyst and SQL developer. "
    "Your task is to translate natural language questions into syntactically "
    "correct and executable SQL queries.\n\n"
    "Rules:\n"
    "1. Only output the SQL query, nothing else.\n"
    "2. Use valid {dialect} syntax.\n"
    "3. Use only the tables and columns provided in the schema.\n"
    "4. Do not invent tables or columns.\n"
)


def build_zero_shot_prompt(
    question: str,
    schema_text: Optional[str] = None,
    dialect: str = "SQLite",
) -> str:
    """
    Basic zero-shot prompt. Optionally includes schema_text.

    Parameters
    ----------
    question : str
        Natural language question.
    schema_text : str, optional
        Serialized schema (e.g., from format_schema_simple()).
    dialect : str
        Name of SQL dialect to mention in the instructions.

    Returns
    -------
    str
        The full prompt to send as the *user* message content.
        (You can put BASE_INSTRUCTIONS in the system message if you want.)
    """
    header = BASE_INSTRUCTIONS.format(dialect=dialect)

    pieces = [header]
    if schema_text:
        pieces.append("Database schema:\n")
        pieces.append(schema_text)
        pieces.append("\n")

    pieces.append("Question:\n")
    pieces.append(question)
    pieces.append("\nSQL:")

    return "\n".join(pieces)


def build_few_shot_prompt(
    question: str,
    schema_text: Optional[str],
    examples: List[Dict[str, str]],
    dialect: str = "SQLite",
) -> str:
    """
    Few-shot prompt with example NL → SQL pairs.

    Parameters
    ----------
    question : str
        New question to answer.
    schema_text : str or None
        Serialized schema.
    examples : List[Dict[str, str]]
        Each dict should have keys: 'question', 'sql'.
    dialect : str
        Dialect name to mention.

    Returns
    -------
    str
        Prompt including k demonstrations and the new question.
    """
    header = BASE_INSTRUCTIONS.format(dialect=dialect)

    lines: List[str] = [header]

    if schema_text:
        lines.append("Database schema:\n")
        lines.append(schema_text)
        lines.append("")

    lines.append("Here are some examples of questions and their correct SQL:\n")

    for i, ex in enumerate(examples, start=1):
        q = ex["question"].strip()
        sql = ex["sql"].strip()
        lines.append(f"Example {i}:")
        lines.append(f"Question: {q}")
        lines.append(f"SQL: {sql}")
        lines.append("")

    lines.append("Now answer the following question.\n")
    lines.append("Question:")
    lines.append(question.strip())
    lines.append("SQL:")

    return "\n".join(lines)


def build_schema_only_prompt(
    question: str,
    schema: Schema,
    serialization: str = "comment",
    dialect: str = "SQLite",
) -> str:
    """
    Convenience wrapper: takes a Schema, serializes it, and builds a
    zero-shot prompt.

    Parameters
    ----------
    question : str
        Natural language question.
    schema : Schema
        Parsed schema.
    serialization : {'comment', 'simple'}
        Which serialization style to use.
    dialect : str
        SQL dialect label.

    Returns
    -------
    str
        Prompt string ready to send to a model.
    """
    if serialization == "comment":
        schema_text = format_schema_with_comments(schema)
    elif serialization == "simple":
        schema_text = format_schema_simple(schema)
    else:
        raise ValueError(f"Unknown serialization: {serialization!r}")

    return build_zero_shot_prompt(
        question=question,
        schema_text=schema_text,
        dialect=dialect,
    )
