# Team Project Planner

## 1. Project Overview

A Django-based Team Project Planner that provides APIs to manage users, teams, project boards, and tasks.

The application accepts and returns JSON data. It uses local JSON file storage for application data and provides an API interface through Django.

## 2. Technology Stack

- Python 3.10
- Django 5.2.20
- JSON for local file persistence
- PowerShell for testing API endpoints

## 3. Project Structure

```text
factwise-python/
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── planner/
│   ├── migrations/
│   ├── __init__.py
│   ├── apps.py
│   ├── users.py
│   ├── teams.py
│   ├── boards.py
│   ├── storage.py
│   ├── views.py
│   ├── urls.py
│   ├── models.py
│   ├── admin.py
│   └── tests.py
│
├── db/                 # Created automatically at runtime
├── out/                # Exported board reports
├── user_base.py
├── team_base.py
├── project_board_base.py
├── ProblemStatement.md
├── manage.py
├── requirements.txt
└── README.md
```

## 4. Implementation and Design Choices

### Modular implementation

Concrete implementation classes extend the supplied base classes:

- `UserImplementation` – manages users.
- `TeamImplementation` – manages teams and team membership.
- `ProjectBoardImplementation` – manages boards and tasks.

The original base classes are kept unchanged.

### Local JSON persistence

Application data is stored in separate JSON files inside the `db/` directory:

- `users.json`
- `teams.json`
- `boards.json`
- `tasks.json`

A shared storage module handles reading and writing JSON data. File updates use a temporary file before replacing the original file.

### Django API layer

Django views receive JSON requests, invoke the corresponding implementation methods, and return JSON responses.

API URL format:

`POST /api/<resource>/<action>/`

Resources include `users`, `teams`, and `boards`.

### Board export

The export API generates a formatted text file containing board details, task descriptions, assigned users, and task statuses. Exported files are saved in the `out/` directory.

## 5. Assumptions

1. UUIDs are used as identifiers for newly created users, teams, boards, and tasks.
2. Team administrators are automatically included in team membership.
3. Board names are unique within a team, and task titles are unique within a board, using case-insensitive comparisons.
4. The supplied `add_task` method documentation does not include a `board_id`, although a task must belong to a board. Therefore, `board_id` is included in the implementation request.
5. A board can only be closed when all its tasks have the status `COMPLETE`.
6. The `list_boards` API returns only boards with `OPEN` status.

## 6. Running the Project

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Apply Django migrations:

```powershell
python manage.py migrate
```

Start the development server:

```powershell
python manage.py runserver
```

The application will be available at:

`http://127.0.0.1:8000/`

## 7. API Testing

The APIs accept POST requests with JSON request bodies.

Example – list users:

`POST /api/users/list/`

Request body:

```json
{}
```

Example – list boards for a team:

`POST /api/boards/list/`

Request body:

```json
{
  "id": "team_id"
}
```

## 8. Error Handling

The application validates JSON requests and checks required fields, input constraints, and entity existence. Invalid requests return an error response.

## 9. Submission Notes

- The project source code is maintained separately from the original base classes.
- Runtime JSON data is stored in the `db/` directory, which is created automatically when the application runs.
- Generated board reports are stored in the `out/` directory.
- Database files, virtual environments, Python cache files, and imported libraries are excluded from the submission.

## 10.Assumptions

1. UUIDs are used to identify teams, boards, and tasks.
2. A team administrator is automatically included as a team member.
3. Team names are unique across the application.
4. Board names are unique within a team, and task titles are unique within a board.
5. The `board_id` field is included in the `add_task` request because a task must belong to a specific board.
6. A board can only be closed when all its tasks are marked COMPLETE.
7. The board listing API returns only OPEN boards.

These assumptions were made to resolve details not explicitly specified in the assignment.