import logging
from schemas import Research
from llm import call_llm
from datetime import datetime
import os

logger = logging.getLogger(__name__)

# Write first report
def write_report(research_notes: str) -> str:
    """Generate a grounded report with citations."""
    logger.info("✍️ Drafting the initial research report...")
    
    report_system_message = (
        "You are a professional technical writer. "
        "Synthesize the provided research notes into a concise 4-sentence report. "
        "CRITICAL: Use inline citations like [1], [2] based on the sources provided. "
        "Stick strictly to the facts in the notes."
    )

    result = call_llm(report_system_message, research_notes, Research)
    logger.info("✅ Initial draft complete.")
    return result.research

# Critique report
def critique_report(report_text: str, original_query: str, research_questions: list, source_material: str) -> str:
    """Critique the report for accuracy and coverage."""
    logger.info("⚖️ Analyzing report accuracy (Self-Correction Step)...")

    delimiter = "####"
    critique_system_message = f"""
    You are a Fact-Checker and Critical Analyzer. 
    Compare the report delimited by {delimiter} against:
    1. Original Intent: {original_query}
    2. Planned Questions: {research_questions}
    3. Source Data: {source_material}

    Check for:
    - Hallucinations: Does the report mention things NOT in the source data?
    - Missing Data: Did it ignore a key answer from the research questions?
    - Citations: Are the claims properly linked to the sources?
    
    If the report is perfect, find one way to make it more professional.
    Return concise bullet points.
    """
    
    critique_prompt = f"REPORT TO CHECK:\n{delimiter}{report_text}{delimiter}"

    result = call_llm(critique_system_message, critique_prompt, Research)
    logger.info("🧐 Critique finished. Improvements identified.")
    return result.research

# Improve report
def improve_report(original_report: str, critique_points: str) -> str:
    """Refine the report based on the critique."""
    logger.info("🚀 Applying refinements to the final report...")

    delimiter = "####"
    improve_system_message = (
        f"You are a Senior Editor. Refine the report delimited by {delimiter} "
        f"by addressing these specific critiques:\n{critique_points}\n"
        "Maintain a limit of 5 sentences. Ensure all citations are preserved."
    )
    
    result = call_llm(improve_system_message, original_report, Research)
    logger.info("✨ Final version polished and ready.")
    return result.research


# Save report to a file
def save_report(content: str, query: str):
    """Saves the final report to a timestamped file."""
    # 1. Create a 'reports' folder if it doesn't exist
    if not os.path.exists("reports"):
        os.makedirs("reports")
    
    # 2. Create a filename based on the date and query
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    # Clean the query to make it a safe filename
    safe_name = "".join(x for x in query[:20] if x.isalnum() or x in " -_").strip()
    filename = f"reports/report_{timestamp}_{safe_name}.md"
    
    # 3. Save it
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"# Research Report: {query}\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
        f.write(content)
    
    print(f"\n💾 Report saved to: {filename}")