# sources.py
# Per-site headline extraction with site-specific selectors + fallbacks

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
}

def _get_soup(url, timeout=10):
    resp = requests.get(url, headers=HEADERS, timeout=timeout)
    resp.raise_for_status()
    return BeautifulSoup(resp.text, "html5lib")

def _unique_texts(items, limit=5):
    seen = set()
    out = []
    for text, url in items:
        t = text.strip()
        if not t: 
            continue
        if t in seen:
            continue
        seen.add(t)
        out.append((t, url))
        if len(out) >= limit:
            break
    return out

def _fallback_headlines(soup, base_url, limit=5):
    # Generic fallback: look for h1/h2/h3 anchors, dedupe and return top N
    candidates = []
    for tagname in ("h1", "h2", "h3"):
        for tag in soup.find_all(tagname):
            text = tag.get_text(strip=True)
            # try to get a link
            a = tag.find("a")
            href = a["href"] if a and a.has_attr("href") else None
            if href:
                href = urljoin(base_url, href)
            else:
                # maybe parent link
                parent_a = tag.find_parent("a")
                if parent_a and parent_a.has_attr("href"):
                    href = urljoin(base_url, parent_a["href"])
            candidates.append((text, href or base_url))
    return _unique_texts(candidates, limit=limit)

def get_bbc_top(headline_limit=5):
    url = "https://www.bbc.com/news"
    try:
        soup = _get_soup(url)
    except Exception:
        # Try the global BBC domain
        url = "https://www.bbc.com"
        soup = _get_soup(url)

    # site-specific attempt: BBC uses promo headings with class 'gs-c-promo-heading__title'
    items = []
    for h in soup.find_all("h3", class_="gs-c-promo-heading__title"):
        a = h.find_parent("a")
        href = a["href"] if a and a.has_attr("href") else None
        if href:
            href = urljoin("https://www.bbc.com", href)
        items.append((h.get_text(strip=True), href or url))
    if len(items) >= headline_limit:
        return _unique_texts(items, limit=headline_limit)
    # fallback
    return _fallback_headlines(soup, url, headline_limit)

def get_hindustantimes_top(headline_limit=5):
    url = "https://www.hindustantimes.com/"
    soup = _get_soup(url)
    items = []
    # Attempt: HT often has headlines in <h2> or <h3> with link inside
    for tag in soup.select("h2, h3"):
        a = tag.find("a")
        if a and a.has_attr("href"):
            href = urljoin(url, a["href"])
            items.append((a.get_text(strip=True), href))
    if len(items) >= headline_limit:
        return _unique_texts(items, limit=headline_limit)
    return _fallback_headlines(soup, url, headline_limit)

def get_indiatoday_top(headline_limit=5):
    url = "https://www.indiatoday.in/"
    soup = _get_soup(url)
    items = []
    # common selectors observed: 'featured-article' blocks or h2/h3 inside .story or .one-liner
    for sel in ['.featured-article h2 a', '.story-heading a', 'h2 a', 'h3 a', 'a.story__link']:
        for a in soup.select(sel):
            href = a.get("href")
            if not href: 
                continue
            href = urljoin(url, href)
            items.append((a.get_text(strip=True), href))
    if len(items) >= headline_limit:
        return _unique_texts(items, limit=headline_limit)
    return _fallback_headlines(soup, url, headline_limit)

def get_indianexpress_top(headline_limit=5):
    url = "https://indianexpress.com/"
    soup = _get_soup(url)
    items = []
    # Indian Express often uses h2 with an anchor
    for a in soup.select("h2 a, h3 a, .article a"):
        href = a.get("href")
        if not href:
            continue
        href = urljoin(url, href)
        items.append((a.get_text(strip=True), href))
    if len(items) >= headline_limit:
        return _unique_texts(items, limit=headline_limit)
    return _fallback_headlines(soup, url, headline_limit)
