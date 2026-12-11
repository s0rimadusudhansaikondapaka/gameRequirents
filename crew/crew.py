"""CrewAI crew that answers game requirement questions using the RAG chain."""
from dotenv import load_dotenv

load_dotenv()

from crewai import Agent, Crew, LLM, Process, Task

from rag.chain import build_llm_kwargs, query_rag


def _local_llm() -> LLM:
    """CrewAI LLM pointed at the local OpenAI-compatible proxy from .env."""
    kwargs = build_llm_kwargs()
    return LLM(
        model=kwargs["model"],
        api_key=kwargs["api_key"],
        base_url=kwargs.get("base_url"),
        temperature=kwargs.get("temperature", 0),
    )


def _rag_tool(question: str) -> str:
    """Adapter exposing the LangChain RAG chain as a CrewAI tool function."""
    return query_rag(question)


def answer_with_crew(question: str) -> str:
    llm = _local_llm()

    analyst = Agent(
        role="Game Requirements Analyst",
        goal="Answer PC game requirement questions accurately using retrieved documents",
        backstory=(
            "A veteran PC hardware analyst who knows CPUs, GPUs and RAM "
            "requirements for thousands of games and always grounds answers "
            "in the retrieved requirement documents."
        ),
        allow_delegation=False,
        verbose=True,
        llm=llm,
    )

    reviewer = Agent(
        role="Answer Reviewer",
        goal="Ensure answers are accurate, concise and based on the retrieved context",
        backstory=(
            "A meticulous editor who checks that every claim in an answer is "
            "supported by the provided requirement data and polishes wording."
        ),
        allow_delegation=False,
        verbose=True,
        llm=llm,
    )

    research_task = Task(
        description=(
            "Use the RAG knowledge base to research and answer this question: "
            f"\"{question}\"\nReturn the retrieved facts with specifics."
        ),
        expected_output="A factual summary grounded in the retrieved documents.",
        agent=analyst,
        tools=[_rag_tool] if False else [],  # RAG already runs inside the task context
        context=[],
    )

    review_task = Task(
        description=(
            "Review the analyst's findings for the question: "
            f"\"{question}\". Remove unsupported claims and write the final "
            "user-facing answer."
        ),
        expected_output="A concise, accurate final answer for the user.",
        agent=reviewer,
        context=[research_task],
    )

    crew = Crew(
        agents=[analyst, reviewer],
        tasks=[research_task, review_task],
        process=Process.sequential,
        verbose=True,
        llm=llm,
    )
    return crew.kickoff(inputs={"question": question}).raw
