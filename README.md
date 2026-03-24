# grod-test

CLI tool for querying Domo ETL data from the command line.

## Setup

### 1. Install Dependencies

```bash
pip install -e ".[dev]"
```

### 2. Configure Credentials

Create a YAML file with your Domo API credentials:

```yaml
# ~/.domo/credentials.yaml
client_id: your-client-id
client_secret: your-client-secret
api_host: api.domo.com  # optional, defaults to api.domo.com
```

Set the environment variable:

```bash
export DOMO_API_CREDENTIALS=~/.domo/credentials.yaml
```

## Usage

```bash
# List all datasets
grod-test list

# List with JSON output
grod-test list --output json

# Get dataset metadata
grod-test meta <dataset-id>

# Query dataset with SQL
grod-test query <dataset-id> "SELECT * FROM table LIMIT 100"

# Get first 10 rows
grod-test head <dataset-id>

# Get first 20 rows
grod-test head <dataset-id> --n 20

# Get last 10 rows
grod-test tail <dataset-id>

# Create dataset
grod-test create --name "My Dataset" --columns '[{"name": "id", "type": "LONG"}, {"name": "name", "type": "STRING"}]'

# Update dataset from CSV
grod-test update <dataset-id> --file data.csv

# Delete dataset
grod-test delete <dataset-id> --force
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_cli.py::TestListCommand -v
```

## Available Commands

| Command | Description |
|---------|-------------|
| `list` | List all datasets |
| `meta` | Get dataset metadata |
| `query` | Execute SQL query on dataset |
| `head` | Get first N rows |
| `tail` | Get last N rows |
| `create` | Create new dataset |
| `update` | Update dataset data |
| `delete` | Delete dataset |

## Options

- `--output, -o` — Output format: `json` or `table` (default: varies by command)
- `--limit, -l` — Limit number of results
- `--n` — Number of rows for head/tail
- `--force, -f` — Skip confirmation prompts
