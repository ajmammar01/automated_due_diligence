from tavily import TavilyClient
from schemas import ResearchPlan, ResearchNote
from llm import call_llm
import os
import logging

logger = logging.getLogger(__name__)

# Initialize Tavily
tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def create_research_plan(prompt: str) -> list[str]:
    """
    Analyzes the user query and breaks it down into search-optimized 
    atomic questions.
    """
    logger.info(f"🧠 Generating research plan for query: {prompt[:30]}...")
    system_msg_qstns = """
    You are an Expert Research Planner. 
    Your goal is to break down a complex user query into 2-3 distinct, 
    searchable research questions.

    Rules:
    1. Focus on 'Searchability': Questions should be optimized for a search engine (fact-based).
    2. Atomicity: Each question should cover a different aspect of the query.
    3. No Overlap: Ensure questions don't ask for the same information.
    4. Current Date: If the query requires recent info, include '2026' or 'latest' in the question.
    
    5. Intent Check: 
       - If the user provides a simple greeting (Hi, Hello), return [].
       - If the user provides a string of random characters, nonsense, or a 
         standalone number with no context (e.g., '123456', 'asdfgh'), return [].
       - Only generate questions if there is a clear RESEARCHABLE topic.
    """
    
    result = call_llm(system_msg_qstns, prompt, ResearchPlan)
    return result.questions

def get_web_search(question: str) -> ResearchNote:
    """Fetches real-time data and returns a structured ResearchNote."""
    
    # Fetch real data from the web
    search_result = tavily_client.search(query=question, search_depth="advanced", max_results=3)
    
    # Extract the content into a string for the LLM context
    context_parts = []
    for r in search_result['results']:
        context_parts.append(f"Source: {r['url']}\nContent: {r['content']}")
    
    context = "\n\n".join(context_parts)

    # Use the LLM to summarize the findings based ONLY on the context
    system_msg = (
        "You are a research assistant. Answer the user question strictly using the provided search context. "
        "Provide a detailed, grounded answer. Include citations in the text if possible."
    )
    prompt = f"SEARCH CONTEXT: \n{context}\n\nUSER QUESTION: {question}"

    # The LLM will now return a ResearchNote object (answer + sources)
    return call_llm(system_msg, prompt, ResearchNote)

def conduct_all_research(questions: list[str]) -> list[ResearchNote]:
    """Loops through questions and gathers ResearchNotes."""
    # 1. Guardrail: If the planner sent back an empty list, stop here!
    if not questions:
        logger.warning("⚠️ No research questions provided. Skipping web search.")
        return []

    logger.info(f"🌐 Starting web search for {len(questions)} questions...")
    notes = []
    
    for q in questions:
        # 2. Extra Safety: Skip empty strings or whitespace
        if not q.strip():
            logger.warning("Empty question string detected. Skipping...")
            continue

        print(f"Searching for: {q}")
        try:
            note = get_web_search(q)
            notes.append(note)
        except Exception as e:
            logger.error(f"Failed to search for '{q}': {e}")
        
    return notes