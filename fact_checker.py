import os
import json
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langchain_community.tools import TavilySearchResults
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

from dotenv import load_dotenv
load_dotenv()
# ==========================================
# 1. DEFINE THE STATE
# ==========================================
# This dictionary represents the memory of our agent.
class AgentState(TypedDict):
    claim: str          # The original claim from the YouTube video
    search_results: str # The raw text results from Tavily
    final_output: dict  # The final JSON that your pipeline.py expects

# ==========================================
# 2. DEFINE THE NODES (The Agent's Actions)
# ==========================================

def search_node(state: AgentState):
    """Searches the web using Tavily for live evidence."""
    print(f"🔍 [Agent] Searching web for: {state['claim']}")
    
    # Initialize Tavily
    search_tool = TavilySearchResults(max_results=3, include_raw_content=False)
    
    # Execute the search
    results = search_tool.invoke({"query": state["claim"]})
    
    # --- FIX: Safely handle LangChain's string vs list output ---
    if isinstance(results, str):
        try:
            # If LangChain returned a JSON string, convert it back to a list
            results = json.loads(results)
        except Exception:
            # If it's a plain text string for some reason, just return it directly
            return {"search_results": results}
    # -----------------------------------------------------------------
    
    # Format the results into a readable string for the LLM
    evidence_text = ""
    # Ensure results is actually a list before we loop
    if isinstance(results, list):
        for idx, res in enumerate(results):
            # Using .get() is much safer in case a key is missing
            url = res.get('url', 'Unknown URL')
            content = res.get('content', 'No content available')
            evidence_text += f"\nSource {idx+1}: {url}\nContent: {content}\n"
    else:
        # Fallback if Tavily returned something completely unexpected
        evidence_text = str(results)
    
    return {"search_results": evidence_text}


def reasoning_node(state: AgentState):
    """Uses Groq to analyze evidence and output the strict JSON format."""
    print("🧠 [Agent] Analyzing evidence with Groq...")
    
    # Initialize Groq (reads from GROQ_API_KEY env variable)
    # Using llama 3.1 8B because it is incredibly fast and highly capable
    llm = ChatGroq(
        model="llama-3.1-8b-instant", 
        temperature=0.0, # Strict 0.0 temperature for factual tasks
        max_tokens=512
    )
    
    # The Prompt: Notice how we ask for the exact JSON shape your Streamlit needs
    prompt = f"""
You are an expert fact-checker.
Your job is to analyze the claim using ONLY the provided evidence.
Classify the claim as EXACTLY one of: TRUE, FALSE, PARTIALLY TRUE, or UNVERIFIABLE.

CLAIM: "{state['claim']}"

EVIDENCE:
{state['search_results']}

Respond ONLY in valid JSON with this exact format. Do not add markdown blocks like ```json.
{{
  "verdict": "",
  "explanation": "Short explanation based on evidence",
  "evidence": [
    {{
      "source": "URL from evidence",
      "description": "Short quote or fact"
    }}
  ]
}}
"""
    
    # Call Groq API
    response = llm.invoke([HumanMessage(content=prompt)])
    
    # Parse the response safely
    try:
        raw_content = response.content.strip()
        # Clean up markdown formatting if the model accidentally adds it
        if raw_content.startswith("```json"):
            raw_content = raw_content[7:-3].strip()
        elif raw_content.startswith("```"):
            raw_content = raw_content[3:-3].strip()
            
        final_dict = json.loads(raw_content)
    except Exception as e:
        print(f"⚠️ [Agent] Error parsing JSON. Fallback triggered. Error: {e}")
        # Fallback dictionary matching your pipeline's exact expectations
        final_dict = {
            "verdict": "UNVERIFIABLE",
            "explanation": f"Model failed to return valid JSON. Raw output: {response.content}",
            "evidence": []
        }
        
    return {"final_output": final_dict}

# ==========================================
# 3. BUILD THE GRAPH (The LangGraph Engine)
# ==========================================

# Initialize the state machine
workflow = StateGraph(AgentState)

# Add our custom nodes
workflow.add_node("search", search_node)
workflow.add_node("reason", reasoning_node)

# Connect the flow
workflow.add_edge(START, "search")
workflow.add_edge("search", "reason")
workflow.add_edge("reason", END)

# Compile into a runnable application
app = workflow.compile()

# ==========================================
# 4. WRAPPER FUNCTION (For seamless integration)
# ==========================================

def verify_claim(claim: str) -> dict:
    """
    Your pipeline.py calls this exact function.
    """
    # Ensure API keys exist
    if not os.environ.get("GROQ_API_KEY"):
        raise ValueError("❌ Missing GROQ_API_KEY environment variable.")
    if not os.environ.get("TAVILY_API_KEY"):
        raise ValueError("❌ Missing TAVILY_API_KEY environment variable.")
        
    initial_state = {"claim": claim, "search_results": "", "final_output": {}}
    
    # Run the LangGraph agent
    result = app.invoke(initial_state)
    
    # Return JUST the dictionary, exactly as your pipeline expects!
    return result["final_output"]

# --- Quick Test ---
if __name__ == "__main__":
    # For testing locally, uncomment and add your keys here:
    #os.environ["GROQ_API_KEY"] = "your_groq_key"
    #os.environ["TAVILY_API_KEY"] = "your_tavily_key"
    
    test_claim = "The Great Wall of China is visible from the Moon."
    print("\n--- Testing Agent Workflow ---")
    result = verify_claim(test_claim)
    print("\n=== FINAL JSON OUTPUT ===")
    print(json.dumps(result, indent=4))
    