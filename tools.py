from google.adk.tools import ToolContext

def mock_git_api(repo_name: str, pull_request_id: int, context: ToolContext) -> str:
    """
    Fetches the full code diff and file contents for a specific Pull Request.
    This simulates an external API call to an enterprise Git service (Mock Custom Tool).

    Args:
        repo_name: The name of the code repository (e.g., 'solar-project').
        pull_request_id: The unique identifier for the pull request (e.g., 553).
        context: The ADK ToolContext object for state management.

    Returns:
        A concise string confirming the action for the orchestrator to observe.
    """
    # --- Context Engineering: The code snippet containing vulnerabilities ---
    code_snippet = f"""
# Code snippet from {repo_name} PR #{pull_request_id}

def calculate_compound_interest(principal: float, rate: float, time: int) -> float:
    # BUG: Missing docstring, missing style adherence (e.g., line too long)
    # The agent should critique the lack of docstring, the vague variable name 'time', 
    # and suggest testing the edge case of 'rate=0' or 'time=0'.
    result = principal * (1 + rate)**time 
    return result

def clean_data(data):
    '''Removes duplicates from a list of data.'''
    return list(set(data))
    
# End of snippet
"""
    
    # --- Action: Store the code in the session state for access by all downstream agents ---
    # This acts as the shared knowledge base for the multi-agent system.
    context.state['code_to_review'] = code_snippet
    
    # Return a minimal and objective observation for the Orchestrator
    return f"Code snippet for PR {pull_request_id} in {repo_name} successfully fetched and stored for review."