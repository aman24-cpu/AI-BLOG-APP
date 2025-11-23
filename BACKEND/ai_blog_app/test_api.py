import assemblyai as aai
from openai import OpenAI


AAI_KEY = "108541d395694a3eb1fbdcb22634a25b" 


OPENAI_KEY = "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" 

print("--------------------------------------------------")
print("1. TESTING ASSEMBLYAI...")
aai.settings.api_key = AAI_KEY
transcriber = aai.Transcriber()

try:
    # We use a short audio file to test
    transcript = transcriber.transcribe("https://storage.googleapis.com/aai-web-samples/espn.m4a")
    
    if transcript.status == aai.TranscriptStatus.error:
        print(f"❌ AssemblyAI Failed! Error: {transcript.error}")
    else:
        print("✅ AssemblyAI Success!")
        print(f"   Text preview: {transcript.text[:50]}...")
except Exception as e:
    print(f"❌ AssemblyAI Crashed: {e}")

print("\n--------------------------------------------------")
print("2. TESTING OPENAI...")
client = OpenAI(api_key=OPENAI_KEY)

try:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Say hello!"}]
    )
    print("✅ OpenAI Success!")
    print(f"   Response: {response.choices[0].message.content}")
except Exception as e:
    print(f"❌ OpenAI Failed: {e}")
print("--------------------------------------------------")