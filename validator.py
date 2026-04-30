from openai import OpenAI
import os
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)

# initialize the openai client
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def is_flagged(input: str) -> bool:
    '''Check whether the user input contains harmful content'''
    logger.info("🛡️ Running safety moderation check...")
    try:
        response = client.moderations.create(
            model='omni-moderation-latest',
            input=input
        )
        flagged = response.results[0].flagged
        if flagged:
            logger.warning("⚠️ Safety check failed: Input was flagged by moderation API.")
        return flagged
    except Exception as e:
        logger.error(f"Moderation API error: {e}")
        return False # Fail open, or change to True to fail closed

def is_valid(query):
    '''Check whether the user input is a valid query'''
    logger.info(f"🔍 Validating user query: '{query[:30]}...'")
    
    clean_query = query.strip()

    # 1. Check for empty string
    if not clean_query:
        logger.error("❌ Validation failed: User provided an empty string.")
        return {
            'status': 'error',
            'message': 'Please provide a topic to research.',
            'reason': 'query is empty'
        }
    
    # 2. Check for standalone numbers (e.g., "28395745")
    if clean_query.isdigit():
        logger.error(f"❌ Validation failed: Query is purely numeric: {clean_query}")
        return {
            'status': 'error',
            'message': 'Standalone numbers are not valid research topics. Please add some context!',
            'reason': 'query is purely numeric'
        }

    # 3. Check for extremely short queries (e.g., "a" or "hi")
    if len(clean_query) < 3:
        logger.error(f"❌ Validation failed: Query too short: {clean_query}")
        return {
            'status': 'error',
            'message': 'Your query is a bit too short. Please be more specific!',
            'reason': 'query too short'
        }
    
    # 4. Check for safety (API Call)
    if is_flagged(clean_query):
        return {
            'status': 'error',
            'message': 'I cannot research this topic due to safety guidelines.',
            'reason': 'unsafe content'
        }

    # 5. Success
    logger.info("✅ Validation successful.")
    return {
        'status': 'success',
        'message': 'input is valid',
        'query': clean_query
    }