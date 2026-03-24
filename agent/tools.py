from langchain_core.tools import tool
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from google import genai
import difflib
import time
from storage.store import get_snapshot, save_snapshot
from config import GOOGLE_API_KEY

client = genai.Client(api_key=GOOGLE_API_KEY)


@tool
async def scrape_page(url: str) -> str:
    """Scrapes a webpage and returns its clean text content."""
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page(
                extra_http_headers={"User-Agent": "Mozilla/5.0"}
            )
            await page.goto(url, wait_until="domcontentloaded", timeout=25000)
            html = await page.content()
            await browser.close()

        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "head"]):
            tag.decompose()
        text = soup.get_text(separator="\n", strip=True)
        lines = [l for l in text.splitlines() if len(l.strip()) > 30]
        return "\n".join(lines)[:6000]

    except Exception as e:
        return f"[SCRAPE_ERROR] Could not scrape {url}: {str(e)}"


@tool
def diff_content(url: str, new_content: str) -> str:
    """Compares new page content against yesterday's snapshot stored in Redis."""
    if "[SCRAPE_ERROR]" in new_content:
        return new_content

    old_content = get_snapshot(url) or ""
    save_snapshot(url, new_content)

    if not old_content:
        return f"[FIRST_RUN] No previous snapshot for {url}. Baseline saved."

    diff_lines = list(difflib.unified_diff(
        old_content.splitlines(),
        new_content.splitlines(),
        lineterm="",
        n=2
    ))

    if not diff_lines:
        return f"[NO_CHANGE] {url} — content identical to yesterday."

    added   = [l for l in diff_lines if l.startswith("+") and not l.startswith("+++")]
    removed = [l for l in diff_lines if l.startswith("-") and not l.startswith("---")]

    summary = []
    if added:
        summary.append("ADDED:\n" + "\n".join(added[:60]))
    if removed:
        summary.append("REMOVED:\n" + "\n".join(removed[:40]))

    return "\n\n".join(summary)


@tool
def analyse_changes(company_name: str, diff_text: str) -> str:
    """Uses Gemini to extract meaningful competitive signals from a content diff."""
    if any(tag in diff_text for tag in ["[NO_CHANGE]", "[SCRAPE_ERROR]", "[FIRST_RUN]"]):
        return f"{company_name}: {diff_text}"

    time.sleep(4)  # stay under 15 requests/min free tier limit

    prompt = f"""You are a competitive intelligence analyst.
Below are content changes detected on {company_name}'s website today.
Lines starting with + were added. Lines starting with - were removed.

Extract ONLY meaningful business signals:
- New product features or launches
- Pricing changes
- New partnerships or integrations
- Changes in positioning or messaging
- Anything a competitor's product team should know

Ignore: cookie banners, navigation tweaks, footer changes, whitespace.

Format as concise bullet points. If nothing meaningful, say "No significant changes."

CHANGES:
{diff_text[:3000]}
"""

    try:
        response = client.models.generate_content(
            model="gemini-1.5-flash-latest",
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"[ANALYSIS_ERROR] Gemini failed for {company_name}: {str(e)}"


