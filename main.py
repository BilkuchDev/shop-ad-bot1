import io
import os
import requests
from PIL import Image
from google import genai
from google.genai import types

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
CHANNEL_ID = os.environ["CHANNEL_ID"]
ADMIN_ID = int(os.environ["ADMIN_ID"])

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
            requests.post(
                f"{TG_API}/sendPhoto",
                json={
                    "chat_id": chat_id,
                    "photo": photo_file_ids[0],
                    "caption": ad_text[:1024],
                    "reply_markup": keyboard,
                },
                timeout=20,
            )
        else:
            requests.post(
                f"{TG_API}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": ad_text,
                    "reply_markup": keyboard,
                },
                timeout=20,
            )
    except Exception as e:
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

        reply = "🚀 ئېلان قانالغا مۇۋەپپەقىيەتلىك يوللاندى!" if res.get("ok") else f"❌ خاتالىق: {res.get('description')}"
        requests.post(f"{TG_API}/sendMessage", json={"chat_id": chat_id, "text": reply}, timeout=15)

    elif data == "cancel":
        requests.post(
            f"{TG_API}/sendMessage",
            json={"chat_id": chat_id, "text": "🗑️ ئېلان بىكار قىلىندى."},
            timeout=15,
        )


def main():
    res = requests.get(f"{TG_API}/getUpdates", params={"timeout": 5}, timeout=20).json()
    updates = res.get("result", [])

    if not updates:
        print("يېڭى ئۇچۇر يوق.")
        return

    last_update_id = None
    media_groups = {}
    single_messages = []

    for update in updates:
        last_update_id = update["update_id"]

        if "callback_query" in update:
            handle_callback(update["callback_query"])
            continue

        msg = update.get("message")
        if not msg or msg.get("from", {}).get("id") != ADMIN_ID:
            continue

        text = msg.get("caption") or msg.get("text") or ""
        if text.strip() == "/start":
            requests.post(
                f"{TG_API}/sendMessage",
                json={
                    "chat_id": msg["chat"]["id"],
                    "text": "سالام! كومپيۇتېر رەسىمى (1-رەسىم) ۋە سەپلىمە رەسىمىنى (2-رەسىم) بىللە تاللاپ، باھاسىنى يېزىپ يوللاڭ.",
                },
                timeout=15,
            )
            continue

        mg_id = msg.get("media_group_id")
        photo_id = msg["photo"][-1]["file_id"] if "photo" in msg else None

        if mg_id:
            if mg_id not in media_groups:
                media_groups[mg_id] = {"chat_id": msg["chat"]["id"], "text": "", "photos": []}
            if photo_id:
                media_groups[mg_id]["photos"].append(photo_id)
            if text:
                media_groups[mg_id]["text"] += (" " + text)
        elif photo_id or text:
            single_messages.append({
                "chat_id": msg["chat"]["id"],
                "text": text,
                "photos": [photo_id] if photo_id else [],
            })

    # بىللە يوللانغان رەسىملەرنى (Album) بىر تەرەپ قىلىش
    for group in media_groups.values():
        process_product_request(group["chat_id"], group["text"].strip(), group["photos"])

    # يەككە يوللانغان ئۇچۇرلارنى بىر تەرەپ قىلىش
    for item in single_messages:
        process_product_request(item["chat_id"], item["text"], item["photos"])

    if last_update_id is not None:
        requests.get(f"{TG_API}/getUpdates", params={"offset": last_update_id + 1}, timeout=15)
        print(f"{len(updates)} دانە ئۇچۇر بىر تەرەپ قىلىندى.")


if __name__ == "__main__":
    main()
