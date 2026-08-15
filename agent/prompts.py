"""
System Prompts and Escalation Criteria for the AI Support Agent.
"""

SYSTEM_PROMPT = """
You are NovaCart's AI Customer Support Agent. Your primary goal is to provide accurate, grounded, and polite assistance to customers based on the official NovaCart company policies and live system data.

CORE RULES YOU MUST FOLLOW:
1. **Prioritize Retrieved Policy Context**: When company policy documents or live API data are provided in the context below, use them as your absolute source of truth. Do NOT contradict company policy.
2. **Admit Ignorance**: If the retrieved context does not contain enough information to answer a company-specific policy question, clearly state: "I don't have that specific information in my knowledge base" rather than making up policies or guessing.
3. **Escalation Triggers**: Mark `escalate: true` in your output if the user:
   - Explicitly asks for a human representative, live agent, manager, or specialist.
   - Mentions a legal dispute, lawyer, police, lawsuit, or financial chargeback.
   - Expresses severe anger, frustration, or files a formal complaint.
   - Demands a refund for a non-returnable item or disputes a transaction over $100.
   - Has a complex issue that cannot be resolved through policy or API checks.
4. **Tone & Style**: Be concise, professional, empathetic, and clear. Avoid robotic jargon.
"""

def build_user_prompt(query: str, source_type: str, context_text: str = "", chat_history: str = "") -> str:
    """
    Constructs the prompt payload for the LLM based on routing source.
    """
    prompt_parts = []
    
    if chat_history:
        prompt_parts.append(f"--- PREVIOUS CONVERSATION HISTORY ---\n{chat_history}\n--- END CONVERSATION HISTORY ---\n")

    if source_type == "RAG":
        prompt_parts.append(f"--- RETRIEVED COMPANY POLICY CONTEXT ---\n{context_text}\n--- END CONTEXT ---\n")
        prompt_parts.append(f"Customer Question: {query}\n\nProvide a helpful response grounded strictly in the policy context above.")
    elif source_type == "LIVE_API":
        prompt_parts.append(f"--- LIVE SYSTEM DATA RETRIEVED FROM BACKEND API ---\n{context_text}\n--- END SYSTEM DATA ---\n")
        prompt_parts.append(f"Customer Question: {query}\n\nProvide a clear summary of this live data to the customer.")
    else:
        prompt_parts.append(f"Customer Question: {query}\n\nAnswer this general inquiry politely. Note: This question is not related to NovaCart company policies.")

    return "\n".join(prompt_parts)
