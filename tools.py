"""The agent's one tool: create a support ticket.

Gemini reads the function name, the docstring, and the parameter names to decide
when and how to call this. Keep the docstring clear - it is the tool's manual.
"""

import json
import os
from datetime import datetime
from pathlib import Path

# Where tickets are stored. Override with the TICKETS_FILE env var so a Docker
# volume can keep them outside the container. Defaults to next to this file.
TICKETS_FILE = Path(os.environ.get("TICKETS_FILE", Path(__file__).parent / "tickets.json"))
VALID_PRIORITIES = ("low", "medium", "high")
VALID_CATEGORIES = ("database", "network", "login", "application", "other")


def list_tickets():
    """Read every saved ticket, newest last. Empty list if none exist yet."""
    if TICKETS_FILE.exists():
        return json.loads(TICKETS_FILE.read_text(encoding="utf-8"))
    return []


# Kept as an alias so older code/imports keep working.
_load_tickets = list_tickets


def create_ticket(
    title: str,
    description: str,
    priority: str = "medium",
    category: str = "other",
) -> dict:
    """Create a support ticket for a problem the user reported.

    Args:
        title: A short summary of the problem, e.g. "Database connection error".
        description: The full details of the problem in the user's words.
        priority: How urgent the issue is. One of "low", "medium", or "high".
        category: Pick exactly one category based on the user's message:
            "database" for database connections, queries, or storage;
            "network" for connectivity, DNS, Wi-Fi, or VPN;
            "login" for authentication, passwords, or account access;
            "application" for software bugs, crashes, or app behavior;
            "other" when none of these categories fit.

    Returns:
        The saved ticket as a dictionary, including its new id.
    """
    priority = priority.lower()
    if priority not in VALID_PRIORITIES:
        priority = "medium"

    category = category.lower()
    if category not in VALID_CATEGORIES:
        category = "other"

    tickets = list_tickets()
    ticket = {
        "id": len(tickets) + 1,
        "title": title,
        "description": description,
        "priority": priority,
        "category": category,
        "status": "open",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    tickets.append(ticket)
    TICKETS_FILE.parent.mkdir(parents=True, exist_ok=True)
    TICKETS_FILE.write_text(json.dumps(tickets, indent=2), encoding="utf-8")
    return ticket
