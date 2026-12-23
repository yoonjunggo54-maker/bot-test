from flask import Flask, request, render_template_string
from playwright.sync_api import sync_playwright
import threading
import time

app = Flask(__name__)

# လက်ရှိ Bot အခြေအနေကို ပြဖို့
bot_status = {"running": False, "log": "အဆင်သင့်ဖြစ်ပါပြီ။"}

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TikTok Bot Tester</title>
    <style>
        body { font-family: sans-serif; background: #000; color: #fff; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .box { background: #161616; padding: 25px; border-radius: 12px; border: 1px solid #333; width: 90%; max-width: 350px; text-align: center; }
        label { display: block; text-align: left; font-size: 13px; color: #aaa; margin-top: 12px; }
        input { width: 100%; padding: 12px; margin-top: 6px; border-radius: 8px; border: 1px solid #444; background: #000; color: #fff; box-sizing: border-box; }
        button { width: 100%; padding: 12px; margin-top: 18px; border: none; border-radius: 8px; background: #fff; color: #000; font-weight: bold; cursor: pointer; }
        button:disabled { background: #555; color: #aaa; cursor: not-allowed; }
        .msg { margin-top: 16px; font-size: 13px; color: #00ff88; word-wrap: break-word; }
        .refresh { display: inline-block; margin-top: 10px; font-size: 12px; color: #aaa; text-decoration: underline; }
    </style>
</head>
<body>
    <div class="box">
        <h3>TikTok View Bot Test</h3>
        <form method="POST">
            <label>TikTok Video Link</label>
            <input type="text" name="video_url" placeholder="https://www.tiktok.com/..." required>

            <label>ဝင်ကြည့်မည့် အကြိမ်အရေအတွက်</label>
            <input type="number" name="count" value="3" min="1" max="50" required>

            <button type="submit" {% if status.running %}disabled{% endif %}>
                {% if status.running %}Bot အလုပ်လုပ်နေသည်...{% else %}Start Bot{% endif %}
            </button>
        </form>

        <div class="msg">{{ status.log }}</div>
        <a href="/" class="refresh">အခြေအနေ ပြန်စစ်ရန် (Refresh)</a>
    </div>
</body>
</html>
"""

def run_bot_task(url, count):
    bot_status["running"] = True
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            for i in range(1, count + 1):
                bot_status["log"] = f"အကြိမ် ({i}/{count}) ဝင်ကြည့်နေပါသည်..."
                print(bot_status["log"])

                # တစ်ကြိမ်ဝင်တိုင်း Browser Session အသစ် (Cookie အသစ်) ဖြစ်အောင် ဖွင့်မယ်
                context = browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                )
                page = context.new_page()
                page.goto(url, timeout=60000)
                time.sleep(8)

                # နောက်ဆုံးအကြိမ်မှာ Screenshot သိမ်းမယ်
                if i == count:
                    page.screenshot(path="result.png")

                context.close()
                time.sleep(2)

            browser.close()
        bot_status["log"] = f"ပြီးဆုံးပါပြီ! စုစုပေါင်း {count} ကြိမ် ဝင်ကြည့်ပြီးပါပြီ။ (result.png မှာ စစ်ပါ)"
    except Exception as e:
        bot_status["log"] = f"Error: {str(e)}"
    finally:
        bot_status["running"] = False

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST" and not bot_status["running"]:
        url = request.form.get("video_url")
        count = int(request.form.get("count", 1))
        bot_status["log"] = f"Bot စတင်နေပါပြီ ({count} ကြိမ်)..."
        
        # Website မဟန်းအောင် နောက်ကွယ် (Thread) ကနေ Run မယ်
        thread = threading.Thread(target=run_bot_task, args=(url, count))
        thread.start()

    return render_template_string(HTML_PAGE, status=bot_status)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
