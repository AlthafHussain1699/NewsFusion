🗞️ NewsFusion — AI-Powered News Aggregator & Summarizer

NewsFusion is a daily AI-powered news aggregator that fetches the top 5 headlines from major international and Indian English news sources, summarizes each article using Groq LLM (via LangChain), and displays everything inside a clean minimal Streamlit web UI.

💡 Perfect for users who want all major headlines in one place — summarized and updated daily.

🚀 Features
✅ Top Headlines Aggregation

Automatically scrapes the front-page headlines from:

BBC News

Hindustan Times

India Today

The Indian Express

(Easily extendable — add more news sites in sources.py)

🤖 AI Summaries (via Groq + LangChain)

Each article gets a 2–3 sentence summary

Uses Groq Chat Models (fast + cheap)

Drop-in replacement for OpenAI/Anthropic if needed

🎨 Minimal & Clean Web UI

Built with Streamlit

Headlines grouped by news source

Summaries appear instantly under each story

⏱️ Runs Daily

Can be triggered manually or via scheduled task (cron / Windows Task Scheduler)

📁 Project Structure
newsfusion/
│── main.py                  # Streamlit app
│── sources.py               # Scrapers for news websites
│── summarizer.py            # Groq + LangChain summarizer
│── requirements.txt
│── .env                     # API keys
│── README.md
│── venv/                    # (optional) virtual environment
│── output/
│     └── headlines.json     # cached results

🔧 Installation
1. Clone the Repository
git clone https://github.com/<your-username>/newsfusion.git
cd newsfusion

2. Create & Activate Virtual Environment

Windows (PowerShell):

python -m venv venv
venv\Scripts\activate


Mac/Linux:

python3 -m venv venv
source venv/bin/activate

3. Install Dependencies
pip install -r requirements.txt

🔑 Environment Variables

Create a .env file in the project root:

GROQ_API_KEY=your_groq_api_key_here


You can get your key here:
🔗 https://console.groq.com/keys

▶️ Running the App
streamlit run main.py


It will open automatically in your browser at:

👉 http://localhost:8501/

🧠 How It Works
1. Scraping

sources.py uses Requests + BeautifulSoup to fetch the top 5 headlines from:

BBC homepage

Hindustan Times homepage

India Today homepage

Indian Express homepage

2. Summarization

summarizer.py uses:

from langchain_groq import ChatGroq


with a supported model (e.g., llama3-8b-8192).

3. Display UI

main.py creates a clean Streamlit interface:

Source → Headlines → Links → Summaries
