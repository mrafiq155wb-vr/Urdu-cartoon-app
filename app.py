import os, json, re, subprocess
from flask import Flask, request, render_template_string, send_file

app = Flask(__name__)

PAGE = """
<!DOCTYPE html>
<html lang="ur" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bunny-Deer Cartoon Studio</title>
<style>
body {background:#172554;color:white;text-align:center;
font-family:Arial;padding:18px}
textarea {width:95%;height:220px;font-size:19px;
border-radius:12px;padding:12px}
button {background:orange;padding:16px 25px;
border:0;border-radius:12px;font-size:20px;margin:15px}
video {width:95%;border-radius:12px}
</style>
</head>
<body>
<h1><span class="bunny" style="display:inline-block">🐰</span> Bunny-Deer Cartoon Studio</h1>
<h2>اپنی اردو کہانی لکھیں</h2>
<p>ہر کردار کا مکالمہ الگ لائن میں لکھیں:</p>
<p>Bunny-Deer: السلام علیکم دوستو!</p>
<p>Monkey: ہاہاہا! میں بندر ہوں!</p>
<form method="POST">
<textarea name="story" required
placeholder="Bunny-Deer: السلام علیکم دوستو!
Monkey: آج میں شرارت کروں گا!
Bunny-Deer: ایسا مت کرو!"></textarea>
<br>
<button type="submit">🎬 کارٹون ویڈیو بنائیں</button>
</form>
{% if video %}
<h2>آپ کی ویڈیو تیار ہے!</h2>
<video controls>
<source src="/video" type="video/mp4">
</video>
<br>
<a href="/video" download>
<button>ویڈیو محفوظ کریں</button>
</a>
{% endif %}
<script src="/static/anime.min.js"></script>
<script>
// Anime.js halki animation: title fade-slide, text stagger, bunny bounce, button hover
anime({targets:"h1",opacity:[0,1],translateY:[-24,0],duration:900,easing:"easeOutQuad"});
anime({targets:"h2,p,textarea",opacity:[0,1],translateY:[16,0],delay:anime.stagger(90,{start:250}),duration:700,easing:"easeOutQuad"});
anime({targets:".bunny",translateY:[0,-12],duration:650,direction:"alternate",loop:true,easing:"easeInOutSine"});
document.querySelectorAll("button").forEach(function(b){
  b.addEventListener("mouseenter",function(){anime({targets:b,scale:1.06,duration:220,easing:"easeOutQuad"});});
  b.addEventListener("mouseleave",function(){anime({targets:b,scale:1,duration:220,easing:"easeOutQuad"});});
  b.addEventListener("mousedown",function(){anime({targets:b,scale:0.96,duration:120,easing:"easeOutQuad"});});
});
</script>
</body>
</html>
"""

@app.route("/", methods=["GET","POST"])
def home():
    video = False

    if request.method == "POST":
        story = request.form.get("story","").strip()
        scenes = []

        for i, line in enumerate(story.splitlines()):
            line = line.strip()
            if not line:
                continue

            if "Monkey:" in line or "بندر:" in line:
                name = "Monkey"
                text = re.split(r"Monkey:|بندر:",line,maxsplit=1)[-1].strip()
            elif "Bunny-Deer:" in line or "Bunny-Deer :" in line:
                name = "Bunny-Deer"
                text = re.split(r"Bunny-Deer\s*:",line,maxsplit=1)[-1].strip()
            else:
                name = "Bunny-Deer" if i % 2 == 0 else "Monkey"
                text = line

            if text:
                scenes.append({"name":name,"text":text})

        if scenes:
            with open("story_scenes.json","w",encoding="utf-8") as f:
                json.dump(scenes,f,ensure_ascii=False)

            subprocess.run(["python","animator.py"],check=True)
            video = True

    return render_template_string(PAGE,video=video)

@app.route("/video")
def get_video():
    return send_file("static/cartoon.mp4",as_attachment=False)

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=5000)
