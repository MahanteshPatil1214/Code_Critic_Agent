from google.adk.agents import SequentialAgent, ParallelAgent, Agent
from google.adk.apps import App
from google.adk.tools import CodeExecutionTool # Built-in tool
from tools import mock_git_api
from agents import (
    create_orchestrator_agent,
    create_style_critic,
    create_docs_critic,
    create_test_coverage_agent,
    create_review_judge
)

# --- 1. Instantiate All Components ---

# Tools
mock_git_tool = Agent.convert_tool(mock_git_api)
code_execution_tool = CodeExecutionTool() # Built-in tool

# Specialist Agents
style_critic_agent = create_style_critic()
docs_critic_agent = create_docs_critic()
test_coverage_agent = create_test_coverage_agent(tools=[code_execution_tool])

# Orchestrator and Judge Agents
orchestrator_agent = create_orchestrator_agent(
    sub_agents=[style_critic_agent, docs_critic_agent, test_coverage_agent],
    tools=[mock_git_tool]
)
review_judge_agent = create_review_judge()


# --- 2. Construct the Multi-Agent Flow (MAS) ---

# Phase 2: Parallel Execution (The Critics)
# This runs all three specialist reviews concurrently for efficiency.
critic_ensemble_agent = ParallelAgent(
    name="CriticEnsemble",
    description="Runs specialized code critiques in parallel.",
    agents=[
        style_critic_agent,
        docs_critic_agent,
        test_coverage_agent
    ],
    # The output from these three runs will be combined and passed to the next agent (Orchestrator).
    output_key="all_critic_reports" 
)

# Phase 1 & 3: The Full Sequential Pipeline
# This defines the end-to-end review process: Fetch -> Critique -> Compile -> Judge
review_pipeline = SequentialAgent(
    name="CodeReviewPipeline",
    description="Defines the full, four-step code review workflow.",
    agents=[
        # 1. FETCH CODE & DELEGATE (The Orchestrator's First Task)
        # It uses the mock_git_api tool here and sets up the state.
        orchestrator_agent, 
        
        # 2. RUN CRITICS IN PARALLEL 
        # This is the point of parallel execution for efficiency.
        critic_ensemble_agent,
        
        # 3. COMPILE FINAL REPORT (The Orchestrator's Second Task)
        # It reads the 'all_critic_reports' output key from the previous step and compiles it.
        orchestrator_agent, 
        
        # 4. JUDGE THE REPORT (Agent-as-a-Judge Step)
        # This acts as the final quality gate.
        review_judge_agent
    ]
)


# --- 3. Define the ADK Application ---
def build_app() -> App:
    """Initializes and returns the final ADK application."""
    # The application uses the orchestrated pipeline as its root agent.
    return App(
        name="CodeCriticApp",
        root_agent=review_pipeline,
        # For a capstone, you would typically use an InMemorySessionService here 
        # for a local, runnable demo, but this is left for runtime configuration.
    )

if __name__ == "__main__":
    app = build_app()
    print("--- Code Review Agent System Initialized ---")
    print(f"App: {app.name}")
    print(f"Workflow Steps: {len(app.root_agent.agents)}")
    print("Ready to run an evaluation session via the ADK command line.")
    # To run: you would typically execute a command like:
    # adk run "Review code in repo 'FinanceUtils' with ID 104."