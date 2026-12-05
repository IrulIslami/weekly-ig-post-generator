# Weekly Instagram News Generator

An automated workflow that collects the latest property news, extracts full article content, and generates Instagram carousel posts and captions using Google Gemini.

## 1. Project Overview

Weekly Instagram News Generator is an AI-powered content generation workflow designed to transform property-related news into ready-to-review Instagram content.

The system combines n8n for workflow orchestration, Python and FastAPI for article extraction, and Google Gemini for content generation.

The generated content includes:
- Instagram carousel.
- Instagram caption.
- Relevant hashtags.
- Original news title and source URL.

## 2. Architecture

The project consists of three main components:

- **n8n:** Orchestrates scheduled news collection, article processing, AI generation, and output export.
- **Python + FastAPI:** Resolves Google News redirect URLs and extracts full article content.
- **Google Gemini:** Generates structured Instagram content based on the extracted article.

See [docs/architecture.md](docs/architecture.md) for the workflow diagram.

## 3. Workflow

1. A weekly schedule trigger starts the workflow.
2. RSS Read collects the latest property news.
3. Limit News selects a limited number of articles for processing.
4. n8n prepares article information and sends it to the Python FastAPI service.
5. Python resolves Google News URLs and extracts the article body.
6. An IF node checks whether the full article is available.
7. Google Gemini generates Instagram content using the extracted article.
8. The generated response is parsed into structured JSON.
9. The workflow exports the results into JSON and Markdown files.

Articles that cannot be extracted are skipped rather than generating content from incomplete information.

## 4. Tech Stack

- Python
- FastAPI
- n8n
- Docker
- Google Gemini
- Trafilatura
- BeautifulSoup
- Google News Decoder

## 5. Project Structure

```text
weekly-ig-post-generator/
├── workflow/
│   └── weekly_ig_generator.json
├── scripts/
│   ├── api_scraper.py
│   └── scrape_articles.py
├── prompts/
│   └── instagram_content_prompt.md
├── outputs/
│   ├── sample_posts.json
│   └── sample_posts.md
├── docs/
│   └── architecture.md
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## 6. Setup and Execution

### Python Environment

Clone the repository:

```bash
git clone https://github.com/USERNAME/weekly-ig-post-generator.git
cd weekly-ig-post-generator
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Run the FastAPI Service

```bash
uvicorn scripts.api_scraper:app --host 0.0.0.0 --port 8000
```

Check the health endpoint:

```text
http://localhost:8000/health
```

### Run n8n

Start n8n using Docker and configure the HTTP Request node to reach the FastAPI service.

Import the exported workflow from:

```text
workflow/weekly_ig_generator.json
```

Configure the required Google Gemini credentials in n8n before execution.

## 7. Sample Outputs

The generated content is available in:

- [Sample JSON Output](outputs/sample_posts.json)
- [Sample Markdown Output](outputs/sample_posts.md)

## 8. Testing Results

In the recorded test execution:
- 3 articles were retrieved from RSS.
- 2 articles were successfully extracted and processed.
- 1 article was skipped because of publisher access restrictions.
- 2 Instagram content packages were generated.

## 9. Challenges and Solutions

### Google News Redirect URLs

RSS links sometimes point to Google News redirect URLs rather than the original publisher articles.

**Solution:** Used `googlenewsdecoder` to resolve the original article URLs.

### Extracting Full Article Content

RSS feeds often provide only short descriptions rather than complete article content.

**Solution:** Built a Python extraction service using Trafilatura and exposed it through FastAPI for integration with n8n.

### Publisher Access Restrictions

Some publishers restrict automated article extraction.

**Solution:** The workflow checks whether full article content is available and skips inaccessible articles instead of generating content from incomplete information.

### Gemini JSON Response Parsing

The generated response is returned as text and needs to be converted into structured data.

**Solution:** Added a JavaScript Code node to parse the JSON response before exporting it.

## 10. Limitations and Future Improvements

Current limitations:
- Article extraction depends on publisher accessibility.
- Generated content requires human review before publication for it futher designs.
- The workflow generates text content only and does not automatically publish to Instagram.
- Some websites have strict rules against AI crawling and scraping their content, so the system performs a double-check to make sure it doesn't violate their policies or get blocked.
- The system still relies on local instances of n8n and FastAPI, meaning the entire workflow must be run locally as we have not migrated to cloud APIs yet.

Potential improvements:
- Duplicate article detection.
- More robust extraction retries and error logging.
- Automated factual validation.
- Instagram visual generation and publishing integration.
