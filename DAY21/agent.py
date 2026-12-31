import json
import logging

from llm import chat, MODEL
from literature import research_literature
from papers import PaperSearchError

from tools import (
    SearchError,
    search_web,
    read_webpage,
    add_research_note,
    get_research_notes,
    verify_finding,
    get_verified_research_notes,
    research_notes
)

logger = logging.getLogger("ai-agent")


AVAILABLE_TOOLS = {
    "search_web": search_web,
    "read_webpage": read_webpage,
    "add_research_note": add_research_note,
    "get_research_notes": get_research_notes,
    "verify_finding": verify_finding
}


class NoFindingsError(Exception):
    """The web research ended without a verified finding."""


def describe_tool(name, description, parameters):
    """Describe one tool in the format the API needs."""
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {
                    parameter: {
                        "type": "string",
                        "description": meaning
                    }
                    for parameter, meaning in parameters.items()
                },
                "required": list(parameters)
            }
        }
    }


TOOLS = [
    describe_tool(
        "search_web",
        "Search the web. Returns titles, URLs and snippets.",
        {"query": "Search query."}
    ),
    describe_tool(
        "read_webpage",
        "Download a webpage and return its text.",
        {"url": "Webpage URL."}
    ),
    describe_tool(
        "add_research_note",
        "Store an important research finding.",
        {
            "source": "Source URL or source name.",
            "finding": "Important research finding.",
            "evidence": "Text from the source that supports the finding."
        }
    ),
    describe_tool(
        "get_research_notes",
        "Return all research notes collected so far.",
        {}
    ),
    describe_tool(
        "verify_finding",
        "Check whether the evidence supports a stored finding. "
        "Use exactly the same source and finding as in the stored note.",
        {
            "source": "Source of the stored note.",
            "finding": "Finding of the stored note.",
            "evidence": "Evidence that supports the finding."
        }
    )
]


def generate_report(
    user_request,
    verified_notes
):
    """
    Generate a research report from
    verified research findings.
    """

    research_text = "\n\n".join(
        [
            (
                f"Source: {note['source']}\n"
                f"Finding: {note['finding']}\n"
                f"Evidence: {note['evidence']}"
            )
            for note in verified_notes
        ]
    )

    response = chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional research "
                    "report writer. "
                    "Write a clear, structured report "
                    "using only the supplied verified "
                    "research findings. "
                    "Do not invent facts or sources. "
                    "If the available research is "
                    "insufficient for a section, say so."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Research request:\n"
                    f"{user_request}\n\n"
                    f"Verified research findings:\n"
                    f"{research_text}\n\n"
                    "Create a report with the following "
                    "sections:\n"
                    "1. Executive Summary\n"
                    "2. Introduction\n"
                    "3. Key Findings\n"
                    "4. Analysis\n"
                    "5. Limitations\n"
                    "6. Conclusion\n"
                    "7. Sources\n\n"
                    "List the sources used in the "
                    "verified findings. "
                    "Do not create URLs that were not "
                    "provided in the research findings."
                )
            }
        ]
    )

    return response.message.content


def research_agent(
    user_request,
    max_steps=100,
    progress_callback=None,
    papers=()
):
    def emit(message):
        if progress_callback:
            progress_callback(message)
    """
    Run the autonomous research agent.

    The agent must collect and verify research
    findings before it is allowed to finish.
    """

    plan = create_research_plan(
        user_request
    )

    print("\n" + "=" * 60)
    print("RESEARCH PLAN")
    print("=" * 60)
    print(plan)

    emit({
        "type":"plan",
        "message":"Research plan created",
        "plan":plan
    })

    messages = [
        {
            "role": "system",
            "content": (
                "You are a research agent. "

                "Investigate the user's request using "
                "the available tools. "

                "Follow the research plan carefully. "

                "First search for relevant sources. "

                "After reading a useful source, "
                "extract important findings and call "
                "add_research_note to store them. "

                "After storing an important finding, "
                "use verify_finding to determine whether "
                "the evidence actually supports the finding. "

                "Continue researching until the research "
                "question has been adequately investigated. "

                "Do not finish the research with zero "
                "verified findings. "

                "Do not invent sources or evidence."
            )
        },
        {
            "role": "user",
            "content": (
                f"Research request:\n{user_request}\n\n"
                f"Research plan:\n{plan}"
                f"{list_papers(papers)}"
            )
        }
    ]

    for step in range(max_steps):

        print(
            f"\n--- Agent Step {step + 1} ---"
        )

        emit({
            "type": "step",
            "step": step + 1,
            "message": f"Agent step {step + 1}"
        })

        response = chat(
            model=MODEL,
            messages=messages,
            tools=TOOLS
        )

        messages.append(
            response.message.model_dump(exclude_none=True)
        )

        # -------------------------------------------------
        # The LLM did not request a tool.
        # Do NOT immediately accept this as completion.
        # First check whether verified findings exist.
        # -------------------------------------------------

        if not response.message.tool_calls:

            verified_notes = (
                get_verified_research_notes()
            )

            if verified_notes:

                print(
                    "\nResearch complete."
                )

                print(
                    "Verified findings collected:",
                    len(verified_notes)
                )

                return response.message.content

            else:

                print(
                    "\nAgent attempted to finish "
                    "without verified findings."
                )

                print(
                    "Continuing research..."
                )

                messages.append({
    "role": "user",
    "content": (
        "You attempted to finish without collecting "
        "any verified research findings. "
        "You MUST perform another research action now. "
        "Do not provide a final answer. "
        "Choose one of these actions:\n"
        "1. Call search_web to find another source.\n"
        "2. Call read_webpage to inspect a source.\n"
        "3. Call add_research_note after extracting "
        "a finding from a source.\n"
        "4. Call verify_finding after storing a finding.\n"
        "You must call a tool in your next response."
    )
})

                continue

        # -------------------------------------------------
        # Execute every tool requested by the model.
        # -------------------------------------------------

        for tool_call in (
            response.message.tool_calls
        ):

            tool_name = (
                tool_call.function.name
            )

            arguments = (
                tool_call.function.arguments
            )

            print(
                f"\nCalling tool: {tool_name}"
            )

            print(
                f"Arguments: {arguments}"
            )

            emit({
                "type": "tool",
                "tool": tool_name,
                "message": f"Using tool: {tool_name}"
            })

            tool_function = (
                AVAILABLE_TOOLS.get(
                    tool_name
                )
            )

            if tool_function is None:

                result = (
                    f"Unknown tool: "
                    f"{tool_name}"
                )

            else:

                try:

                    # The API sends the arguments as JSON text
                    result = tool_function(
                        **json.loads(arguments or "{}")
                    )

                except SearchError:
                    # Without search the report would be guesswork, so stop here
                    raise

                except Exception as e:

                    result = {
                        "status": "error",
                        "tool": tool_name,
                        "error": str(e)
                    }

                    print(
                        f"Tool error: {e}"
                    )

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

            emit({
                "type": "tool_complete",
                "tool": tool_name,
                "message": f"Completed: {tool_name}"
            })

    return (
        "The agent reached its maximum "
        "number of steps before completing "
        "the research."
    )


def create_research_plan(
    user_request
):
    """
    Create a concise research plan.
    """

    response = chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a research planning assistant. "

                    "Create a concise and ordered research "
                    "plan for the user's research request. "

                    "The plan should identify the main "
                    "research objectives that need to be "
                    "investigated. "

                    "Return only the numbered research steps."
                )
            },
            {
                "role": "user",
                "content": user_request
            }
        ]
    )

    return response.message.content



def list_papers(papers):
    """Tell the agent which papers were already found, so it can read them."""
    if not papers:
        return ""

    lines = "\n".join(
        f"- {paper['title']}: {paper['url']}" for paper in papers
    )

    return (
        "\n\nThese research papers were already found. "
        "Prefer them as sources when they fit:\n" + lines
    )


def research_background(request, progress_callback, papers):
    """Research the web and return a report made from verified findings."""
    research_agent(
        request,
        max_steps=100,
        progress_callback=progress_callback,
        papers=papers
    )

    verified_notes = (
        get_verified_research_notes()
    )

    if not verified_notes:
        print(
            "\nNo verified research findings "
            "were collected."
        )
        raise NoFindingsError("No verified research findings were collected.")

    print(
        "\nVerified findings:",
        len(verified_notes)
    )

    return generate_report(
        user_request=request,
        verified_notes=verified_notes
    )


def run_agent(request, progress_callback=None):
    research_notes.set([])

    def emit(event):
        if progress_callback:
            progress_callback(event)

    # 1. Research gaps, surveys and latest papers
    try:
        literature, papers = research_literature(request, emit)
    except PaperSearchError:
        logger.exception("paper_search_failed")
        literature, papers = "", []

    if not literature:
        emit({"type": "papers", "message": "No research papers found"})

    # 2. Background from the web
    try:
        background = research_background(request, progress_callback, papers)
    except (SearchError, NoFindingsError):
        # The papers are still useful without the background
        if not literature:
            raise

        logger.exception("background_failed")
        background = (
            "The web research did not finish, "
            "so this report has only the research papers."
        )

    report = "\n\n".join([
        literature or (
            "*No research papers were found for this topic. "
            "Try a shorter or more common name for it.*"
        ),
        "# Background",
        background
    ])

    print("\n")
    print("=" * 60)
    print("FINAL RESEARCH REPORT")
    print("=" * 60)
    print("\n")

    print(report)
    return report
