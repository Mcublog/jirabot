import os


def get_env_var(variable: str) -> str:
    if (var := os.environ.get(variable)) is None:
        return ""
    return var


JIRA_BOT_TELEGRAM_TOKEN = get_env_var('JIRA_BOT_TELEGRAM_TOKEN')
DB_FILENAME = "jirabot.db"

# Timezone used to build the "last week" worklog window. Must be the timezone
# the team logs time in, otherwise entries near midnight land in the
# neighbouring day.
WORKLOG_TIMEZONE = get_env_var('JIRA_BOT_TIMEZONE') or 'Europe/Moscow'
