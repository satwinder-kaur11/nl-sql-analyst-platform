Create a README.md file in the project root for a project called 
"NL-to-SQL Data Analyst Platform".

Include these exact sections in this order:

1. A one-line description:
   "Ask any business question in plain English. 
    Get back an interactive chart and SQL query instantly."

2. ## Tech Stack
   A clean table with two columns: Layer | Technology
   Rows:
   - Frontend       | Streamlit
   - LLM            | Google Gemini 2.5 Pro //model you have to check 
   - Semantic Layer | Vanna.ai + ChromaDB
   - Database       | PostgreSQL
   - ORM            | SQLAlchemy (read-only enforced)
   - Visualization  | Plotly
   - Monitoring     | Token usage proxy (JSONL logging)

3. ## Project Structure
   Show the full folder tree with a one-line comment after each file 
   explaining what it does

4. ## Setup & Installation
   Step by step with exact commands:
   - Prerequisites (Docker, Python 3.10+, PostgreSQL)
   - Clone the repo
   - pip install -r requirements.txt
   - cp .env.example .env and fill in GEMINI_API_KEY
   - docker-compose up -d
   - python -m layer1_storage.seed
   - python -m layer2_semantic.train
   - python run_all_verifications.py
   - streamlit run layer5_ui/app.py

5. ## Environment Variables
   A table showing each .env key, what it is, and example value

6. ## How It Works
   5 bullet points, one per layer, plain English (non-technical)

7. ## Debugging & Developer Tools
   Three commands with one-line description each:
   - python debug_query.py
   - python token_dashboard.py
   - python run_all_verifications.py

8. ## Security
   3 bullet points:
   - Read-only SQLAlchemy engine
   - Forbidden keyword validator (DROP/DELETE/ALTER blocked)
   - .env never committed (gitignored)

9. ## License
   MIT License