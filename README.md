# Multi-Agent Business Analytics

Local enterprise-style analytics using Ollama, LangGraph, MySQL Northwind, Pandas, Plotly and Streamlit.

## Agents
1. Intent Understanding Agent, including an input-sufficiency loop
2. Planning Agent
3. SQL Generation Agent
4. Analysis Agent
5. Reporting Agent

## Windows setup
```powershell
cd D:\multi_agent_analytics_final
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
ollama list
python test_ollama.py
python test_database.py
streamlit run app.py
```

Update `.env` with the exact model returned by `ollama list` and your MySQL credentials.
Import your Northwind SQL file through MySQL Workbench before running the database test.

## Clarification loop
There is no sixth agent. The Intent Agent returns `is_sufficient=false` and one follow-up question. Streamlit collects the answer and invokes the same graph again with the combined request. After `MAX_CLARIFICATIONS`, safe defaults are used and recorded as assumptions.

## SQL safety
Use the read-only `analytics_reader` account. The application also rejects non-SELECT statements and dangerous keywords.
