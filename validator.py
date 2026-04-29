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
    response = client.moderations.create(
        model='omni-moderation-latest',
        input=input
    )
    flagged = response.results[0].flagged
    if flagged:
        logger.warning("⚠️ Safety check failed: Input was flagged by moderation API.")
    return flagged

def is_valid(query):
    '''Check whether the user input is a valid query'''
    logger.info(f"🔍 Validating user query: '{query[:30]}...'")
    
    # 1. Check for empty string
    if not query.strip():
        logger.error("❌ Validation failed: User provided an empty string.")
        return {
            'status': 'error',
            'message': 'invalid input',
            'reason': 'query is empty'
        }
    
    # 2. Check for safety
    if is_flagged(query):
        return {
            'status': 'error',
            'message': 'invalid input',
            'reason': 'unsafe content'
        }

    # 3. Success
    logger.info("✅ Validation successful.")
    return {
        'status': 'success',
        'message': 'input is valid',
        'query': query
    }