import ipaddress
import os
import requests
import socket
from bs4 import BeautifulSoup
from contextvars import ContextVar
from urllib.parse import urljoin
from urllib3.util import parse_url
import json
from llm import chat, MODEL

class SearchError(Exception):
    """Search cannot work until the Tavily key or plan is fixed."""


def search_web(query, max_results=5):
    """
    Search the web using Tavily.

    Args:
        query: Search query.
        max_results: Maximum number of results.

    Returns:
        A list of search results.
    """
    api_key = os.getenv("TAVILY_API_KEY", "").strip()

    if not api_key:
        raise SearchError("TAVILY_API_KEY is empty. Set it in DAY21/.env")

    response = requests.post(
        "https://api.tavily.com/search",
        headers={
            "Authorization": f"Bearer {api_key}"
        },
        json={
            "query": query,
            "max_results": int(max_results)
        },
        timeout=20
    )

    # 401: wrong key, 432 and 433: no credits left
    if response.status_code in (401, 432, 433):
        raise SearchError(
            f"Tavily error {response.status_code}: {response.text}"
        )

    response.raise_for_status()

    return [
        {
            "title": result["title"],
            "url": result["url"],
            "snippet": result["content"]
        }
        for result in response.json()["results"]
    ]


def check_public_url(url):
    """Raise an error unless the URL points to a public website."""
    parsed = parse_url(url)

    if parsed.scheme not in ("http", "https") or not parsed.host:
        raise ValueError("Only http and https web pages can be read.")

    addresses = socket.getaddrinfo(
        parsed.host.strip("[]"),
        parsed.port or parsed.scheme,
        type=socket.SOCK_STREAM
    )

    for address in addresses:
        if not ipaddress.ip_address(address[4][0]).is_global:
            raise ValueError("This address is not a public website.")


def download_page(url, max_redirects=5):
    """Download a public page. Every redirect is checked too."""
    for _ in range(max_redirects + 1):
        check_public_url(url)

        response = requests.get(
            url,
            headers={
                "User-Agent": "Mozilla/5.0"
            },
            timeout=20,
            allow_redirects=False
        )

        if not response.is_redirect:
            return response

        url = urljoin(url, response.headers["location"])

    raise ValueError("The page redirects too many times.")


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

    response = download_page(url)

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



# Each research gets its own list, so two users never see each other's notes.
# run_agent() in agent.py starts the list with research_notes.set([])
research_notes=ContextVar("research_notes")

def add_research_note(source,finding,evidence):
    """Store an important research finding.
    Args:
        source:source URL or source name.
        finding:important research finding.
        evidence:Supporting evidence.
    Returns:
        confimation messages.
    """
    research_notes.get().append({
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


def get_research_notes():
    """Return all research notes collected so far"""
    notes=[]
    for note in research_notes.get():
        notes.append(note.copy())
    return notes



def mark_note_verified(source,finding):
    """Mark a matching research note as verified. """
    for note in research_notes.get():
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
    return [note.copy() for note in research_notes.get() if note['verified']]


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
                f"Source:\n{source}\n\n"
                f"Finding:\n{finding}\n\n"
                f"Evidence:\n{evidence}\n\n"
            )
        }
    ],
    response_format={"type":"json_object"}
    )
    result=json.loads(response.message.content)
    if result['supported']:
        mark_note_verified(source,finding)
    return result

    
        