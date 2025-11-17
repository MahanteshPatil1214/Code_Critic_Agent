from google.adk.tools import ToolContext

def mock_git_api(repo_name: str, pull_request_id: int, context: ToolContext) -> str:
    """
    Fetches the full code diff and file contents for a specific Pull Request.
    This simulates an external API call to an enterprise Git service.

    Args:
        repo_name: The name of the code repository (e.g., 'solar-project').
        pull_request_id: The unique identifier for the pull request (e.g., 553).
        context: The ADK ToolContext object for state management.

    Returns:
        A string containing the code snippet or diff to be reviewed.
    """
    # --- STEP 1: Store the fetched code directly into the Session State/Context ---
    code_snippet = f"""
    # Code snippet from {repo_name} PR #{pull_request_id}
    # This entire block is now stored in the session context.
    
    def calculate_compound_interest(principal: float, rate: float, time: int) -> float:
        # BUG: Missing docstring, missing type hints in comment, variable name 'time' is vague
        return principal * (1 + rate)**time 
    
    # End of snippet
    """
    
    # Store the code in the session state for easy access by downstream agents
    # This demonstrates Context Engineering/Session State management.
    context.state['code_to_review'] = code_snippet
    
    # Return a concise string for the LLM to process and acknowledge the success
    return f"Code snippet for PR {pull_request_id} successfully fetched and stored for review."