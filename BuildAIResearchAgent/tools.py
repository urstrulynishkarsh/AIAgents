import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs
import json
from ollama import chat
MODEL='qwen3:4b'

def search_web(query, max_results=5):
    """
    Search the web using DuckDuckGo.

    Args:
        query: Search query.
        max_results: Maximum number of results.

    Returns:
        A list of search results.
    """
    max_results = int(max_results)
    response = requests.get(
        "https://html.duckduckgo.com/html/",
        params={"q": query},
        headers={
            "User-Agent": "Mozilla/5.0"
        },
        timeout=20
    )

    response.raise_for_status()

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    results = []

    for result in soup.select(
        ".result"
    )[:max_results]:

        title_element = result.select_one(
            ".result__title"
        )

        link_element = result.select_one(
            ".result__a"
        )

        snippet_element = result.select_one(
            ".result__snippet"
        )

        if not link_element:
            continue

        results.append({
            "title": (
                title_element.get_text(
                    " ",
                    strip=True
                )
                if title_element
                else ""
            ),
            "url": link_element.get(
                "href",
                ""
            ),
            "snippet": (
                snippet_element.get_text(
                    " ",
                    strip=True
                )
                if snippet_element
                else ""
            )
        })

    return results


def read_webpage(url):
    """
    Download a webpage and extract its text.

    Args:
        url: Webpage URL.

    Returns:
        Extracted webpage text.
    """


    if url.startswith("//"):
        url = "https:" + url

    # Extract the real URL from 
    #  DuckDuckGo redirect URL
    parsed_url = urlparse(url)

    if "duckduckgo.com" in parsed_url.netloc:
        params = parse_qs(parsed_url.query)

        if "uddg" in params:
            url = params["uddg"][0]
    response = requests.get(
        url,
        headers={
            "User-Agent": "Mozilla/5.0"
        },
        timeout=20
    )

    response.raise_for_status()

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    for element in soup(
        ["script", "style", "noscript"]
    ):
        element.decompose()

    text = soup.get_text(
        "\n",
        strip=True
    )

    return text[:12000]



research_notes=[]

def add_research_note(source,finding,evidence):
    """Store an important research finding.
    Args:
        source:source URL or source name.
        finding:important research finding.
        evidence:Supporting evidence.
    Returns:
        confimation messages.
    """
    research_notes.append({
        "source":source,
        "finding":finding,
        "evidence":evidence,
        "verified":False
    })
    return {
        "status":"stored",
        "verified":False,
        "finding":finding
    }


def get_research_note():
    """Return all research notes collected so far"""
    notes=[]
    for note in research_notes:
        notes.append(note.copy())
    return notes



def mark_note_verified(source,finding):
    """Mark a matching research note as verified. """
    for note in research_notes:
        if(note['source']==source and note['finding']==finding):
            note['verified']=True

            return {
                    "status":"verified",
                    "finding":finding
                }
    return {
                        "status":"not_found",
                        "finding":finding
            }

def get_verified_research_notes():
    """Return only verified research notes."""
    return [note.copy() for note in research_notes if note['verified']]


def verify_finding(source,finding,evidence):
    """check whether evidence supports a finding."""
    response = chat(model=MODEL,messages=[
        {
            "role":"system",
            "content":("You are an evidence verification assistant. "
                       "Determine whether  the supplied evidence supports the supplied finding."
                       "Return JSON with exactly two fields."
                       "supported and explanation."
                       "supported must be true or false.")
        },
        {
            "role":"user",
            "content":(
                f"Source:\n{source}\n\n",
                f"Finding:\n{finding}\n\n",
                f"Evidence:\n{evidence}\n\n"
            )
        }
    ],
    format="json"
    )
    result=json.loads(response.message.content)
    if result['supported']:
        mark_note_verified(source,finding)
    return result

    
        