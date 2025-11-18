# summarizer.py
# Uses Groq API to summarize text or article URL.
# You said you have a GROQ API key. Set it as environment variable: GROQ_API_KEY

from dotenv import load_dotenv
import os

load_dotenv()
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage


GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY not set in environment. Check your .env file.")

# Initialize Groq LLM
llm = ChatGroq(
    api_key=GROQ_API_KEY,
    model="llama-3.3-70b-versatile",   # recommended model
    temperature=0.2
)

def fetch_article_text(url, max_chars=4000):
    """Fetch article page and return a cleaned main text (best-effort)."""
    try:
        r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html5lib")
        # Heuristic: prefer <article> tag, else long <p> groups
        article = soup.find("article")
        if article:
            texts = [p.get_text(strip=True) for p in article.find_all("p")]
        else:
            # fallback: gather top-level <p> but keep only longer paragraphs
            ps = soup.find_all("p")
            texts = [p.get_text(strip=True) for p in ps if len(p.get_text(strip=True)) > 40]
        joined = "\n\n".join(texts)
        return joined[:max_chars]
    except Exception:
        return ""

def summarize_text_with_groq(text: str) -> str:
    """Summarize article using Groq via LangChain ChatGroq."""
    
    prompt = f"""
    Summarize the following news article in 2–3 short and clear sentences:

    {text}
    """

    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content.strip()