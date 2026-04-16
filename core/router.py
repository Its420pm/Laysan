from skills import desktop, music, locationinfo, web_search, game_mode, alarm, screen_control


def truncate_response(response: str, max_words: int = 6) -> str:
    """Trim all skill responses to max words"""
    if isinstance(response, dict):
        return response
    
    response = str(response).strip()
    words = response.split()
    
    if len(words) <= max_words:
        return response
    
    truncated = " ".join(words[:max_words])
    # Clean up trailing punctuation
    truncated = truncated.rstrip(".,;:!?")
    
    # Add period if response doesn't end with punctuation
    if not truncated[-1] in ".!?,":
        truncated += "."
    
    return truncated


def execute_action(action: dict):
    t = action.get("type")

    try:
        result = None
        
        if t == "desktop":
            result = desktop.handle(action)

        elif t == "music":
            result = music.handle(action)

        elif t == "location" or t == "locationinfo":
            result = locationinfo.handle(action)

        elif t == "web_search":
            result = web_search.handle(action)

        elif t == "game_mode":
            result = game_mode.handle(action)

        elif t == "alarm":
            result = alarm.handle(action)

        elif t == "screen_control":
            result = screen_control.handle(action)

        else:
            return {"status": "error", "message": "Unknown action"}

        # TRUNCATE all responses to 6 words max
        if result:
            result = truncate_response(result)
        
        return result

    except Exception as e:
        return f"Error: {str(e)}"