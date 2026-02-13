import yt_dlp
import uuid
from pathlib import Path
from Sub2Voice.SRT_file import parse_srt_file

def get_subtitle(url: str, lang: str = 'en'):
    temp_dir = Path("temp_subtitles")
    temp_dir.mkdir(exist_ok=True)
    
    unique_id = str(uuid.uuid4())[:8]
    output_template = str(temp_dir / f"{unique_id}_%(id)s")
    
    result = {
        'success': False,
        'file': None,
        'title': None,
        'type': None,
        'content': None,
        'error': None
    }
    
    ydl_opts = {
        'skip_download': True,
        'writesubtitles': True,
        'writeautomaticsub': True,  # Enable both at once
        'subtitleslangs': [lang],
        'subtitlesformat': 'srt',
        'outtmpl': output_template,
        'quiet': True,
        'no_warnings': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(url, download=True)
            
            video_id = info_dict.get('id', 'unknown')
            video_title = info_dict.get('title', 'Unknown Video')
            result['title'] = video_title
            
            expected_manual = temp_dir / f"{unique_id}_{video_id}.{lang}.srt"
            expected_auto = temp_dir / f"{unique_id}_{video_id}.{lang}.orig.srt"  # yt-dlp naming for auto
            
            subtitle_file = None
            sub_type = None
            
            if expected_manual.exists():
                subtitle_file = expected_manual
                sub_type = 'manual'
            
            elif expected_auto.exists():
                subtitle_file = expected_auto
                sub_type = 'automatic'
            
            if subtitle_file and subtitle_file.exists():
                try:
                    parsed_content = parse_srt_file(str(subtitle_file))
                    result.update({
                        'success': True,
                        'file': str(subtitle_file),
                        'type': sub_type,
                        'content': parsed_content
                    })
                
                except Exception:
                    result['error'] = 'Failed to parse subtitle file'
            
            else:
                result['error'] = f'No {lang} subtitles available for this video'
    
    except yt_dlp.utils.DownloadError:
        result['error'] = 'Failed to access video. Check URL and availability. '
    
    except Exception:
        result['error'] = 'An unexpected error occurred'
    
    return result
