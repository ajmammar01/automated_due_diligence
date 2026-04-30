import logging

# This sets the global look and feel of your logs
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger(__name__)



from report import write_report, critique_report, improve_report
from research import create_research_plan, conduct_all_research
from validator import is_valid

def run_research_critic(query):
    '''Global orchestration function'''

    # 1. Validation (Security Guard)
    validation = is_valid(query)
    
    if validation['status'] == 'error':
        logger.error(f"❌ Pipeline aborted: {validation['message']}") 
        return f"🚫 Validation Error: {validation['message']}"
        
    logging.info("🏗️ Planning research...")
    # 2. Planning (The Head)
    list_questions = create_research_plan(query)

    # --- NEW GUARDRAIL START ---
    # If the Planner decided this isn't researchable (like a greeting), stop here.
    if not list_questions:
        logger.info("👋 Casual conversation detected. Responding directly.")
        return (
            "Hello! I am your Research Assistant. I'm optimized for deep-dives, "
            "market analysis, and due diligence. What topic would you like me to "
            "investigate for you today?"
        )
    # --- NEW GUARDRAIL END ---

    logging.info(f"🔎 Conducting web search for {len(list_questions)} topics...")
    # 3. Research (The Legs)
    research_notes_objects = conduct_all_research(list_questions)

    # 4. Convert objects to text block
    formatted_research_text = ""
    for i, note in enumerate(research_notes_objects, 1):
        # We use getattr or a simple list check to ensure we don't crash if sources are missing
        sources_str = ", ".join([str(url) for url in note.sources]) if note.sources else "No sources provided"
        formatted_research_text += f"\n[Note {i}]\nContent: {note.answer}\nSources: {sources_str}\n"

    # If research failed to find anything, don't try to write a report
    if not formatted_research_text.strip():
        return "I conducted a search but couldn't find enough reliable information to generate a report. Try rephrasing your query!"

    logging.info("✍️ Writing initial report...")
    # 5. Writing (The Hands)
    report_text = write_report(formatted_research_text)

    logging.info("⚖️ Critiquing report for accuracy...")
    # 6. Critique (The Eye)
    critique_text = critique_report(
        report_text, 
        query, 
        list_questions, 
        formatted_research_text
    )

    logging.info("🚀 Finalizing improved report...")
    # 7. Improvement (The Polish)
    final_report = improve_report(report_text, critique_text)

    return final_report