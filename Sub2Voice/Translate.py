import google.generativeai as genai
from dotenv import load_dotenv
import re

load_dotenv()

def _sanitize_for_prompt(text):
    text = re.sub(r'<\|.*?\|>', '', text)
    text = re.sub(r'(\n\s*){3,}', '\n\n', text)
    return text.strip()

def _split_into_chunks(text_lines, max_chars = 3000):
    chunks = []
    current_chunk = []
    current_length = 0
    
    for line in text_lines:
        line_length = len(line) + 1
        
        if current_length + line_length > max_chars and current_chunk:
            chunks.append(current_chunk)
            current_chunk = [line]
            current_length = line_length
        
        else:
            current_chunk.append(line)
            current_length += line_length
    
    if current_chunk:
        chunks.append(current_chunk)
    
    return chunks

def subtitle_to_arabic(subtitle_data):
    if not subtitle_data['content']:
        return {**subtitle_data, 'translation_error': 'No content to translate'}
    
    arabic_subtitle = {
        'title': subtitle_data.get('title', 'Unknown'),
        'type': subtitle_data.get('type', 'unknown'),
        'original_language': 'en',
        'target_language': 'ar',
        'content': [],
        'translation_status': 'pending',
        'translation_error': None
    }
    
    try:
        text_lines = []
        
        for entry in subtitle_data['content']:
            if not isinstance(entry, dict) or 'text' not in entry:
                continue
            
            text_lines.append(_sanitize_for_prompt(entry['text']))
        
        chunks = _split_into_chunks(text_lines, max_chars=3000)
        translated_lines = []
        
        model = genai.GenerativeModel('gemini-3-flash-preview')
        
        for chunk_index, chunk in enumerate(chunks):
            chunk_text = '\n'.join([f"{i+1}. {line}" for i, line in enumerate(chunk)])
            
            prompt = f"""
                    You are a professional subtitle translator.
                    
                    TASK:
                    Translate each numbered line from English to Arabic.
                    
                    STRICT OUTPUT RULES:
                    - Output ONLY the translated numbered lines.
                    - Do NOT add explanations.
                    - Keep EXACT numbering format (1., 2., 3., etc).
                    - Keep the same number of lines.
                    - Preserve tags like [Music], (laughs), etc.
                    
                    INPUT:
                    {chunk_text}
                    
                    OUTPUT:
                    """
            
            generation_config = genai.GenerationConfig(
                temperature=0.3,  # Lower for more consistent translations
                max_output_tokens=4096,
            )
            
            response = model.generate_content(
                prompt,
                generation_config=generation_config
            )
            
            response_text = response.text.strip()
            
            pattern = r'^\s*\d+\.\s*(.+)$'
            chunk_translated = re.findall(pattern, response_text, re.MULTILINE)
            
            if len(chunk_translated) != len(chunk):
                chunk_translated = [line.strip() for line in response_text.split('\n') if line.strip()]
                chunk_translated = [re.sub(r'^\d+\.\s*', '', line) for line in chunk_translated]
            
            if len(chunk_translated) < len(chunk):
                while len(chunk_translated) < len(chunk):
                    chunk_translated.append(chunk[len(chunk_translated)])
            
            elif len(chunk_translated) > len(chunk):
                chunk_translated = chunk_translated[:len(chunk)]
            
            translated_lines.extend(chunk_translated)
        
        arabic_content = []
        
        for i, entry in enumerate(subtitle_data['content']):
            if not isinstance(entry, dict):
                continue
            
            arabic_entry = entry.copy()
            arabic_entry['text'] = translated_lines[i] if i < len(translated_lines) else entry.get('text', '')
            arabic_content.append(arabic_entry)
        
        arabic_subtitle['content'] = arabic_content
        arabic_subtitle['translation_status'] = 'completed'
        arabic_subtitle['total_segments'] = len(arabic_content)
    
    except Exception as e:
        error_msg = str(e)
        arabic_subtitle['translation_status'] = 'failed'
        arabic_subtitle['translation_error'] = error_msg
        
        arabic_subtitle['content'] = [
            {**entry, 'text': f"[Translation Failed] {entry.get('text', '')}"}
            for entry in subtitle_data['content']
            if isinstance(entry, dict)
        ]
    
    return arabic_subtitle
