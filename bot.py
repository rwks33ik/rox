import html
import os
import random
import re
import sys
import time

import requests

BOT_TOKEN = os.environ.get("BOT_TOKEN")
POST_TYPE = (os.environ.get("POST_TYPE") or "random").strip().lower()
PLATFORM = "https://alfathplatform.vercel.app"

# 1) قنوات يُنشر فيها مع رابط منصة الفتح في الأسفل
CHANNELS_WITH_SOURCE = [ "@VlP_2P"
    # "@channel_with_source",
]

# 2) قنوات يُنشر فيها بدون مصدر (بدون رابط منصة الفتح)
CHANNELS_WITHOUT_SOURCE = [
    # "@channel_without_source",
]

# السور القصيرة التي تُنشر كاملة دفعة واحدة
SHORT_SURAHS = [
    1,    # الفاتحة
    93,   # الضحى
    94,   # الشرح
    95,   # التين
    97,   # القدر
    99,   # الزلزلة
    100,  # العاديات
    101,  # القارعة
    102,  # التكاثر
    103,  # العصر
    104,  # الهمزة
    105,  # الفيل
    106,  # قريش
    107,  # الماعون
    108,  # الكوثر
    109,  # الكافرون
    110,  # النصر
    111,  # المسد
    112,  # الإخلاص
    113,  # الفلق
    114,  # الناس
]

SURAHS = [
    "الفاتحة","البقرة","آل عمران","النساء","المائدة","الأنعام","الأعراف","الأنفال","التوبة","يونس","هود","يوسف",
    "الرعد","إبراهيم","الحجر","النحل","الإسراء","الكهف","مريم","طه","الأنبياء","الحج","المؤمنون","النور","الفرقان",
    "الشعراء","النمل","القصص","العنكبوت","الروم","لقمان","السجدة","الأحزاب","سبأ","فاطر","يس","الصافات","ص",
    "الزمر","غافر","فصلت","الشورى","الزخرف","الدخان","الجاثية","الأحقاف","محمد","الفتح","الحجرات","ق","الذاريات",
    "الطور","النجم","القمر","الرحمن","الواقعة","الحديد","المجادلة","الحشر","الممتحنة","الصف","الجمعة","المنافقون",
    "التغابن","الطلاق","التحريم","الملك","القلم","الحاقة","المعارج","نوح","الجن","المزمل","المدثر","القيامة","الإنسان",
    "المرسلات","النبأ","النازعات","عبس","التكوير","الانفطار","المطففين","الانشقاق","البروج","الطارق","الأعلى","الغاشية",
    "الفجر","البلد","الشمس","الليل","الضحى","الشرح","التين","العلق","القدر","البينة","الزلزلة","العاديات","القارعة",
    "التكاثر","العصر","الهمزة","الفيل","قريش","الماعون","الكوثر","الكافرون","النصر","المسد","الإخلاص","الفلق","الناس"
]

HADITHS = [
    {"text": "«إنما الأعمالُ بالنيات، وإنما لكل امرئ ما نوى»", "source": "متفق عليه"},
    {"text": "«الدين النصيحة» قلنا: لمن؟ قال: «لله، ولكتابه، ولرسوله، ولأئمة المسلمين وعامتهم»", "source": "رواه مسلم"},
    {"text": "«لا يؤمن أحدكم حتى يحب لأخيه ما يحب لنفسه»", "source": "متفق عليه"},
    {"text": "«من كان يؤمن بالله واليوم الآخر فليقل خيراً أو ليصمت»", "source": "متفق عليه"},
    {"text": "«اتق الله حيثما كنت، وأتبع السيئة الحسنة تمحها، وخالق الناس بخلق حسن»", "source": "رواه الترمذي"},
    {"text": "«المسلم من سلم المسلمون من لسانه ويده»", "source": "متفق عليه"},
    {"text": "«الراحمون يرحمهم الرحمن، ارحموا من في الأرض يرحمكم من في السماء»", "source": "رواه أبو داود والترمذي"},
    {"text": "«تبسمك في وجه أخيك صدقة»", "source": "رواه الترمذي"},
    {"text": "«الكلمة الطيبة صدقة»", "source": "متفق عليه"},
    {"text": "«احرص على ما ينفعك، واستعن بالله ولا تعجز»", "source": "رواه مسلم"},
    {"text": "«عجباً لأمر المؤمن، إن أمره كله خير، وليس ذاك لأحد إلا للمؤمن»", "source": "رواه مسلم"},
    {"text": "«كلمتان خفيفتان على اللسان، ثقيلتان في الميزان، حبيبتان إلى الرحمن: سبحان الله وبحمده، سبحان الله العظيم»", "source": "متفق عليه"},
    {"text": "«خيركم من تعلم القرآن وعلمه»", "source": "رواه البخاري"},
    {"text": "«من سلك طريقاً يلتمس فيه علماً سهل الله له به طريقاً إلى الجنة»", "source": "رواه مسلم"},
    {"text": "«من صلى عليّ صلاة صلى الله عليه بها عشراً»", "source": "رواه مسلم"},
    {"text": "«أحب الأعمال إلى الله أدومها وإن قل»", "source": "متفق عليه"},
    {"text": "«الطهور شطر الإيمان، والحمد لله تملأ الميزان»", "source": "رواه مسلم"},
    {"text": "«لا تحقرن من المعروف شيئاً ولو أن تلقى أخاك بوجه طلق»", "source": "رواه مسلم"},
    {"text": "«من دل على خير فله مثل أجر فاعله»", "source": "رواه مسلم"},
    {"text": "«أنا وكافل اليتيم في الجنة هكذا، وأشار بالسبابة والوسطى»", "source": "رواه البخاري"},
    {"text": "«ما نقصت صدقة من مال، وما زاد الله عبداً بعفو إلا عِزاً»", "source": "رواه مسلم"},
    {"text": "«يسروا ولا تعسروا، وبشروا ولا تنفروا»", "source": "متفق عليه"},
    {"text": "«من قال: سبحان الله وبحمده في يوم مائة مرة حُطّت خطاياه وإن كانت مثل زبد البحر»", "source": "متفق عليه"},
    {"text": "«دع ما يريبك إلى ما لا يريبك»", "source": "رواه الترمذي والنسائي"},
    {"text": "«إن الله رفيق يحب الرفق في الأمر كله»", "source": "متفق عليه"},
    {"text": "«من لزم الاستغفار جعل الله له من كل هم فرجاً، ومن كل ضيق مخرجاً، ورزقه من حيث لا يحتسب»", "source": "رواه أبو داود"},
    {"text": "«من يرد الله به خيراً يفقهه في الدين»", "source": "متفق عليه"},
    {"text": "«أفضل الذكر: لا إله إلا الله، وأفضل الدعاء: الحمد لله»", "source": "رواه الترمذي وحسنه"}
]

BISMILLAH = "بسم الله الرحمن الرحيم"
MIN_AYAH_CHARS = 75   # الحد الأدنى لطول الآية الواحدة الكبيرة (بدون تشكيل)
MIN_MERGED_CHARS = 95 # الحد الأدنى لطول الآيات المدموجة المتتالية


def norm(text):
    text = re.sub(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]", "", text)
    text = text.replace("ٱ", "ا").replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    return text.replace("ة", "ه").replace("ى", "ي").strip()


def strip_bismillah(text):
    words = text.split()
    if len(words) > 4 and norm(" ".join(words[:4])) == BISMILLAH:
        return " ".join(words[4:])
    return text


def fetch_json(url):
    try:
        res = requests.get(url, timeout=12)
        res.raise_for_status()
        return res.json()
    except Exception:
        return None


def surah_name(number):
    if 1 <= number <= len(SURAHS):
        return SURAHS[number - 1]
    return str(number)


def format_quran_quote(raw_text):
    escaped = html.escape(raw_text.strip(), quote=False)
    return f"<blockquote>﴿ {escaped} ﴾</blockquote>"


def get_long_single_ayah():
    """جلب آية كبيرة طويلة مثل آية ضرب الله مثلاً قرية أو ومن يسلم وجهه إلى الله"""
    for _ in range(15):
        rand_id = random.randint(1, 6236)
        data = fetch_json(f"https://api.alquran.cloud/v1/ayah/{rand_id}/quran-uthmani")
        if not data or "data" not in data:
            continue
        d = data["data"]
        surah = d["surah"]["number"]
        number = d["numberInSurah"]
        text = d["text"]
        if number == 1 and surah not in (1, 9):
            text = strip_bismillah(text)
        clean_len = len(norm(text))
        if MIN_AYAH_CHARS <= clean_len <= 1200:
            return (
                "📖 <b>آية وتدبّر</b> 🍁\n\n"
                f"{format_quran_quote(text)}\n\n"
                f"📌 سورة {surah_name(surah)} — الآية ({number})"
            )
    return None


def get_merged_ayahs():
    """دمج عدة آيات متتالية من نفس السورة لتكوين مقطع متكامل"""
    for _ in range(10):
        surah_num = random.randint(1, 114)
        if surah_num in SHORT_SURAHS:
            continue
        data = fetch_json(f"https://api.alquran.cloud/v1/surah/{surah_num}/quran-uthmani")
        if not data or "data" not in data:
            continue
        ayahs = data["data"].get("ayahs") or []
        if len(ayahs) < 3:
            continue
        start_idx = random.randint(0, max(0, len(ayahs) - 3))
        merged_parts = []
        total_clean_len = 0
        end_num = ayahs[start_idx]["numberInSurah"]
        start_num = end_num

        for a in ayahs[start_idx : start_idx + 5]:
            num = a["numberInSurah"]
            txt = a["text"]
            if num == 1 and surah_num not in (1, 9):
                txt = strip_bismillah(txt)
            merged_parts.append(f"{txt} ﴿{num}﴾")
            total_clean_len += len(norm(txt))
            end_num = num
            if total_clean_len >= MIN_MERGED_CHARS and len(merged_parts) >= 2:
                if total_clean_len >= 130 or len(merged_parts) >= 4:
                    break

        if MIN_MERGED_CHARS <= total_clean_len <= 1300 and end_num > start_num:
            combined = " ".join(merged_parts)
            return (
                "📖 <b>آيات بيّنات</b> 🍁\n\n"
                f"{format_quran_quote(combined)}\n\n"
                f"📌 سورة {surah_name(surah_num)} — الآيات ({start_num} - {end_num})"
            )
    return None


def get_short_surah_post():
    """نشر سورة قصيرة كاملة مثل سورة الفلق أو الإخلاص أو العصر"""
    surah_num = random.choice(SHORT_SURAHS)
    data = fetch_json(f"https://api.alquran.cloud/v1/surah/{surah_num}/quran-uthmani")
    if not data or "data" not in data:
        return None
    ayahs = data["data"].get("ayahs") or []
    if not ayahs:
        return None

    parts = []
    for a in ayahs:
        num = a["numberInSurah"]
        txt = a["text"]
        if num == 1 and surah_num not in (1, 9):
            txt = strip_bismillah(txt)
        parts.append(f"{txt} ﴿{num}﴾")

    body = " ".join(parts)
    header_bism = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ\n" if surah_num not in (1, 9) else ""
    return (
        f"📖 <b>سورة {surah_name(surah_num)} كاملة</b> 🌿\n\n"
        f"{header_bism}{format_quran_quote(body)}"
    )


def get_quran_post():
    mode = random.choices(
        ["long_ayah", "merged_ayahs", "short_surah"],
        weights=[45, 35, 20],
        k=1,
    )[0]
    if mode == "short_surah":
        return get_short_surah_post() or get_long_single_ayah() or get_merged_ayahs()
    if mode == "merged_ayahs":
        return get_merged_ayahs() or get_long_single_ayah() or get_short_surah_post()
    return get_long_single_ayah() or get_merged_ayahs() or get_short_surah_post()


def get_hadith_post():
    data = fetch_json(f"{PLATFORM}/api/v1/hadith.json")
    items = data.get("data") if data else None
    h = random.choice(items) if items else random.choice(HADITHS)
    text = html.escape(h["text"], quote=False)
    post = f"📜 <b>حديث نبوي شريف</b>\n\n<blockquote>{text}</blockquote>\n\n📚 <b>المصدر:</b> {html.escape(h['source'], quote=False)}"
    explanation = h.get("explanation")
    if explanation:
        post += f"\n\n💡 <b>الشرح:</b> {html.escape(explanation, quote=False)}"
    return post


def generate_post():
    # ينشر آيات عشوائية أو أحاديث فقط
    kind = POST_TYPE if POST_TYPE in ("ayah", "hadith") else random.choice(["ayah", "hadith"])
    if kind == "ayah":
        return get_quran_post() or get_hadith_post()
    return get_hadith_post()


def parse_channel_list(items):
    channels = []
    for item in items:
        item = str(item).strip()
        if not item or item.startswith("@your_channel"):
            continue
        if re.fullmatch(r"-?\d+", item):
            item = int(item)
        if item not in channels:
            channels.append(item)
    return channels


def load_channels():
    with_src = list(CHANNELS_WITH_SOURCE)
    without_src = list(CHANNELS_WITHOUT_SOURCE)

    with_src += re.split(r"[\s,]+", os.environ.get("CHANNEL_ID", ""))
    without_src += re.split(r"[\s,]+", os.environ.get("CHANNEL_ID_NO_SOURCE", ""))

    if os.path.exists("channels.txt"):
        with open("channels.txt", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    with_src.append(line)

    if os.path.exists("channels_no_source.txt"):
        with open("channels_no_source.txt", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    without_src.append(line)

    clean_with_src = parse_channel_list(with_src)
    clean_without_src = [c for c in parse_channel_list(without_src) if c not in clean_with_src]
    return clean_with_src, clean_without_src


def send(url, chat, message):
    payload = {
        "chat_id": chat,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    res = requests.post(url, json=payload, timeout=12).json()
    if not res.get("ok") and res.get("error_code") == 429:
        time.sleep(min(res.get("parameters", {}).get("retry_after", 3), 30))
        res = requests.post(url, json=payload, timeout=12).json()
    return res


def broadcast():
    if not BOT_TOKEN:
        print("خطأ: لم يتم العثور على BOT_TOKEN في المتغيرات البيئية.")
        sys.exit(1)

    with_source, without_source = load_channels()
    if not with_source and not without_source:
        print("خطأ: لا توجد قنوات في CHANNELS_WITH_SOURCE أو CHANNELS_WITHOUT_SOURCE.")
        sys.exit(1)

    base_post = generate_post()
    signature = '🕌 <a href="https://alfathplatform.vercel.app">منصة الفتح</a>'
    msg_with_source = f"{base_post}\n\n---\n{signature}"
    msg_without_source = base_post

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    success_count = 0
    total_targets = len(with_source) + len(without_source)

    for chat in with_source:
        try:
            res = send(url, chat, msg_with_source)
            if res.get("ok"):
                print(f"✅ [مع المصدر] تم النشر في: {chat}")
                success_count += 1
            else:
                print(f"❌ [مع المصدر] فشل النشر في {chat}: {res.get('description')}")
        except Exception as e:
            print(f"⚠️ استثناء أثناء الإرسال إلى {chat}: {e}")
        time.sleep(0.2)

    for chat in without_source:
        try:
            res = send(url, chat, msg_without_source)
            if res.get("ok"):
                print(f"✅ [بدون مصدر] تم النشر في: {chat}")
                success_count += 1
            else:
                print(f"❌ [بدون مصدر] فشل النشر في {chat}: {res.get('description')}")
        except Exception as e:
            print(f"⚠️ استثناء أثناء الإرسال إلى {chat}: {e}")
        time.sleep(0.2)

    print(f"\nاكتملت العملية: نُشر بنجاح في {success_count} من {total_targets} قناة/مجموعة.")
    if success_count == 0:
        sys.exit(1)


if __name__ == "__main__":
    broadcast()
