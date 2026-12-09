
import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .users import UserImplementation
from .teams import TeamImplementation
from .boards import ProjectBoardImplementation


user_api = UserImplementation()
team_api = TeamImplementation()
board_api = ProjectBoardImplementation()


API_METHODS = {
    "users": {
        "create": user_api.create_user,
        "list": user_api.list_users,
        "describe": user_api.describe_user,
        "update": user_api.update_user,
        "get_teams": user_api.get_user_teams,
    },
    "teams": {
        "create": team_api.create_team,
        "list": team_api.list_teams,
        "describe": team_api.describe_team,
        "update": team_api.update_team,
        "add_users": team_api.add_users_to_team,
        "remove_users": team_api.remove_users_from_team,
        "list_users": team_api.list_team_users,
    },
    "boards": {
        "create": board_api.create_board,
        "close": board_api.close_board,
        "add_task": board_api.add_task,
        "update_task_status": board_api.update_task_status,
        "list": board_api.list_boards,
        "export": board_api.export_board,
    },
}


@csrf_exempt
@require_POST
def api_dispatch(request, resource, action):
    """
    Receives a JSON request and calls the corresponding API method.
    """

    if resource not in API_METHODS:
        return JsonResponse(
            {"error": "Unknown resource"},
            status=404
        )

    if action not in API_METHODS[resource]:
        return JsonResponse(
            {"error": "Unknown action"},
            status=404
        )

    try:
        request_data = request.body.decode("utf-8")

        method = API_METHODS[resource][action]

        if action == "list" and resource in ("users", "teams"):
            result = method()
        else:
            result = method(request_data)

        return JsonResponse(json.loads(result), safe=False)

    except (ValueError, json.JSONDecodeError) as error:
        return JsonResponse(
            {"error": str(error)},
            status=400
        )
    
    except Exception:
        return JsonResponse(
            {"error": "Internal server error"},
            status=500
        )
