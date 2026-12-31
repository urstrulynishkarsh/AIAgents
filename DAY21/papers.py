"""Finds real research papers on arXiv and OpenAlex. Both are free."""

import logging
import os
import re
import threading
import time
from datetime import date, timedelta
from xml.etree import ElementTree

import requests
from bs4 import BeautifulSoup

from tools import download_page

logger = logging.getLogger("ai-agent")

ATOM = "{http://www.w3.org/2005/Atom}"

SURVEY_WORDS = re.compile(
    r"\b(survey|review|overview|state[- ]of[- ]the[- ]art|roadmap)\b", re.I
)

# Headings under which authors write what is still unsolved
OPEN_PROBLEM_WORDS = re.compile(
    r"limitation|future|open (problem|question|issue|challenge)|challenge"
    r"|research gap|research direction|outlook",
    re.I
)

# arXiv allows one request every 3 seconds
arxiv_lock = threading.Lock()


class PaperSearchError(Exception):
    """Neither arXiv nor OpenAlex answered."""


def clean_text(text):
    """Remove HTML tags and extra spaces."""
    text = BeautifulSoup(text or "", "html.parser").get_text(" ")
    return " ".join(text.split())


def days_ago(days):
    return (date.today() - timedelta(days=days)).isoformat()


def is_survey(paper):
    return paper["type"] == "review" or bool(SURVEY_WORDS.search(paper["title"]))


# --------------------------------
# arXiv
# --------------------------------

def search_arxiv(query, surveys=False, limit=15):
    """Surveys come by relevance. Other papers come newest first."""
    words = re.findall(r"\w+", query)
    search = " AND ".join(f"abs:{word}" for word in words)

    if surveys:
        search += " AND (ti:survey OR ti:review)"

    with arxiv_lock:
        try:
            response = requests.get(
                "https://export.arxiv.org/api/query",
                params={
                    "search_query": search,
                    "sortBy": "relevance" if surveys else "submittedDate",
                    "sortOrder": "descending",
                    "max_results": limit
                },
                timeout=30
            )
        finally:
            time.sleep(3)

    response.raise_for_status()

    papers = []

    for entry in ElementTree.fromstring(response.content).findall(f"{ATOM}entry"):
        page = entry.findtext(f"{ATOM}id", "")
        arxiv_id = re.sub(r"v\d+$", "", page.split("/abs/")[-1])
        authors = [
            author.findtext(f"{ATOM}name", "")
            for author in entry.findall(f"{ATOM}author")
        ]

        papers.append({
            "title": clean_text(entry.findtext(f"{ATOM}title")),
            "authors": authors,
            "date": entry.findtext(f"{ATOM}published", "")[:10],
            "url": f"https://arxiv.org/abs/{arxiv_id}",
            "abstract": clean_text(entry.findtext(f"{ATOM}summary")),
            "citations": None,
            "type": "preprint",
            "arxiv_id": arxiv_id
        })

    return papers


# --------------------------------
# OpenAlex
# --------------------------------

def read_abstract(index):
    """OpenAlex stores an abstract as {word: [positions]}. Put it back in order."""
    words = [
        (position, word)
        for word, positions in (index or {}).items()
        for position in positions
    ]
    return clean_text(" ".join(word for _, word in sorted(words)))


def search_openalex(query, surveys=False, limit=15):
    """Search journals and conferences of every subject."""
    words = " ".join(re.findall(r"\w+", query))
    kind = "review" if surveys else "article|preprint"
    oldest = days_ago(4 * 365 if surveys else 365)

    params = {
        "filter": (
            f"title_and_abstract.search:{words},type:{kind},"
            f"from_publication_date:{oldest},"
            f"to_publication_date:{date.today().isoformat()}"
        ),
        "sort": "relevance_score:desc",
        "per_page": limit,
        "select": (
            "title,publication_date,cited_by_count,type,doi,"
            "primary_location,authorships,abstract_inverted_index"
        )
    }

    # Works without a key, but a free key from openalex.org gives more searches per day
    api_key = os.getenv("OPENALEX_API_KEY", "").strip()

    if api_key:
        params["api_key"] = api_key

    response = requests.get(
        "https://api.openalex.org/works", params=params, timeout=30
    )

    # Do not use raise_for_status(): its message has the URL, and the URL has the key
    if response.status_code != 200:
        raise PaperSearchError(f"OpenAlex error {response.status_code}")

    papers = []

    for work in response.json()["results"]:
        location = work.get("primary_location") or {}
        url = work.get("doi") or location.get("landing_page_url") or ""

        if not work.get("title") or not url.startswith(("http://", "https://")):
            continue

        arxiv = re.search(
            r"arxiv(?:\.org/abs/|\.)(\d{4}\.\d{4,5})",
            f"{url} {location.get('landing_page_url')}",
            re.I
        )

        papers.append({
            "title": clean_text(work["title"]),
            "authors": [
                person["author"]["display_name"]
                for person in work.get("authorships", [])
            ],
            "date": work["publication_date"],
            "url": url,
            "abstract": read_abstract(work.get("abstract_inverted_index")),
            "citations": work["cited_by_count"],
            "type": work["type"],
            "arxiv_id": arxiv.group(1) if arxiv else None
        })

    return papers


# --------------------------------
# Both together
# --------------------------------

def remove_duplicates(papers):
    """The same paper can come from both sites. Keep one, with its citations."""
    unique = {}

    for paper in papers:
        key = re.sub(r"\W+", "", paper["title"].lower())
        first = unique.setdefault(key, paper)

        for field in ("citations", "arxiv_id"):
            if first[field] is None:
                first[field] = paper[field]

    return list(unique.values())


def search_papers(query, surveys=False, limit=15):
    """Search both sites. If one of them fails, use the other."""
    papers = []
    failed = 0

    for search in (search_openalex, search_arxiv):
        try:
            papers += search(query, surveys, limit)
        except (requests.RequestException, PaperSearchError,
                ElementTree.ParseError) as error:
            failed += 1
            logger.warning(
                "%s failed: %s", search.__name__, type(error).__name__
            )

    if failed == 2:
        raise PaperSearchError("arXiv and OpenAlex are not answering")

    return remove_duplicates(papers)


def read_open_problems(paper, max_length=8000):
    """Return the limitations and future work sections, or "" if not readable."""
    url = paper["url"]

    if paper["arxiv_id"]:
        url = f"https://arxiv.org/html/{paper['arxiv_id']}"

    try:
        response = download_page(url)
        response.raise_for_status()
    except (requests.RequestException, ValueError, OSError):
        return ""

    if "html" not in response.headers.get("content-type", ""):
        return ""

    soup = BeautifulSoup(response.content, "html.parser")

    for element in soup(["script", "style", "noscript", "nav", "math"]):
        element.decompose()

    sections = []
    done = set()
    headings = ["h2", "h3", "h4", "h5"]

    for heading in soup.find_all(headings):
        if id(heading) in done or not OPEN_PROBLEM_WORDS.search(heading.get_text()):
            continue

        parts = [heading.get_text(" ", strip=True)]

        # Take the text up to the next heading of the same or a higher level
        for element in heading.find_all_next([*headings, "p", "li"]):
            if element.name in headings:
                if element.name <= heading.name:
                    break
                done.add(id(element))
            elif element.find_parent("li"):
                continue  # its text is already in the list item

            parts.append(element.get_text(" ", strip=True))

        # A heading alone, such as a link in a menu, is not a section
        if len(parts) > 1:
            sections.append(" ".join(" ".join(parts).split()))

    return "\n\n".join(sections)[:max_length]
