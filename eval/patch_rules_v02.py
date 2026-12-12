"""One-off record of the v0.1 -> v0.2 rule revisions (applied to shared/rules.json)."""
import json

p = "shared/rules.json"
r = json.load(open(p, encoding="utf-8"))
assert r["version"] == "0.1.0"
S = {s["id"]: s for s in r["signals"]}
r["version"] = "0.2.0"
# secrecy: 'do not share this code with anyone' is safety advice, not a secrecy demand
S["secrecy"]["patterns"][0] = "\\b(do not|don't|dont|never)\\W+(tell|inform|disclose)\\W+(\\w+\\W+){0,2}(anyone|anybody|family|bank|others)\\b"
# relative: weaker alone; directional money ask is a separate signal
S["relative_in_need"]["weight"] = 0.25
S["relative_in_need"]["patterns"][1] = "\\b(mum|mom|mummy|dad|papa|bhaiya|didi)\\b.{0,80}\\b(new number|send me (money|rs|₹)|urgent(ly)? need)\\b"
# prize: 'selected' alone is common in genuine HR mail
S["prize_lure"]["patterns"][1] = "\\bcongratulations\\b.{0,60}\\b(won|winner|prize|reward|gift)\\b"
S["utility_threat"]["patterns"][1] = "(बिजली).{0,90}(काट|कट|बंद)"
S["credential_request"]["patterns"].append("\\b(tell|read|share|give|send)\\W+(\\w+\\W+){0,3}?(code|digits)\\b.{0,40}\\b(sent|received|message|sms|phone)\\b")
S["advance_payment"]["patterns"][1] = "\\b(registration|processing|clearance|customs|redelivery|release|activation|insurance|security) (fee|fees|charges?|deposit)\\b"
S["investment_lure"]["patterns"].append("\\b\\d{1,2}x\\W+returns?\\b")
S["misdirected_payment"]["patterns"] += ["\\bgalti se\\b.{0,40}\\b(paise|payment|amount|rupay\\w*)\\b", "\\bwapas\\W+(bhej|bhejo|kar)\\b"]

idx = [i for i, s in enumerate(r["signals"]) if s["id"] == "relative_in_need"][0] + 1
r["signals"].insert(idx, {
    "id": "urgent_money_ask", "category": "social", "weight": 0.45, "hard": False, "negatable": False,
    "label": {"en": "Urgent request for money", "hi": "तुरंत पैसे भेजने का अनुरोध"},
    "why": {"en": "An emergency plus a money request, especially from a new or unusual contact, is the core of impersonation scams. Confirm by calling the person on a number you already know.",
            "hi": "आपातकाल और पैसे की मांग, खासकर नए या अजीब संपर्क से, प्रतिरूपण ठगी का मूल है। पहले से जाने हुए नंबर पर कॉल करके पुष्टि करें।"},
    "patterns": ["\\b(need|send|transfer)\\W+(\\w+\\W+){0,2}(rs\\.?|₹)\\s?\\d[\\d,]*\\b.{0,60}\\b(urgent(ly)?|right now|immediately|hospital|emergency|accident)\\b",
                 "\\b(accident|hospital|emergency|in trouble)\\b.{0,80}\\b(need|send|transfer)\\W+(\\w+\\W+){0,2}(rs\\.?|₹)\\s?\\d"]})
r["signals"].insert(idx + 1, {
    "id": "fine_pretext", "category": "threat", "weight": 0.35, "hard": False, "negatable": False,
    "label": {"en": "Pending traffic fine or challan", "hi": "बकाया ट्रैफ़िक चालान"},
    "why": {"en": "Fake e-challan messages push you to a payment link. Check challans only on the official government portal that you type in yourself.",
            "hi": "फर्जी ई-चालान संदेश आपको भुगतान लिंक पर ले जाते हैं। चालान सिर्फ खुद टाइप किए आधिकारिक सरकारी पोर्टल पर देखें।"},
    "patterns": ["\\b(e-?challan|traffic (fine|challan)|challan)\\b.{0,60}\\b(pay|pending|overdue|court)\\b", "\\bparivahan\\b"]})
r["signals"].insert(idx + 2, {
    "id": "callback_lure", "category": "social", "weight": 0.4, "hard": False, "negatable": False,
    "label": {"en": "Pushes you to call or press a key to reach an 'agent'", "hi": "'एजेंट' से बात करने के लिए कॉल या कोई कुंजी दबाने को कहा जा रहा है"},
    "why": {"en": "Unexpected charge alerts that tell you to call a number in the message lead to fake support agents. Use the number printed on your card or in the official app.",
            "hi": "अनचाहे चार्ज अलर्ट में दिए नंबर पर कॉल कराकर नकली सपोर्ट एजेंट से जोड़ा जाता है। कार्ड पर छपा या आधिकारिक ऐप का नंबर इस्तेमाल करें।"},
    "patterns": ["\\bpress\\W+\\d\\W+to\\W+(speak|talk|connect|cancel)\\b",
                 "\\b(call|contact|dial)\\W+(our\\W+|the\\W+)?(support|helpline|agent|officer|executive|customer care)\\b.{0,60}\\b(card|account|details|cvv)\\b"]})
r["mitigators"].append({
    "id": "official_link", "reduction": 0.35, "special": "official_link", "patterns": [],
    "label": {"en": "Link points to a known official domain of the named brand", "hi": "लिंक नामित ब्रांड के ज्ञात आधिकारिक डोमेन पर है"},
    "why": {"en": "All links are on domains we know belong to the brand mentioned. This does not prove the message is genuine, since senders can be spoofed, so it only lowers weak signals.",
            "hi": "सभी लिंक उन डोमेन पर हैं जो उल्लेखित ब्रांड के ज्ञात हैं। इससे संदेश असली साबित नहीं होता क्योंकि प्रेषक की नकल हो सकती है, इसलिए यह सिर्फ कमज़ोर संकेत घटाता है।"}})
json.dump(r, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", len(r["signals"]))
