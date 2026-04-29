from tavily import TavilyClient
from schemas import ResearchPlan, ResearchNote
from llm import call_llm
import os
import logging

logger = logging.getLogger(__name__)

tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def create_research_plan(prompt: str) -> list[str]:
    """
    Analyzes the user query and breaks it down into search-optimized 
    atomic questions.
    """
    logger.info(f"🧠 Generating research plan for query: {query[:30]}...")
    system_msg_qstns = """
    You are an Expert Research Planner. 
    Your goal is to break down a complex user query into 2-3 distinct, 
    searchable research questions.

    Rules:
    1. Focus on 'Searchability': Questions should be optimized for a search engine (fact-based).
    2. Atomicity: Each question should cover a different aspect of the query.
    3. No Overlap: Ensure questions don't ask for the same information.
    4. Current Date: If the query requires recent info, include '2026' or 'latest' in the question.
    """
    
    # We pass the ResearchPlan schema to ensure structured output
    result = call_llm(system_msg_qstns, prompt, ResearchPlan)
    
    # Return the actual list of strings for the next step in the pipeline
    return result.questions



def get_web_search(question: str) -> ResearchNote:
    '''Fetches real time data and return a consolidated string for the LLM'''

    # Fetch real data from the web
    search_result = tavily.search(query=question, search_depth="advanced", max_results=3)
    
    # Extract the content into a string for the LLM context
    context = "\n".join([f"source: {r['url']}\nContent: {r['content']}" for r in search_result['results']])
    urls = [r['url'] for r in search_result['results']]

    # Use the LLM to summarize the findings based ONLY on the context
    system_msg = "You are a research assistant. Answer the user question strcitly using the provided search context. If the answer isn't there, say you don't know."
    prompt = f"SEARCH CONTEXT: \n{context}\n\nUSER QUESTION: {question}"

    # use the llm call
    return call_llm(system_msg, prompt, ResearchNote)


def conduct_all_research(questions: list[str]) -> list[ResearchNote]:
    logger.info(f"🌐 Starting web search for {len(list_questions)} questions...")
    notes = []
    for q in questions:
        print(f"Searching for: {q}")
        note = get_web_search(q)
        notes.append(note)
    return notes




