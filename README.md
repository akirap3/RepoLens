# AI Codebase Mapper for Python Project

A Python tool that uses **Tree-sitter** to parse Python source files and extract structural context (functions, classes, imports, docstrings), then sends that context to an LLM for architectural analysis.

## Project Structure

```
demo/
├── mapper.py          # Main script
├── my_project/        # Sample project to analyze
│   ├── main.py
│   └── utils.py
├── .env               # API key config
└── venv/              # Python virtual environment
```

## Prerequisites

- Python 3.9+
- An [OpenRouter](https://openrouter.ai/) API key

## Setup

### 1. Clone and enter the project

```bash
cd demo
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Linux/Mac
# On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install 'tree-sitter<0.22' tree_sitter_languages openai python-dotenv
```

> **Note:** `tree-sitter` must be pinned to `<0.22` due to API breaking changes in later versions that are incompatible with `tree_sitter_languages`.

### 4. Configure your API key

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

## Usage

### Run the mapper

```bash
python mapper.py
```

### Expected output

1. **Generated XML Context** — A structured XML representation of the codebase:
   ```xml
   <repository_context>
     <file path='utils.py'>
       <imports></imports>
       <interface>
         Function: calculate_tax(amount: float, rate: float = 0.15)
           └─ Description: """Calculates the tax for a given amount."""
         Class: Database
         Function: connect(self)
       </interface>
     </file>
     ...
   </repository_context>
   ```

2. **AI Architectural Analysis** — The LLM's interpretation of the codebase structure, dependencies, and potential risks.

## How It Works

1. **Parse** — Uses Tree-sitter to parse Python files into an AST
2. **Query** — Extracts function signatures, class names, docstrings, and imports via Tree-sitter queries
3. **Format** — Converts extracted data into XML for LLM consumption
4. **Analyze** — Sends the XML to OpenRouter's LLM endpoint for architectural analysis

## Customization

### Analyze a different directory

Edit `target_dir` in `mapper.py`:

```python
target_dir = "./your_project_path"
```

### Change the LLM model

Edit the `model` parameter in the API call:

```python
model="arcee-ai/trinity-large-preview:free"  # Change to any OpenRouter model
```

## Troubleshooting

| Error | Solution |
|-------|----------|
| `TypeError: __init__() takes exactly 1 argument` | Pin tree-sitter: `pip install 'tree-sitter<0.22'` |
| `AttributeError: 'Parser' object has no attribute 'language'` | Use `get_language("python")` separately from `get_parser()` |
| `SyntaxError: Invalid syntax at offset X` | Tree-sitter query syntax issue — verify patterns match the grammar |

## License

MIT
