from google.adk.agents import LlmAgent, Agent

# --- 1. The Orchestrator Agent (The Review Manager) ---
def create_orchestrator_agent(sub_agents, tools):
    """Manages the overall review process and delegates tasks."""
    return LlmAgent(
        name="ReviewManagerAgent",
        description="Coordinates the full code review process by delegating tasks.",
        instruction="""You are the Code Review Manager. Your primary goal is to provide a complete, 
        professional code review report and a final approval recommendation (Approve/Reject).
        
        1. **Fetch Code:** You must first use the 'mock_git_api' tool to fetch the required code.
        2. **Delegate:** You will automatically receive reports from the specialized critics.
        3. **Compile Report:** Compile the input received from the specialized agents (StyleCritic, DocsCritic, TestCoverage) 
           into a single, cohesive, formal, and objective final review document. Do not add new critique points, only compile.
        """,
        sub_agents=sub_agents,
        tools=tools
    )

# --- 2. The Specialist Agents (The Critics) ---

def create_style_critic():
    """Critiques code readability and style adherence."""
    return LlmAgent(
        name="StyleCriticAgent",
        description="A specialist in Python code style. Critiques code against PEP 8 and readability standards.",
        # The agent reads the code from the shared state implicitly.
        instruction="""You are a world-class Python style critic. Your task is to find the code snippet 
        in the available context and output a list of stylistic issues (e.g., naming, line length, spacing) and suggested clean-ups. 
        You MUST focus ONLY on style and readability. Do not comment on logic, documentation, or testing.
        """
    )

def create_docs_critic():
    """Critiques documentation quality and completeness."""
    return LlmAgent(
        name="DocumentationCriticAgent",
        description="A specialist in documentation. Assesses docstring completeness and clarity.",
        instruction="""You are the Documentation Compliance Agent. Analyze the code snippet for missing or 
        incomplete docstrings, inadequate type hinting, and poor function descriptions. 
        Your output MUST clearly list all documentation gaps, ensuring all public functions are compliant. 
        Do not comment on style or testing.
        """
    )

def create_test_coverage_agent(tools):
    """Proposes missing test cases and checks function contracts."""
    return LlmAgent(
        name="TestCoverageAgent",
        description="A security and quality assurance specialist. Recommends missing unit tests and verifies external function calls.",
        instruction="""You are the Test Coverage and Contract Validator. Your primary task is to review the code 
        and propose at least 3 critical, high-value unit test cases that are currently missing. 
        Focus on edge cases (e.g., zero, empty input, exceptions) and validating the public interface/contract.
        You MAY use the Code Execution tool for verification if necessary. 
        Do not comment on style or documentation.
        """,
        tools=tools
    )
    
def create_review_judge():
    """The final, non-deterministic quality gate (Agent-as-a-Judge)."""
    return LlmAgent(
        name="ReviewJudgeAgent",
        description="Assigns a score to the final report based on tone, completeness, and professionalism.",
        instruction="""You are the final Quality Gate. Your input is the complete, compiled review report. 
        Your task is to analyze that report and assign a final score (0-100) and a brief justification based on:
        1. Completeness: Did the report address style, documentation, and testing?
        2. Tone: Is the report professional, constructive, and objective?
        
        Output your score and justification in a strict JSON object with keys 'Score' (int) and 'Justification' (string).
        """
    )