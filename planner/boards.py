
import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from project_board_base import ProjectBoardBase
from .storage import load_data, save_data, parse_request, to_json


class ProjectBoardImplementation(ProjectBoardBase):

    def create_board(self, request: str) -> str:
        data = parse_request(request)

        name = data.get("name")
        description = data.get("description")
        team_id = data.get("team_id")
        creation_time = data.get("creation_time")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Board name is required")

        if not isinstance(description, str):
            raise ValueError("Board description is required")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        if not isinstance(creation_time, str) or not creation_time.strip():
            raise ValueError("Creation time is required")

        name = name.strip()
        description = description.strip()

        if len(name) > 64:
            raise ValueError("Board name cannot exceed 64 characters")

        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters")

        teams = load_data("teams.json")

        if not any(team["id"] == team_id for team in teams):
            raise ValueError("Team not found")

        boards = load_data("boards.json")

        for board in boards:
            if (
                board["team_id"] == team_id
                and board["name"].casefold() == name.casefold()
            ):
                raise ValueError("Board name already exists for this team")

        board = {
            "id": str(uuid.uuid4()),
            "name": name,
            "description": description,
            "team_id": team_id,
            "creation_time": creation_time,
            "status": "OPEN",
            "end_time": None
        }

        boards.append(board)
        save_data("boards.json", boards)

        return to_json({"id": board["id"]})

    def close_board(self, request: str) -> str:
        data = parse_request(request)
        board_id = data.get("id")

        if not isinstance(board_id, str) or not board_id.strip():
            raise ValueError("Board ID is required")

        boards = load_data("boards.json")
        tasks = load_data("tasks.json")

        for board in boards:
            if board["id"] == board_id:

                if board["status"] == "CLOSED":
                    raise ValueError("Board is already closed")

                board_tasks = [
                    task for task in tasks
                    if task["board_id"] == board_id
                ]

                if not all(
                    task["status"] == "COMPLETE"
                    for task in board_tasks
                ):
                    raise ValueError(
                        "Cannot close board until all tasks are COMPLETE"
                    )

                board["status"] = "CLOSED"
                board["end_time"] = datetime.now(
                    timezone.utc
                ).isoformat()

                save_data("boards.json", boards)
                return to_json({})

        raise ValueError("Board not found")

    def add_task(self, request: str) -> str:
        data = parse_request(request)

        title = data.get("title")
        description = data.get("description")
        user_id = data.get("user_id")
        board_id = data.get("board_id")
        creation_time = data.get("creation_time")

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Task title is required")

        if not isinstance(description, str):
            raise ValueError("Task description is required")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("User ID is required")

        if not isinstance(board_id, str) or not board_id.strip():
            raise ValueError("Board ID is required")

        if not isinstance(creation_time, str) or not creation_time.strip():
            raise ValueError("Creation time is required")

        title = title.strip()
        description = description.strip()

        if len(title) > 64:
            raise ValueError("Task title cannot exceed 64 characters")

        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters")

        boards = load_data("boards.json")
        users = load_data("users.json")
        tasks = load_data("tasks.json")

        board = next(
            (b for b in boards if b["id"] == board_id),
            None
        )

        if board is None:
            raise ValueError("Board not found")

        if board["status"] != "OPEN":
            raise ValueError("Cannot add task to a closed board")

        if not any(user["id"] == user_id for user in users):
            raise ValueError("User not found")

        for task in tasks:
            if (
                task["board_id"] == board_id
                and task["title"].casefold() == title.casefold()
            ):
                raise ValueError("Task title already exists in this board")

        task = {
            "id": str(uuid.uuid4()),
            "board_id": board_id,
            "title": title,
            "description": description,
            "user_id": user_id,
            "creation_time": creation_time,
            "status": "OPEN"
        }

        tasks.append(task)
        save_data("tasks.json", tasks)

        return to_json({"id": task["id"]})

    def update_task_status(self, request: str) -> str:
        data = parse_request(request)

        task_id = data.get("id")
        status = data.get("status")

        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("Task ID is required")

        allowed_statuses = ["OPEN", "IN_PROGRESS", "COMPLETE"]

        if status not in allowed_statuses:
            raise ValueError("Invalid task status")

        tasks = load_data("tasks.json")

        for task in tasks:
            if task["id"] == task_id:
                task["status"] = status
                save_data("tasks.json", tasks)
                return to_json({})

        raise ValueError("Task not found")

    def list_boards(self, request: str) -> str:
        data = parse_request(request)
        team_id = data.get("id")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        teams = load_data("teams.json")

        if not any(team["id"] == team_id for team in teams):
            raise ValueError("Team not found")

        boards = load_data("boards.json")

        result = []

        for board in boards:
            if (
                board["team_id"] == team_id
                and board["status"] == "OPEN"
            ):
                result.append({
                    "id": board["id"],
                    "name": board["name"]
                })

        return to_json(result)

    def export_board(self, request: str) -> str:
        data = parse_request(request)
        board_id = data.get("id")

        if not isinstance(board_id, str) or not board_id.strip():
            raise ValueError("Board ID is required")

        boards = load_data("boards.json")
        tasks = load_data("tasks.json")
        users = load_data("users.json")

        board = next(
            (b for b in boards if b["id"] == board_id),
            None
        )

        if board is None:
            raise ValueError("Board not found")

        board_tasks = [
            task for task in tasks
            if task["board_id"] == board_id
        ]

        user_lookup = {
            user["id"]: user.get("display_name", user["name"])
            for user in users
        }

        output_dir = Path(__file__).resolve().parent.parent / "out"
        output_dir.mkdir(parents=True, exist_ok=True)

        safe_name = re.sub(
            r"[^A-Za-z0-9_-]+", "_", board["name"]
        ).strip("_")

        filename = f"{safe_name}_{board_id[:8]}.txt"
        file_path = output_dir / filename

        lines = [
            "=" * 60,
            f"PROJECT BOARD: {board['name']}",
            "=" * 60,
            f"Description : {board['description']}",
            f"Status      : {board['status']}",
            f"Created     : {board['creation_time']}",
            f"Ended       : {board['end_time'] or 'Not closed'}",
            "",
            f"TOTAL TASKS: {len(board_tasks)}",
            "-" * 60
        ]

        if not board_tasks:
            lines.append("No tasks available.")
        else:
            for index, task in enumerate(board_tasks, start=1):
                assigned_user = user_lookup.get(
                    task["user_id"], "Unknown user"
                )

                lines.extend([
                    f"Task {index}: {task['title']}",
                    f"Description : {task['description']}",
                    f"Assigned to : {assigned_user}",
                    f"Status      : {task['status']}",
                    f"Created     : {task['creation_time']}",
                    "-" * 60
                ])

        file_path.write_text("\n".join(lines), encoding="utf-8")

        return to_json({"out_file": filename})
