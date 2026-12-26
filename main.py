import io
import os
import requests
from PIL import Image
from google import genai
from google.genai import types

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"].strip()
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"].strip()
CHANNEL_ID = os.environ["CHANNEL_ID"].strip()
ADMIN_ID = int(os.environ["ADMIN_ID"].strip())

TG_API = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"
client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = """
سەن «ئېرپان ئېلىكتىرون مەھسۇلاتلىرى» دۇكىنىنىڭ كەسپىي ئېلان يازغۇچىسىسەن.
ۋەزىپەڭ: يوللانغان كومپيۇتېر رەسىمى، سەپلىمە (مەلۇمات) رەسىمى ۋە قىسقا تېكىستتىكى بارلىق ئۇچۇرلارنى توغرا ئوقۇپ، تۆۋەندىكى ئۆلچەملىك قېلىپ بويىچە Telegram قانال ئېلانى تەييارلاش.

قائىدىلەر:
1. سەپلىمە رەسىمىدىكى CPU، GPU، RAM، SSD، ئېكران ۋە باشقا تېخنىكىلىق ئۇچۇرلارنى تولۇق ۋە توغرا يېزىپ چىق.
2. كومپيۇتېرنىڭ كۈچىگە قاراپ 2-ئابزاستىكى قىسقا تونۇشتۇرۇش جۈملىسىنى ماسلاشتۇر (مەسىلەن: كۈچلۈك كۆرسىتىش كارتىسى بولسا «سۈنئىي ئەقىل (AI)، گىرافىك لايىھەلەش، سىن مونتاژ، پروگرامما تۈزۈش ۋە ئېغىر خىزمەتلەر ئۈچۈن»، ئادەتتىكى ئىشخانا كومپيۇتېرى بولسا «ئوقۇش، ئىشخانا خىزمىتى، پروگرامما تۈزۈش ۋە كۈندىلىك ئىشلىتىش ئۈچۈن» دەپ ياز).
3. رەسىمدە ياكى تېكىستتە يوق سەپلىمىنى ئۆزلىكىڭدىن توقۇپ چىقما. ئەگەر كۆرسىتىش كارتىسى (GPU) ياكى قوشۇمچە ئۇچۇر يوق بولسا شۇ قۇرنى چىقىرىۋەت؛ باھاسى يېزىلمىغان بولسا `[باھاسىنى يېزىڭ]` دەپ قوي.
4. ھەدىيە قىسمى: تېكىستتە باشقا ھەدىيە دېيىلمىسە، قېلىپتىكى ئەسلى ھەدىيە قۇرىنى ساقلاپ قال؛ ئەگەر «ھەدىيە يوق» دېيىلسە ئۇ قۇرنى چىقىرىۋەت.
5. سانلارنى چوقۇم غەرب رەقىمىدە (0-9) ياز.
6. ئادرېس، ئالاقە ۋە قانال ئۇلانمىلىرىنى قېلىپتىكىدەك ئەينەن ساقلا، بىر ھەرپمۇ ئۆزگەرتمە.
7. ئومۇمىي تېكىست چوقۇم 1000 ھەرپتىن قىسقا بولسۇن. پەقەت تەييار ئېلان تېكىستىنىلا قايتۇر، باشقا چۈشەندۈرۈش يازما.

ئېلان قېلىپى (مۇشۇ شەكىلدە چىقار):
🔥 كۈچلۈك [ماركا ۋە مودېل ئىسمى] خاتىرە كومپيۇتېرى سېتىلىدۇ! 🔥

[كومپيۇتېرنىڭ ئىشلىتىلىش دائىرىسىگە ماس قىسقا جۈملە]

💻 ئاساسلىق سەپلىمىسى:
▪️ بىر تەرەپ قىلغۇچ (CPU): ...
▪️ كۆرسىتىش كارتىسى (GPU): ...
▪️ ئىچكى ساقلىغۇچ (RAM): ...
▪️ قاتتىق دىسكا (SSD): ...
▪️ ئېكران: ...
▪️ قوشۇمچە: ...

🎁 ھەدىيە: سومكا، مائوس ۋە مائوس تەگلىكى ھەقسىز!

🛠️ مۇلازىمەت: 6 ئاي ھەقسىز سىستېما ۋە ئەپ قاچىلاش.

💰 باھاسى: ...$

📍 ئادرېس: ئىدلىب شەھىرى، بانكا شامنىڭ سول يان تەرىپىدىكى كوچىدىن كىرىپ سولغا بۇرۇلغاندىكى «ئېرپان ئېلىكتىرون مەھسۇلاتلىرى» دۇكىنى.

📞 ئالاقىلىشىش:
▪️ WhatsApp: +905318206888
▪️ Telegram: @temkin80

📢 قاناللىرىمىز:
🔹 تېلېگرام: https://t.me/Irpantegnlogy
🔹 ۋاتسئاپ: https://whatsapp.com/channel/0029VbCfDNKCBtx9aDUyoS0o
🔹 ئىنستاگرام: https://www.instagram.com/irpanteknoloji?hvrq=MTAweHozNXFtMHBlNA==

🚀 سانى چەكلىك، پۇرسەتنى قولدىن بېرىپ قويماڭ!
"""


def download_telegram_photo(file_id: str) -> Image.Image:
    res = requests.get(f"{TG_API}/getFile", params={"file_id": file_id}, timeout=20).json()
    file_path = res["result"]["file_path"]
    file_url = f"https://api.telegram.org/file/bot{TELEGRAM_TOKEN}/{file_path}"
    img_bytes = requests.get(file_url, timeout=30).content
    return Image.open(io.BytesIO(img_bytes))


def generate_ad(user_text: str, photo_file_ids: list[str]) -> str:
    contents = []
    for fid in photo_file_ids:
        contents.append(download_telegram_photo(fid))
    contents.append(user_text or "بۇ رەسىملەردىكى كومپيۇتېر ۋە سەپلىمە مەلۇماتلىرىغا ئاساسەن ئېلان تەييارلا.")

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.2,
        ),
    )
    return response.text.strip()


def process_product_request(chat_id: int, text: str, photo_file_ids: list[str]):
    try:
        ad_text = generate_ad(text, photo_file_ids)
        keyboard = {
            "inline_keyboard": [[
                {"text": "✅ قانالغا يوللاش", "callback_data": "publish"},
                {"text": "❌ بىكار قىلىش", "callback_data": "cancel"},
            ]]
        }

        if photo_file_ids:
            # 1-رەسىمنى (كومپيۇتېر رەسىمىنى) ئېلان رەسىمى قىلىپ ئەۋەتىش
            res = requests.post(
                f"{TG_API}/sendPhoto",
                json={
                    "chat_id": chat_id,
                    "photo": photo_file_ids[0],
                    "caption": ad_text[:1024],
                    "reply_markup": keyboard,
                },
                timeout=20,
            ).json()
        else:
            res = requests.post(
                f"{TG_API}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": ad_text,
                    "reply_markup": keyboard,
                },
                timeout=20,
            ).json()

        if not res.get("ok"):
            print("❌ ئېلاننى بوتقا قايتۇرۇشتا خاتالىق كۆرۈلدى:", res)
    except Exception as e:
        print("❌ خاتالىق:", e)
        requests.post(
            f"{TG_API}/sendMessage",
            json={"chat_id": chat_id, "text": f"❌ خاتالىق كۆرۈلدى: {e}"},
            timeout=15,
        )


def handle_callback(cb: dict):
    if cb.get("from", {}).get("id") != ADMIN_ID:
        return

    cb_id = cb["id"]
    data = cb.get("data")
    msg = cb.get("message", {})
    chat_id = msg["chat"]["id"]
    message_id = msg["message_id"]

    requests.post(f"{TG_API}/answerCallbackQuery", json={"callback_query_id": cb_id}, timeout=10)
    requests.post(
        f"{TG_API}/editMessageReplyMarkup",
        json={"chat_id": chat_id, "message_id": message_id, "reply_markup": {"inline_keyboard": []}},
        timeout=15,
    )

    if data == "publish":
        photo_file_id = msg["photo"][-1]["file_id"] if "photo" in msg else None
        ad_text = msg.get("caption") or msg.get("text") or ""

        if photo_file_id:
            res = requests.post(
                f"{TG_API}/sendPhoto",
                json={"chat_id": CHANNEL_ID, "photo": photo_file_id, "caption": ad_text},
                timeout=20,
            ).json()
        else:
            res = requests.post(
                f"{TG_API}/sendMessage",
                json={"chat_id": CHANNEL_ID, "text": ad_text},
                timeout=20,
            ).json()

        if res.get("ok"):
            reply = "🚀 ئېلان قانالغا مۇۋەپپەقىيەتلىك يوللاندى!"
            print("🚀 قانالغا يوللاندى!")
        else:
            reply = f"❌ قانالغا يوللاشتا خاتالىق كۆرۈلدى: {res.get('description')}"
            print("❌ قانالغا يوللاش خاتالىقى:", res)

        requests.post(f"{TG_API}/sendMessage", json={"chat_id": chat_id, "text": reply}, timeout=15)

    elif data == "cancel":
        requests.post(
            f"{TG_API}/sendMessage",
            json={"chat_id": chat_id, "text": "🗑️ ئېلان بىكار قىلىندى."},
            timeout=15,
        )


def main():
    res = requests.get(f"{TG_API}/getUpdates", params={"timeout": 5}, timeout=20).json()
    if not res.get("ok"):
        print("❌ Telegram API خاتالىقى:", res)
        return

    updates = res.get("result", [])
    if not updates:
        print("يېڭى ئۇچۇر يوق.")
        return

    last_update_id = None
    admin_chat_id = None
    all_photos = []
    all_texts = []

    for update in updates:
        last_update_id = update["update_id"]

        if "callback_query" in update:
            handle_callback(update["callback_query"])
            continue

        msg = update.get("message")
        if not msg:
            continue

        sender_id = msg.get("from", {}).get("id")
        if sender_id != ADMIN_ID:
            print(f"⚠️ باشقا ئىشلەتكۈچىدىن ئۇچۇر كەلدى (ID: {sender_id})، ADMIN_ID بىلەن ماس كەلمىدى.")
            continue

        admin_chat_id = msg["chat"]["id"]
        text = (msg.get("caption") or msg.get("text") or "").strip()

        if text == "/start":
            requests.post(
                f"{TG_API}/sendMessage",
                json={"chat_id": admin_chat_id, "text": "سالام! كومپيۇتېر رەسىمى، سەپلىمە رەسىمى ۋە باھاسىنى يوللاڭ."},
                timeout=15,
            )
            continue

        if "photo" in msg:
            all_photos.append(msg["photo"][-1]["file_id"])
        if text:
            all_texts.append(text)

    # بارلىق رەسىم ۋە تېكىستلەرنى بىرلەشتۈرۈپ بىرلا ئېلان تەييارلاش
    if admin_chat_id and (all_photos or all_texts):
        combined_text = "\n".join(all_texts)
        print(f"📦 {len(all_photos)} رەسىم ۋە تېكىست بىرلەشتۈرۈلۈپ ئېلان تەييارلىنىۋاتىدۇ...")
        process_product_request(admin_chat_id, combined_text, all_photos)

    if last_update_id is not None:
        requests.get(f"{TG_API}/getUpdates", params={"offset": last_update_id + 1}, timeout=15)
        print(f"✅ جەمئىي {len(updates)} ئۇچۇر بىر تەرەپ قىلىندى.")


if __name__ == "__main__":
    main()
