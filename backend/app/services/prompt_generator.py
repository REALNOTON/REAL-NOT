def generate_prompt(match: dict, language: str = "en") -> str:
    if language == "de":
        return (
            f"Erstelle eine generische taktische Infografik fuer einen Multiplayer-Lobby-Report. "
            f"Titel: REAL/NOT - Know your lobby. Map: {match['map_name']}, Mode: {match['game_mode']}, "
            f"Region: {match['region']}. Zeige {match['estimated_confirmed_humans']} confirmed humans, "
            f"{match['estimated_probable_humans']} probable humans, {match['estimated_unknown']} unknown slots und "
            f"{match['estimated_suspected_bots']} suspected bot-like slots. Keine offiziellen Logos oder Spielassets."
        )
    return (
        f"Create a generic tactical infographic for a multiplayer lobby report. "
        f"Title: REAL/NOT - Know your lobby. Map: {match['map_name']}, Mode: {match['game_mode']}, "
        f"Region: {match['region']}. Show {match['estimated_confirmed_humans']} confirmed humans, "
        f"{match['estimated_probable_humans']} probable humans, {match['estimated_unknown']} unknown slots, and "
        f"{match['estimated_suspected_bots']} suspected bot-like slots. Do not use official logos or protected game assets."
    )
