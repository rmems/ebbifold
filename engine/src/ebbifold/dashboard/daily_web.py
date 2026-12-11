"""Local paper-first practice forms backed by the same evidence store as the CLI."""

import secrets
from datetime import date
from urllib.parse import parse_qs, quote

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from ebbifold.review.daily_items import PAPER_PROMPT, PILOT, warmups
from ebbifold.review.daily_store import DailyStudy
from ebbifold.workspaces import ExerciseIndex

from .layout import esc, link, shell

router = APIRouter()
_TOKEN = secrets.token_urlsafe(32)


def form(action: str, contents: str, button: str) -> str:
    return (
        f'<form method="post" action="{esc(action)}"><input type="hidden" name="token" value="{_TOKEN}">'
        f'{contents}<button type="submit">{esc(button)}</button></form>'
    )


async def fields(request: Request) -> dict[str, str]:
    if (
        request.headers.get("content-type", "").split(";", 1)[0]
        != "application/x-www-form-urlencoded"
    ):
        raise HTTPException(415, "Submit the local study form.")
    values = parse_qs(
        (await request.body()).decode("utf-8"),
        max_num_fields=24,
        keep_blank_values=True,
    )
    data = {key: value[-1] for key, value in values.items()}
    if not secrets.compare_digest(data.get("token", "").encode(), _TOKEN.encode()):
        raise HTTPException(403, "Reload the local page before submitting.")
    return data


def text_input(name: str, label: str, *, long: bool = False) -> str:
    control = (
        f'<textarea name="{name}" required></textarea>'
        if long
        else f'<input name="{name}" required>'
    )
    return f"<label>{esc(label)}<br>{control}</label>"


def retests(status: dict) -> str:
    if status["state"] == "unreadable":
        return "<p>" + esc(status["message"]) + "</p>"
    if not status["retests"]:
        return "<p>Your first independent submission sets the three review dates.</p>"
    slots = []
    for slot in status["retests"]:
        attempts = ", ".join(_outcome(attempt) for attempt in slot["attempts"])
        action = ""
        if slot["status"] in {"due", "missed", "assisted"}:
            action = form(
                "/daily/check/open",
                f'<input type="hidden" name="day" value="{slot["day"]}">',
                f"Open day {slot['day']} check",
            )
        slots.append(
            f"<li>Day {slot['day']} · {slot['due_on']} · {esc(slot['status'])} {esc(attempts)} {action}</li>"
        )
    return "<ul>" + "".join(slots) + "</ul>"


def _outcome(attempt: dict) -> str:
    how = "independent" if attempt["independent"] else "assisted"
    result = "correct" if attempt["correct"] else "incorrect"
    return f"{attempt['answered_on']} ({attempt['timing']}, {how}, {result})"


def independent_start() -> str:
    return form("/daily/check/open", "", "Open or resume an unseen check")


@router.get("/daily/warmup", response_class=HTMLResponse)
def warmup() -> str:
    day = date.today()
    content = f'<input type="hidden" name="date" value="{day}">'
    for item in warmups(day):
        content += f"<h2>{esc(item.kind.title())}</h2><p>{esc(item.prompt)}</p>"
        content += text_input(item.kind, "Your answer") + text_input(
            item.kind + "_reason", "Your reasoning or prediction"
        )
    content += text_input(
        "help", "Actual help received. Enter none if you worked unaided."
    )
    return shell(
        "Calculator-free warm-up",
        "<h1>Calculator-free warm-up</h1>"
        + form("/daily/warmup", content, "Save predictions")
        + link(
            "Reveal checks for today's saved predictions",
            f"/daily/warmup/feedback?day={day}",
        ),
    )


@router.post("/daily/warmup", response_class=HTMLResponse)
async def save_warmup(request: Request) -> str:
    data = await fields(request)
    day = date.fromisoformat(data.get("date", ""))
    if day != date.today():
        raise ValueError("The day has changed. Open today's warm-up for fresh prompts.")
    responses = [
        (data.get(item.kind, ""), data.get(item.kind + "_reason", ""))
        for item in warmups(day)
    ]
    DailyStudy().save_warmup(day, responses, data.get("help", ""))
    return shell(
        "Predictions saved",
        "<h1>Predictions saved</h1>"
        + link("Reveal the checks", f"/daily/warmup/feedback?day={day}"),
    )


@router.get("/daily/warmup/feedback", response_class=HTMLResponse)
def warmup_feedback(day: date) -> str:
    rows = DailyStudy().warmup_feedback(day)
    items = [
        f"<li>{esc(row['kind'])} · {'correct' if row['correct'] else 'incorrect'} · "
        f"{esc(', '.join(map(str, row['check'])))}. {esc(row['next_action'])}</li>"
        for row in rows
    ]
    return shell(
        "Warm-up checks", "<h1>Warm-up checks</h1><ul>" + "".join(items) + "</ul>"
    )


@router.post("/daily/check/open", response_class=HTMLResponse)
async def open_check(request: Request) -> str:
    data = await fields(request)
    day = int(data["day"]) if data.get("day") else None
    exercise = data.get("exercise") or None
    if exercise and ExerciseIndex().by_id.get(exercise, {}).get("topic_id") != PILOT:
        raise ValueError("Choose an implementation of this competency.")
    item = DailyStudy().start(
        day=day, retry_of=data.get("retry") or None, exercise_id=exercise
    )
    content = text_input("answer", "Width, estimate and direction") + text_input(
        "explanation", "Explain your reasoning", long=True
    )
    content += text_input(
        "help", "Actual help received. Enter none if you worked unaided."
    )
    content += '<label>Roles an agent created or edited, if any (derivation, implementation, interpretation, teach_back)<br><input name="agent_roles"></label>'
    return shell(
        "Unseen check",
        "<h1>Unseen check</h1><p>"
        + esc(item["prompt"])
        + "</p>"
        + form(
            f"/daily/check/{item['item_id']}/submit",
            content,
            "Submit answer and reasoning",
        ),
    )


@router.post("/daily/check/{item_id}/submit")
async def submit_check(item_id: str, request: Request):
    data = await fields(request)
    roles = tuple(data.get("agent_roles", "").replace(",", " ").split())
    DailyStudy().submit(
        item_id,
        answer=data.get("answer", ""),
        explanation=data.get("explanation", ""),
        help_used=data.get("help", ""),
        agent_roles=roles,
    )
    return RedirectResponse(
        f"/daily/check/{quote(item_id, safe='')}/feedback", status_code=303
    )


@router.get("/daily/check/{item_id}/feedback", response_class=HTMLResponse)
def feedback(item_id: str, worked: bool = False) -> str:
    result = DailyStudy().feedback(item_id, worked=worked)
    body = f"<h1>Submitted check</h1><p>{esc(result['next_action'])}</p>"
    if worked:
        body += "<p>" + esc(result["check_values"]) + "</p><ul>"
        body += (
            "".join(
                f"<li>At {esc(r['sample'])}, height {esc(r['height'])}, area {esc(r['area'])}</li>"
                for r in result["rectangles"]
            )
            + "</ul>"
        )
    else:
        body += link(
            "Show the worked calculation",
            f"/daily/check/{quote(item_id, safe='')}/feedback?worked=true",
        )
    body += form(
        "/daily/check/open",
        f'<input type="hidden" name="retry" value="{esc(item_id)}">',
        "Start a separate assisted retry",
    )
    return shell("Submitted check", body)


def paper_prompt() -> str:
    return f"<h2>On paper</h2><p>{esc(PAPER_PROMPT)}</p>"
