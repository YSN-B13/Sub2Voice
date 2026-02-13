from flask import Flask, render_template, request, redirect, url_for, session
from Sub2Voice.format_time import format_time_filter
from Sub2Voice.Subtitle import get_subtitle
from Sub2Voice.Translate import subtitle_to_arabic
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY")

app.jinja_env.filters['format_time'] = format_time_filter

@app.route('/')
def homepage():
    return render_template("homepage.html", 
                            title="Sub2Voice - Home",
                            css_file="homepage")

@app.route('/get-started', methods=['POST', 'GET'])
def get_started():
    if request.method == 'POST':
        video_url = request.form.get('videoUrl').strip()
        
        if not video_url:
            return render_template(
                "get_started.html",
                title="Sub2Voice - Get Started",
                error="Please enter a video URL",
                css_file="get_started"
            )
        
        if not video_url.startswith(('http://', 'https://')):
            return render_template(
                "get_started.html",
                title="Sub2Voice - Get Started",
                error="Please enter a valid URL starting with http:// or https://",
                css_file="get_started"
            )
        
        return redirect(url_for('show_sub', video_url=video_url))
    
    return render_template("get_started.html", 
                                title="Sub2Voice - Get Started",
                                css_file="get_started")

@app.route('/show-sub')
def show_sub():
    video_url = request.args.get('video_url')
    session['video_url'] = video_url
    
    try:
        subtitle_result = get_subtitle(video_url, lang='en')
        
        if not subtitle_result.get('success'):
            error_msg = subtitle_result.get('error', 'Unknown error occurred')
            return render_template(
                "show_sub.html",
                subtitles=None,
                video_url=video_url,
                error=error_msg,
                title="Sub2Voice - Error",
                css_file="show_sub"
            )
        
        session['subtitle_data'] = {
        'title': subtitle_result.get('title'),
        'type': subtitle_result.get('type'),
        'content': subtitle_result.get('content')
        }
        
        return render_template(
            "show_sub.html",
            subtitles=subtitle_result,
            video_url=video_url,
            error=None,
            title=f"Sub2Voice - {subtitle_result.get('title', 'Video')}",
            css_file="show_sub"
        )
    
    except Exception as e:
        print(f"Exception in show_sub for URL {video_url}: {str(e)}")
        return render_template(
            "show_sub.html",
            subtitles=None,
            video_url=video_url,
            error="Processing error",
            title="Sub2Voice - Error",
            css_file="show_sub"
        )

@app.route('/translate-sub-ar', methods=['POST'])
def translate_sub():
    subtitle_data = session.get('subtitle_data')
    
    if not subtitle_data:
            return render_template("show_sub_ar.html",
                                    subtitles_to_arabic=None,
                                    subtitles=None,
                                    error="Could not get data",
                                    title="Sub2Voice - Error",
                                    css_file="show_sub_ar")
    
    try:
        subtitles_to_arabic = subtitle_to_arabic(subtitle_data)
        
        if subtitles_to_arabic.get('translation_status') == 'failed':
            error_msg = subtitles_to_arabic.get('translation_error', 'Translation failed')
            return render_template(
                "show_sub_ar.html",
                subtitles_to_arabic=None,
                subtitles=subtitle_data,
                error=error_msg,
                title="Sub2Voice - Translation Error",
                css_file="show_sub_ar"
            )
        
        return render_template(
            "show_sub_ar.html",
            subtitles_to_arabic=subtitles_to_arabic,
            subtitles=subtitle_data,
            error=None,
            title=f"Sub2Voice - Arabic Translation",
            css_file="show_sub_ar")
        
    except Exception as e:
        return render_template(
            "show_sub_ar.html",
            subtitles_to_arabic=None,
            subtitles=subtitle_data,
            error="Translation processing error",
            title="Sub2Voice - Error",
            css_file="show_sub_ar"
        )

if __name__ == "__main__":
    app.run(debug=True, port=5001)
