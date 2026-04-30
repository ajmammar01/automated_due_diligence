from pipeline import run_research_critic
from report import save_report

if __name__ == "__main__":
    print("🤖 Welcome to the 2026 Research Agent")
    user_query = input("What topic should I investigate? ")
    
    # Run the engine
    result = run_research_critic(user_query)
    
    print("\n--- FINAL REPORT ---\n")
    print(result)

    # Save the report to a file
    save_report(result, user_query)