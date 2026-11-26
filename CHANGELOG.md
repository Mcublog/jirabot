# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.4.0] - 2026-11-26

### Added

- `JIRA_BOT_TIMEZONE` environment variable to configure the timezone used to
  build the worklog reporting window (defaults to `Europe/Moscow`).

### Fixed

- `/status` reported inflated weekly totals: worklogs are now matched by the
  date the work was performed (`started`) instead of the date the entry was
  created (`created`), so entries logged retroactively for an earlier day are
  no longer counted in the current week.
- `/status` filtered worklogs by their editor (`updateAuthor`) instead of their
  author, which could include other people's entries and exclude the user's own
  entries edited by someone else.
- The reporting window is now exactly 7 calendar days including today in a
  single timezone; previously it covered 8 calendar dates and mixed UTC with
  each worklog's own offset.
- Issue lookup and time summation now use the same period, so issues without
  hours inside the window are no longer listed in the summary.

## [0.3.4]

- Previous releases are not documented.
