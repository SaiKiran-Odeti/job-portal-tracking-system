# Job Portal & Application Tracking System

A console-based Python application that manages job postings, candidates and
job applications, and lets candidates apply for jobs and track application status.
Data is saved to JSON files, so it survives closing and restarting the program.

## Features
- **Jobs:** add, view, search (title / location / skill), update, close
- **Candidates:** register, view, search (name / skill), update profile
- **Applications:** apply, view all, view by candidate, update status, search (job / candidate / status)
- **Reports:** open jobs, closed jobs, applications per job, candidate application history, status summary

## How to run
Requires Python 3.8+ (no external libraries).

    python main.py

## Run the tests

    python -m unittest discover -s tests -v

## Project structure
    main.py              Console menus (user interface only)
    modules/
        models.py        Job, Candidate, Application classes
        services.py      Business rules, searching, reports
        storage.py       JSON file load/save
        validators.py    Regex checks and safe input prompts
    data/                jobs.json, candidates.json, applications.json
    tests/               Unit tests
    screenshots/         Screenshots of the running application

## Design
- **Entities:** Job, Candidate, Application (Application links Candidate -> Job).
- **IDs:** generated automatically (J001, C001, A001) and continue after restart.
- **Applications store only IDs.** Names and titles are looked up when displayed, so
  edits to a job or candidate are always reflected.
- **Inheritance is not used:** the three entities have no real "is-a" relationship.
- **Encapsulation:** job and application status use properties that reject invalid values.

## Business rules
- Job ID and candidate ID are unique.
- A candidate cannot apply for the same job twice.
- Closed jobs do not accept applications and cannot be edited.
- An application must reference an existing candidate and job.
- Candidate email and mobile must be unique.
- Minimum salary cannot exceed maximum salary.
- Application status uses fixed values with allowed transitions:

      Applied -> Shortlisted -> Interview Scheduled -> Selected
      Rejected is possible from any stage before Selected/Rejected (both are final)

## Validation
- Email: regex (`name@domain.tld`)
- Mobile: regex, 10 digits starting with 6-9
- Skills: comma-separated, each checked by regex (supports `c++`, `c#`, `node.js`)
- Numbers: must be whole numbers within range (no negatives)
- Empty input and invalid menu options are re-prompted instead of crashing

## Error handling
- Business-rule violations raise `PortalError` and are shown as readable messages.
- A missing data file starts empty; a corrupted file is backed up as `*.corrupt`.
- Files are written to a temporary file first, then swapped in, to avoid half-written data.

## Test checklist
| Category    | Cases covered |
|-------------|---------------|
| Valid       | Add job/candidate, apply, status updates, multiple records |
| Invalid     | Duplicate application, unknown IDs, bad email/mobile, empty input, bad status, bad menu choice |
| Boundary    | Empty/missing data file, no matching search results, job with zero applications |
| Persistence | Add data, restart, data still present, IDs continue |
