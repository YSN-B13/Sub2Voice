import os
import re
from Sub2Voice.SRT_timestamp import parse_srt_timestamp

def parse_srt_file(filepath):
    if not os.path.exists(filepath):
        return []
    
    subtitles = []
    
    try:
        with open(filepath, 'r', encoding='utf-8') as file:
            content = file.read()
        
        blocks = re.split(r'\n\s*\n', content.strip())
        
        for block in blocks:
            lines = block.strip().split('\n')
            
            if len(lines) >= 3:
                sequence = lines[0].strip()
                
                timestamp_line = lines[1].strip()
                
                text = '\n'.join(lines[2:]).strip()
                
                # Parse timestamp (format: 00:00:00,000 --> 00:00:05,000)
                if ' --> ' in timestamp_line:
                    start_str, end_str = timestamp_line.split(' --> ')
                    start_time = parse_srt_timestamp(start_str)
                    end_time = parse_srt_timestamp(end_str)
                    
                    subtitles.append({
                        'sequence': int(sequence) if sequence.isdigit() else len(subtitles) + 1,
                        'start': start_time,
                        'end': end_time,
                        'text': text
                    })
        
    except Exception as e:
        print(f"Error parsing SRT file: {e}")
        return []
    
    return subtitles
