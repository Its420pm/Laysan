import requests
from bs4 import BeautifulSoup
import urllib.parse

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


# ── Core search ───────────────────────────────────────────────────────────────

def _google_search(query: str) -> list[dict]:
    """
    Scrapes Google search results.
    Returns list of {title, snippet, url}.
    """
    encoded = urllib.parse.quote(query)
    url = f"https://www.google.com/search?q={encoded}&hl=en&num=5"

    try:
        resp = requests.get(url, headers=HEADERS, timeout=6)
        soup = BeautifulSoup(resp.text, "html.parser")

        results = []
        for g in soup.select("div.g")[:5]:
            title_el   = g.select_one("h3")
            snippet_el = g.select_one("div.VwiC3b, span.aCOpRe, div.s")
            link_el    = g.select_one("a")

            if title_el and snippet_el:
                results.append({
                    "title":   title_el.get_text(),
                    "snippet": snippet_el.get_text(),
                    "url":     link_el["href"] if link_el else ""
                })
        return results

    except Exception as e:
        print(f"   ❌ Search error: {e}")
        return []


def _summarize_results(results: list[dict], query: str) -> str:
    """
    Picks the most relevant snippet and returns a short spoken answer.
    No AI call needed — just returns the best snippet cleaned up.
    """
    if not results:
        return f"I couldn't find anything for '{query}'. Check your internet connection."

    # Take first result's snippet — it's usually the direct answer
    best = results[0]["snippet"].strip()

    # Clean up — remove extra whitespace
    best = " ".join(best.split())

    # Trim to speakable length (max ~300 chars)
    if len(best) > 300:
        best = best[:297] + "..."

    return best


# ── Specific search types ─────────────────────────────────────────────────────

def search_general(query: str) -> str:
    results = _google_search(query)
    return _summarize_results(results, query)


def search_news(topic: str) -> str:
    results = _google_search(f"{topic} news today")
    if not results:
        return f"No recent news found for {topic}."
    # Return top 2 headlines
    headlines = [r["title"] for r in results[:2]]
    return "Here's what I found. " + ". Also, ".join(headlines) + "."


def search_definition(word: str) -> str:
    results = _google_search(f"define {word}")
    return _summarize_results(results, word)


def search_calculation(expr: str) -> str:
    """For math questions — Google returns the answer directly."""
    results = _google_search(expr)
    return _summarize_results(results, expr)


# ── Main handler ──────────────────────────────────────────────────────────────

def handle_search(query: str) -> str:
    q = query.lower().strip()

    if any(w in q for w in ["news", "latest", "today", "happened"]):
        return search_news(query)

    elif any(w in q for w in ["what is", "define", "meaning of", "what does"]):
        word = q.replace("what is", "").replace("define", "") \
                .replace("meaning of", "").replace("what does", "").strip()
        return search_definition(word)

    elif any(w in q for w in ["+", "-", "*", "/", "percent", "equals", "calculate"]):
        return search_calculation(query)

    else:
        return search_general(query)