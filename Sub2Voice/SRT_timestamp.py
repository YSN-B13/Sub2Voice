def parse_srt_timestamp(timestamp_str):
    try:
        time_part, ms_part = timestamp_str.split(',')
        
        hours, minutes, seconds = map(int, time_part.split(':'))
        milliseconds = int(ms_part)
        total_seconds = hours * 3600 + minutes * 60 + seconds + milliseconds / 1000
        
        return total_seconds
    
    except:
        return 0
