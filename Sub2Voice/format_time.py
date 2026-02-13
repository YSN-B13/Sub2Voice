def format_time_filter(seconds):
    if isinstance(seconds, str):
        return seconds
    
    try:
        seconds = float(seconds)
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    except (ValueError, TypeError):
        return str(seconds)
