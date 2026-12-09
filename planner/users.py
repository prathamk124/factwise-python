from user_base import UserBase

class UserImplementation(UserBase):
    pass

import uuid
from datetime import datetime, timezone

from user_base import UserBase

from .storage import (
    load_data,
    save_data,
    parse_request,
    to_json
)


class UserImplementation(UserBase):

    # 1. CREATE USER
    def create_user(self, request: str) -> str:

        data = parse_request(request)

        name = data.get("name")
        display_name = data.get("display_name")

        # Validate required fields
        if not isinstance(name, str) or not name.strip():
            raise ValueError("User name is required")

        if not isinstance(display_name, str) or not display_name.strip():
            raise ValueError("Display name is required")

        name = name.strip()
        display_name = display_name.strip()

        # Validate lengths
        if len(name) > 64:
            raise ValueError("User name cannot exceed 64 characters")

        if len(display_name) > 64:
            raise ValueError("Display name cannot exceed 64 characters")

        users = load_data("users.json")

        # Check unique username (case-insensitive)
        for user in users:
            if user["name"].casefold() == name.casefold():
                raise ValueError("User name already exists")

        # Create user
        user = {
            "id": str(uuid.uuid4()),
            "name": name,
            "display_name": display_name,
            "creation_time": datetime.now(timezone.utc).isoformat()
        }

        users.append(user)

        save_data("users.json", users)

        return to_json({"id": user["id"]})


    # 2. LIST USERS
    def list_users(self) -> str:

        users = load_data("users.json")

        result = []

        for user in users:
            result.append({
                "name": user["name"],
                "display_name": user.get("display_name", user.get("name", "")),
                "creation_time": user["creation_time"]
            })

        return to_json(result)


    # 3. DESCRIBE USER
    def describe_user(self, request: str) -> str:

        data = parse_request(request)

        user_id = data.get("id")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("User ID is required")

        users = load_data("users.json")

        for user in users:
            if user["id"] == user_id:

                return to_json({
                    "name": user["name"],
                    "description": user["display_name"],
                    "creation_time": user["creation_time"]
                })

        raise ValueError("User not found")


    # 4. UPDATE USER
    def update_user(self, request: str) -> str:

        data = parse_request(request)

        user_id = data.get("id")
        updated_data = data.get("user")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("User ID is required")

        if not isinstance(updated_data, dict):
            raise ValueError("User details are required")

        users = load_data("users.json")

        for user in users:

            if user["id"] == user_id:

                # Username cannot be changed
                if (
                    "name" in updated_data
                    and updated_data["name"] != user["name"]
                ):
                    raise ValueError("Username cannot be updated")

                if "display_name" in updated_data:

                    display_name = updated_data["display_name"]

                    if (
                        not isinstance(display_name, str)
                        or not display_name.strip()
                    ):
                        raise ValueError("Invalid display name")

                    display_name = display_name.strip()

                    if len(display_name) > 128:
                        raise ValueError(
                            "Display name cannot exceed 128 characters"
                        )

                    user["display_name"] = display_name

                save_data("users.json", users)

                return to_json({})

        raise ValueError("User not found")


    # 5. GET USER TEAMS
    def get_user_teams(self, request: str) -> str:

        data = parse_request(request)

        user_id = data.get("id")

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("User ID is required")

        users = load_data("users.json")

        # Verify user exists
        if not any(user["id"] == user_id for user in users):
            raise ValueError("User not found")

        teams = load_data("teams.json")

        result = []

        for team in teams:

            if user_id in team.get("users", []):

                result.append({
                    "name": team["name"],
                    "description": team["description"],
                    "creation_time": team["creation_time"]
                })

        return to_json(result)

