# Dataset Overview

## Spider Dataset
- 8,659 train examples
- 1,034 dev examples
- Cross-domain setting (train and dev DBs do not overlap)
- Each example = (NL question, SQL, schema)
- Evaluation uses *test-suite-sql-eval*

## Spider-Realistic
- 508 NL questions rewritten for realism
- SQL labels remain unchanged

## BIRD Dataset
- Larger and more complex than Spider
- Enterprise-scale databases
- Includes more complex joins, nested queries
- Used for cross-domain reproducibility

All raw files should be placed into:
data/spider/
data/bird/
