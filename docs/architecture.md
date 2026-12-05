
# System Architecture

This diagram illustrates how n8n, Python FastAPI, and Google Gemini interact in the Weekly Instagram News Generator.

```mermaid
flowchart TD
    A["Weekly Schedule Trigger"] --> B["RSS Read News"]
    B --> C["Limit News"]
    C --> D["Parse per Item"]
    D --> E["HTTP Request to Python API"]

    E --> F["Resolve Google News URL"]
    F --> G["Extract Full Article"]

    G --> H{"Full Article Available?"}

    H -->|Yes| I["Basic LLM Chain - Gemini"]
    H -->|No| J["Skip Article"]

    I --> K["Parse JSON Output"]

    K --> L["Export JSON"]
    K --> M["Generate Markdown"]
    M --> N["Export Markdown"]
```

## Main Components

### 1. n8n
Handles scheduling, RSS ingestion, article processing, AI orchestration, and output export.

### 2. Python FastAPI
Resolves Google News redirect URLs and extracts full article content using Trafilatura.

### 3. Google Gemini
Generates Instagram carousel content, captions, hashtags, and news source references based on the extracted article.

### 4. Output
The workflow produces structured JSON and human-readable Markdown files.
