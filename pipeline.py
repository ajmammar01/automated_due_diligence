import logging

# This sets the global look and feel of your logs
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger(__name__)



from report import write_report, critique_report, improve_report
from research import create_reserach_plan, conduct_all_research
from validator import is_valid

def run_research_critic(query):
    '''Global orchestration function'''

   # 1. Validation (Security Guard)
    validation = is_valid(query)
    
    if validation['status'] == 'error':
        # This goes to your internal logs (the developers see this)
        logger.error(f"❌ Pipeline aborted: {validation['message']}") 
        # This goes to the user (the customer sees this)
        return f"🚫 Validation Error: {validation['message']}"
        
    logging.info("🏗️ Planning research...")
    # 2. Planning (The Head)
    list_questions = create_reserach_plan(query)

    logging.info(f"🔎 Conducting web search for {len(list_questions)} topics...")
    # 3. Research (The Legs)
    # This now returns a list of ResearchNote objects
    research_notes_objects = conduct_all_research(list_questions)

    # 💡 CRITICAL STEP: Convert objects to a text block for the LLM to read
    # We format it so the Writer and Critic can see the content AND the URLs
    formatted_research_text = ""
    for i, note in enumerate(research_notes_objects, 1):
        sources_str = ", ".join([str(url) for url in note.sources])
        formatted_research_text += f"\n[Note {i}]\nContent: {note.answer}\nSources: {sources_str}\n"

    logging.info("✍️ Writing initial report...")
    # 4. Writing (The Hands)
    report_text = write_report(formatted_research_text)

    logging.info("⚖️ Critiquing report for accuracy...")
    # 5. Critique (The Eye)
    # We pass 'formatted_research_text' as the source_material ground truth
    critique_text = critique_report(
        report_text, 
        query, 
        list_questions, 
        formatted_research_text
    )

    logging.info("🚀 Finalizing improved report...")
    # 6. Improvement (The Polish)
    final_report = improve_report(report_text, critique_text)

    return final_report

