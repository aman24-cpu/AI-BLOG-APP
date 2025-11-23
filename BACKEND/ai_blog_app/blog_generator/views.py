from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from .models import BlogPost
from .forms import CustomUserCreationForm

import json
import requests
import google.generativeai as genai
from youtube_transcript_api import YouTubeTranscriptApi

from youtube_transcript_api import YouTubeTranscriptApi


print("\n" + "="*60)
print("🔍 DEBUGGING YouTubeTranscriptApi")
print(f"Module: {YouTubeTranscriptApi.__module__}")
print(f"File location: {YouTubeTranscriptApi.__dict__.get('__file__', 'Unknown')}")
print(f"Available attributes: {[attr for attr in dir(YouTubeTranscriptApi) if not attr.startswith('_')]}")
print("="*60 + "\n")



GEMINI_API_KEY = "AIzaSyDDWZv-Ktk2NV3u2vsjavwBwvCicrZqQQk"
genai.configure(api_key=GEMINI_API_KEY)


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("/")
        return render(request, "login.html", {"form": form, "error_message": "Invalid login"})
    form = AuthenticationForm()
    return render(request, "login.html", {"form": form})

def signup_view(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("/")
        return render(request, "signup.html", {"form": form, "error_message": "Please correct the errors below."})
    form = CustomUserCreationForm()
    return render(request, "signup.html", {"form": form})

def logout_view(request):
    logout(request)
    return redirect("/")


def index(request):
    return render(request, "index.html")


def blog_list(request):
    blog_articles = BlogPost.objects.all().order_by("-created_at")
    return render(request, "all-blogs.html", {"blog_articles": blog_articles})

def blog_detail(request, pk):
    article = get_object_or_404(BlogPost, pk=pk)
    return render(request, "blogs-details.html", {"article": article})


def extract_video_id(url: str):
    """Extract video ID from common YouTube URL formats."""
    try:
        if "v=" in url:
            video_id = url.split("v=")[1].split("&")[0]
        elif "youtu.be" in url:
            video_id = url.split("/")[-1].split("?")[0]
        else:
            video_id = None
        return video_id
    except Exception:
        return None

def fetch_youtube_title(video_url: str):
    """Fetch video title using YouTube oEmbed API."""
    try:
        oembed_url = f"https://www.youtube.com/oembed?url={video_url}&format=json"
        response = requests.get(oembed_url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get("title")
    except Exception as e:
        print(f"❌ ERROR fetching title: {e}")
    return None

def get_youtube_transcript(video_id: str):
    try:
        api = YouTubeTranscriptApi()
        transcript_list = api.list(video_id)
        
        
        try:
            transcript = transcript_list.find_transcript(['en'])
        except:
            
            print("⚠️ No English transcript found. Trying other languages...")
            try:
                
                transcript = transcript_list.find_generated_transcript(['hi', 'es', 'fr', 'de', 'ja', 'pt', 'ar', 'ru', 'ko', 'zh'])
            except:
                transcript = transcript_list.find_manually_created_transcript(['hi', 'es', 'fr', 'de', 'ja', 'pt', 'ar', 'ru', 'ko', 'zh'])
        
        
        transcript_data = transcript.fetch()
        
        
        full_text = " ".join([snippet.text for snippet in transcript_data if snippet.text])
        
        print(f"✅ Transcript found in language: {transcript.language_code}")
        return full_text if full_text.strip() else None
        
    except Exception as e:
        print(f"❌ TRANSCRIPT ERROR: {e}")
        return None


def generate_blog_from_gemini(transcript_text: str):
    """Generate blog content using Gemini."""
    try:
        model = genai.GenerativeModel("gemini-2.5-flash")
        prompt = f"""
You are an expert blog writer.
The following text is a transcript from a YouTube video.
Regardless of the language of the transcript, WRITE THE BLOG POST IN ENGLISH.

Instructions:
1. Create a catchy, click-worthy Title.
2. Use proper headings (H2, H3) to structure the content.
3. Summarize the key points effectively.
4. Keep the tone engaging and informative.
5. Output in Markdown format.

Transcript Data:
{transcript_text}
"""
        response = model.generate_content(prompt)
        return getattr(response, "text", None)
    except Exception as e:
        print(f"❌ GEMINI ERROR: {e}")
        return None


@csrf_exempt
def generate_blog(request):
    print("✅ generate_blog view was called")

    if request.method == "GET":
        return JsonResponse({
            "message": "This endpoint is ready. Use POST with a YouTube link to generate a blog."
        })

    if request.method == "POST":
        print("✅ POST request received")
        try:
            data = json.loads(request.body)
        except Exception:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        yt_link = data.get("youtube_link")
        if not yt_link:
            return JsonResponse({"error": "Missing YouTube link"}, status=400)

        
        video_id = extract_video_id(yt_link)
        if not video_id:
            return JsonResponse({"error": "Invalid YouTube link"}, status=400)

        
        transcript_text = get_youtube_transcript(video_id)
        if not transcript_text:
            return JsonResponse({
                "error": "No transcript available for this video. It may not have captions or may be restricted."
            }, status=404)

        
        blog_content = generate_blog_from_gemini(transcript_text)
        if not blog_content:
            return JsonResponse({
                "error": "Gemini failed to generate content. Please try again later."
            }, status=500)

        
        title = fetch_youtube_title(yt_link) or "Untitled Video"

        
        new_blog_article = BlogPost.objects.create(
            user=request.user if request.user.is_authenticated else None,
            youtube_title=title,
            youtube_link=yt_link,
            generated_content=blog_content,
        )

        return JsonResponse({"blog": blog_content, "id": new_blog_article.pk})

    return JsonResponse({"error": "Method not allowed"}, status=405)
