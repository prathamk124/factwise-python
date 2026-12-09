
import uuid
from datetime import datetime, timezone

from team_base import TeamBase
from .storage import load_data, save_data, parse_request, to_json


class TeamImplementation(TeamBase):

    def create_team(self, request: str) -> str:
        data = parse_request(request)

        name = data.get("name")
        description = data.get("description")
        admin_id = data.get("admin")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Team name is required")

        if not isinstance(description, str):
            raise ValueError("Team description is required")

        if not isinstance(admin_id, str) or not admin_id.strip():
            raise ValueError("Admin user ID is required")

        name = name.strip()
        description = description.strip()

        if len(name) > 64:
            raise ValueError("Team name cannot exceed 64 characters")

        if len(description) > 128:
            raise ValueError("Description cannot exceed 128 characters")

        users = load_data("users.json")

        if not any(user["id"] == admin_id for user in users):
            raise ValueError("Admin user not found")

        teams = load_data("teams.json")

        for team in teams:
            if team["name"].casefold() == name.casefold():
                raise ValueError("Team name already exists")

        team = {
            "id": str(uuid.uuid4()),
            "name": name,
            "description": description,
            "admin": admin_id,
            "users": [admin_id],
            "creation_time": datetime.now(timezone.utc).isoformat()
        }

        teams.append(team)
        save_data("teams.json", teams)

        return to_json({"id": team["id"]})

    def list_teams(self) -> str:
        teams = load_data("teams.json")

        result = []

        for team in teams:
            result.append({
                "name": team["name"],
                "description": team["description"],
                "creation_time": team["creation_time"],
                "admin": team["admin"]
            })

        return to_json(result)

    def describe_team(self, request: str) -> str:
        data = parse_request(request)
        team_id = data.get("id")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        teams = load_data("teams.json")

        for team in teams:
            if team["id"] == team_id:
                return to_json({
                    "name": team["name"],
                    "description": team["description"],
                    "creation_time": team["creation_time"],
                    "admin": team["admin"]
                })

        raise ValueError("Team not found")

    def update_team(self, request: str) -> str:
        data = parse_request(request)

        team_id = data.get("id")
        updated_data = data.get("team")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        if not isinstance(updated_data, dict):
            raise ValueError("Team details are required")

        teams = load_data("teams.json")
        users = load_data("users.json")

        for team in teams:
            if team["id"] == team_id:

                if "name" in updated_data:
                    name = updated_data["name"]

                    if not isinstance(name, str) or not name.strip():
                        raise ValueError("Invalid team name")

                    name = name.strip()

                    if len(name) > 64:
                        raise ValueError("Team name cannot exceed 64 characters")

                    for other_team in teams:
                        if (
                            other_team["id"] != team_id
                            and other_team["name"].casefold() == name.casefold()
                        ):
                            raise ValueError("Team name already exists")

                    team["name"] = name

                if "description" in updated_data:
                    description = updated_data["description"]

                    if not isinstance(description, str):
                        raise ValueError("Invalid team description")

                    description = description.strip()

                    if len(description) > 128:
                        raise ValueError("Description cannot exceed 128 characters")

                    team["description"] = description

                if "admin" in updated_data:
                    admin_id = updated_data["admin"]

                    if not isinstance(admin_id, str) or not admin_id.strip():
                        raise ValueError("Invalid admin user ID")

                    if not any(user["id"] == admin_id for user in users):
                        raise ValueError("Admin user not found")

                    team["admin"] = admin_id

                    if admin_id not in team["users"]:
                        team["users"].append(admin_id)

                save_data("teams.json", teams)
                return to_json({})

        raise ValueError("Team not found")

    def add_users_to_team(self, request: str):
        data = parse_request(request)

        team_id = data.get("id")
        user_ids = data.get("users")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        if not isinstance(user_ids, list):
            raise ValueError("Users must be provided as a list")

        if len(user_ids) > 50:
            raise ValueError("Cannot add more than 50 users at once")

        if not all(isinstance(uid, str) and uid.strip() for uid in user_ids):
            raise ValueError("Invalid user ID in list")

        teams = load_data("teams.json")
        users = load_data("users.json")

        existing_user_ids = {user["id"] for user in users}

        for user_id in user_ids:
            if user_id not in existing_user_ids:
                raise ValueError(f"User not found: {user_id}")

        for team in teams:
            if team["id"] == team_id:
                for user_id in user_ids:
                    if user_id not in team["users"]:
                        team["users"].append(user_id)

                save_data("teams.json", teams)
                return to_json({})

        raise ValueError("Team not found")

    def remove_users_from_team(self, request: str):
        data = parse_request(request)

        team_id = data.get("id")
        user_ids = data.get("users")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        if not isinstance(user_ids, list):
            raise ValueError("Users must be provided as a list")

        if len(user_ids) > 50:
            raise ValueError("Cannot remove more than 50 users at once")

        if not all(isinstance(uid, str) and uid.strip() for uid in user_ids):
            raise ValueError("Invalid user ID in list")

        teams = load_data("teams.json")

        for team in teams:
            if team["id"] == team_id:
                team["users"] = [
                    uid for uid in team["users"]
                    if uid not in user_ids
                ]

                save_data("teams.json", teams)
                return to_json({})

        raise ValueError("Team not found")

    def list_team_users(self, request: str):
        data = parse_request(request)
        team_id = data.get("id")

        if not isinstance(team_id, str) or not team_id.strip():
            raise ValueError("Team ID is required")

        teams = load_data("teams.json")
        users = load_data("users.json")

        for team in teams:
            if team["id"] == team_id:
                result = []

                for user in users:
                    if user["id"] in team["users"]:
                        result.append({
                            "id": user["id"],
                            "name": user["name"],
                            "display_name": user.get(
                                "display_name", user["name"]
                            )
                        })

                return to_json(result)

        raise ValueError("Team not found")
