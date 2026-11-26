"""
Worklog collection and filtering.

The reporting window is the last WEEK_DAYS calendar days including today in
WORKLOG_TIMEZONE. Worklogs are matched by the date the work was performed
(``started``) and by their author, so entries logged retroactively for an
earlier date do not inflate the current week's total.
"""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from jira import JIRA, Issue, Worklog

from jirabot.config import WORKLOG_TIMEZONE

WEEK_DAYS = 7

_STARTED_FORMATS = (
    '%Y-%m-%dT%H:%M:%S.%f%z',
    '%Y-%m-%dT%H:%M:%S%z',
    '%Y-%m-%dT%H:%M:%S.%f',
    '%Y-%m-%dT%H:%M:%S',
)


def timezone() -> ZoneInfo:
    return ZoneInfo(WORKLOG_TIMEZONE)


def week_bounds(now: datetime | None = None) -> tuple[date, date]:
    """Return the inclusive (first_day, last_day) of the reporting window."""
    tz = timezone()
    if now is None:
        today = datetime.now(tz).astimezone(tz).date()
    else:
        today = now.astimezone(tz).date()
    return today - timedelta(days=WEEK_DAYS - 1), today


def parse_started(value: str | None) -> datetime | None:
    """Parse a worklog ``started`` value, which may be naive or ISO-like."""
    if not value:
        return None

    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        parsed = None

    if parsed is None:
        for fmt in _STARTED_FORMATS:
            try:
                parsed = datetime.strptime(value, fmt)
                break
            except ValueError:
                continue

    if parsed is None:
        return None

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone())
    return parsed


def get_worklogs_by_issues(jira: JIRA, issues: list[Issue]) -> list[Worklog]:
    worklogs = []
    for i in issues:
        worklogs += jira.worklogs(issue=i.key)
    return worklogs


def by_week(worklogs: list[Worklog], account_id: str) -> list[Worklog]:
    worklogs_by_week: list[Worklog] = []
    first_day, last_day = week_bounds()
    tz = timezone()

    for w in worklogs:
        # The author logged the time; the editor is a different person.
        author = getattr(w, 'author', None)
        if author is None or author.accountId != account_id:
            continue

        started = parse_started(getattr(w, 'started', None))
        if started is None:
            continue

        if not first_day <= started.astimezone(tz).date() <= last_day:
            continue

        worklogs_by_week.append(w)

    return worklogs_by_week


def get_issues_by_user_and_week(jira: JIRA) -> list[Issue]:
    issues = []
    first_day, last_day = week_bounds()
    # WorkLogDate is matched against the date the work was performed, so it
    # uses the same window as by_week().
    DB_REQUEST = f'''WorkLogAuthor = currentUser() and
    WorkLogDate >= "{first_day.isoformat()}" and
    WorkLogDate <= "{last_day.isoformat()}" order by created desc'''
    for issue in jira.search_issues(DB_REQUEST, fields=None):
        issues.append(issue)
    return issues
