import os, requests

def telegram_send(text):
    token=os.getenv("TELEGRAM_BOT_TOKEN"); chat=os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat: return False, "Telegram credentials missing"
    r=requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                    json={"chat_id":chat,"text":text},timeout=15)
    r.raise_for_status()
    return True,"sent"

def whatsapp_send_template(text):
    version=os.getenv("WHATSAPP_GRAPH_VERSION"); pid=os.getenv("WHATSAPP_PHONE_NUMBER_ID")
    token=os.getenv("WHATSAPP_ACCESS_TOKEN"); to=os.getenv("WHATSAPP_TO_NUMBER")
    name=os.getenv("WHATSAPP_TEMPLATE_NAME"); lang=os.getenv("WHATSAPP_TEMPLATE_LANGUAGE","en")
    if not all([version,pid,token,to,name]): return False,"WhatsApp Cloud API settings missing"
    url=f"https://graph.facebook.com/{version}/{pid}/messages"
    payload={"messaging_product":"whatsapp","to":to,"type":"template",
      "template":{"name":name,"language":{"code":lang},"components":[
        {"type":"body","parameters":[{"type":"text","text":text[:1024]}]}]}}
    r=requests.post(url,json=payload,headers={"Authorization":f"Bearer {token}"},timeout=15)
    r.raise_for_status()
    return True,"sent"
