from skills import desktop, music, location, web_search, game_mode, alarm


def execute_action(action: dict):
    if not action:
        return

    t = action.get("type")

    if t == "desktop":
        return desktop.handle(action)

    if t == "music":
        return music.handle(action)

    if t == "location":
        return location.handle(action)

    if t == "web_search":
        return web_search.handle(action)

    if t == "game_mode":
        return game_mode.handle(action)

    if t == "alarm":
        return alarm.handle(action)

    print("❌ Unknown action:", action)