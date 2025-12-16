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


def build_few_shot_prompt(question, schema, k=3):
    """
    Build a few-shot Text-to-SQL prompt.

    - question: natural language question for the *target* example
    - schema: Schema object (or anything that has a useful __str__)
    - k: how many few-shot examples to include

    This version:
      * shows K previous Q / SQL pairs
      * includes the *current* database schema once
      * then appends the target question and an "SQL:" stub
    """

    # Convert schema to text – this works whether it's a custom Schema class
    # or just a dict / dataclass, because str(...) will call its __repr__.
    schema_str = str(schema)

    # A small bank of general Spider-style examples.
    # These don't need to share the same schema; they just show the pattern.
    FEW_SHOT_EXAMPLES = [
        {
            "question": "How many heads of the departments are older than 56?",
            "sql": "SELECT count(*) FROM head WHERE age > 56;"
        },
        {
            "question": "List the names of departments and their budget in billions.",
            "sql": "SELECT name, budget_in_billions FROM department;"
        },
        {
            "question": "What is the average number of employees per department?",
            "sql": (
                "SELECT avg(num_employees) "
                "FROM department;"
            )
        },
        {
            "question": "Show the names of heads and the departments they manage.",
            "sql": (
                "SELECT head.name, department.name "
                "FROM head JOIN department ON head.dept_id = department.dept_id;"
            )
        },
    ]

    # Take the first k examples (or fewer if k is larger than the list)
    few_shot = FEW_SHOT_EXAMPLES[:k]

    lines = []

    # High-level instruction
    lines.append(
        "You are an expert Text-to-SQL model. "
        "Given a question and a database schema, write a single SQL query that "
        "correctly answers the question."
    )
    lines.append("")

    # Include schema once
    lines.append("Database schema:")
    lines.append(schema_str)
    lines.append("")

    # Include few-shot examples
    lines.append(f"Here are {len(few_shot)} examples:")
    lines.append("")
    for ex in few_shot:
        lines.append(f"Q: {ex['question']}")
        lines.append(f"SQL: {ex['sql']}")
        lines.append("")

    # Target question
    lines.append("Now answer the final question using the same style:")
    lines.append(f"Q: {question}")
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
