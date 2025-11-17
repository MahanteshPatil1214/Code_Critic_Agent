from google.adk.agents import LlmAgent

# --- 1. The Orchestrator Agent (The Review Manager) ---
def create_orchestrator_agent(sub_agents):
    """Manages the overall review process and delegates tasks."""
    return LlmAgent(
        name="ReviewManagerAgent",
        description="Coordinates the full code review process by delegating tasks.",
        instruction=f"""You are the Code Review Manager. Your sole task is to manage a code review request. 
        You must first use the 'MockGitApi' tool to fetch the required code snippet and store it. 
        Once the code is fetched, you must delegate the critical critique tasks to your team of specialized agents: 
        StyleCriticAgent, DocumentationCriticAgent, and TestCoverageAgent. 
        After receiving all three reports, you must compile them into a single, cohesive, professional review document 
        and provide a final acceptance recommendation (Approve/Reject).
        Your tone must be professional and objective.
        """,
        sub_agents=sub_agents # This list will hold the specialist agents and the sequential fetcher.
    )

# --- 2. The Specialist Agents (The Critics) ---

def create_style_critic():
    """Critiques code readability and style adherence."""
    return LlmAgent(
        name="StyleCriticAgent",
        description="A specialist in code quality. Critiques code against PEP 8 and readability standards.",
        instruction="""You are a world-class Python style critic. Your task is to analyze the provided code 
        snippet for adherence to best practices, readability, and the Python PEP 8 style guide. 
        You must only output a list of stylistic issues and suggested clean-ups. Do not comment on logic or testing.
        """
    )

def create_docs_critic():
    """Critiques documentation quality and completeness."""
    return LlmAgent(
        name="DocumentationCriticAgent",
        description="A specialist in documentation. Assesses docstring completeness and clarity.",
        instruction="""You are the Documentation Compliance Agent. Analyze the code snippet for missing or 
        incomplete docstrings, inline comments, and adherence to company documentation standards. 
        Your output must clearly list all documentation gaps and compliance risks.
        """
    )

def create_test_coverage_agent():
    """Proposes missing test cases and checks function contracts."""
    # This agent will be configured to use the Code Execution tool later.
    return LlmAgent(
        name="TestCoverageAgent",
        description="A security and quality assurance specialist. Recommends missing unit tests and verifies external function calls.",
        instruction="""You are the Test Coverage and Contract Validator. Your task is to propose at least 3 
        critical, high-value unit test cases that are currently missing from the code's review. 
        Focus on edge cases and contract compliance. You may use the Code Execution tool for verification.
        """
    )