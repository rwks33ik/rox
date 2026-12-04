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
BACKUP_QURAN_API = "https://api.alquran.cloud/v1"
BACKUP_HADITH_CDN = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions"

HADITH_EDITIONS_WEIGHTED = [
    {"code": "ara-bukhari", "book": "رواه البخاري", "weight": 40},
    {"code": "ara-muslim", "book": "رواه مسلم", "weight": 40},
    {"code": "ara-nawawi", "book": "الأربعون النووية", "weight": 8},
    {"code": "ara-tirmidhi", "book": "رواه الترمذي", "weight": 4},
    {"code": "ara-abudawud", "book": "رواه أبو داود", "weight": 3},
    {"code": "ara-nasai", "book": "رواه النسائي", "weight": 2},
    {"code": "ara-ibnmajah", "book": "رواه ابن ماجه", "weight": 2},
    {"code": "ara-malik", "book": "رواه مالك", "weight": 1},
]
CHANNELS_WITH_SOURCE = [
    "@VlP_2P",
    "@zz28r",
    "@A7s_AliAlaa",
    "@Nartaqee57",
    "@Auction_Elon ", 
    " @ahmedhskm",
    "@religious_channel00",
    " @hafzs207"
    
]


CHANNELS_WITHOUT_SOURCE = [ "@abcdefghiqklmnoprstu","@NvgecQtEsP1lYTQ0"
]

SHORT_SURAHS = [
    1,
    93,
    94,
    95,
    97,
    99,
    100,
    101,
    102,
    103,
    104,
    105,
    106,
    107,
    108,
    109,
    110,
    111,
    112,
    113,
    114,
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

HADITHS_FALLBACK = [
    {"text": "«إنما الأعمالُ بالنيات، وإنما لكل امرئ ما نوى»", "source": "رواه البخاري ومسلم", "explanation": "النية هي الأساس الذي يصح به العمل ويُقبل عند الله."},
    {"text": "«الدين النصيحة» قلنا: لمن؟ قال: «لله، ولكتابه، ولرسوله، ولأئمة المسلمين وعامتهم»", "source": "رواه مسلم", "explanation": "النصيحة إرادة الخير للمنصوح وبذل الجهد في نفعه."},
    {"text": "«لا يؤمن أحدكم حتى يحب لأخيه ما يحب لنفسه»", "source": "رواه البخاري ومسلم", "explanation": "من كمال الإيمان أن تتمنى لغيرك من الخير ما تتمناه لنفسك."},
    {"text": "«من كان يؤمن بالله واليوم الآخر فليقل خيراً أو ليصمت»", "source": "رواه البخاري ومسلم", "explanation": "حفظ اللسان عن الشر والغيبة، فلا يُنطق إلا بخير أو يُسكَت."},
    {"text": "«اتق الله حيثما كنت، وأتبع السيئة الحسنة تمحها، وخالق الناس بخلق حسن»", "source": "رواه الترمذي", "explanation": "وصية جامعة تجمع بين مراقبة الله، ومحو الزلات بالحسنات، وحسن معاملة الناس."},
    {"text": "«المسلم من سلم المسلمون من لسانه ويده»", "source": "رواه البخاري ومسلم", "explanation": "المسلم الحق يكف أذاه عن الناس قولاً وفعلاً."},
    {"text": "«الراحمون يرحمهم الرحمن، ارحموا من في الأرض يرحمكم من في السماء»", "source": "رواه أبو داود والترمذي", "explanation": "الرحمة بالخلق سبب لنزول رحمة الله الواسعة."},
    {"text": "«تبسمك في وجه أخيك صدقة»", "source": "رواه الترمذي", "explanation": "الابتسامة الصادقة وبشاشة الوجه باب يسير من أبواب الصدقة."},
    {"text": "«الكلمة الطيبة صدقة»", "source": "رواه البخاري", "explanation": "الكلام الحسن والذكر والدعاء والإصلاح تُكتب صدقة."},
    {"text": "«احرص على ما ينفعك، واستعن بالله ولا تعجز»", "source": "رواه مسلم", "explanation": "الجمع بين الاجتهاد فيما ينفع في الدين والدنيا وبين التوكل والاستعانة بالله."},
    {"text": "«عجباً لأمر المؤمن، إن أمره كله خير، وليس ذاك لأحد إلا للمؤمن»", "source": "رواه مسلم", "explanation": "إن أصابته سراء شكر فكان خيراً له، وإن أصابته ضراء صبر فكان خيراً له."},
    {"text": "«كلمتان خفيفتان على اللسان، ثقيلتان في الميزان، حبيبتان إلى الرحمن: سبحان الله وبحمده، سبحان الله العظيم»", "source": "رواه البخاري ومسلم", "explanation": "ذكر يسير النطق عظيم الأجر والمنزلة عند الله."},
    {"text": "«خيركم من تعلم القرآن وعلمه»", "source": "رواه البخاري", "explanation": "أفضل الناس من يجمع بين تعلّم كتاب الله وتعليمه لغيره."},
    {"text": "«من سلك طريقاً يلتمس فيه علماً سهل الله له به طريقاً إلى الجنة»", "source": "رواه مسلم", "explanation": "سلوك طريق العلم الشرعي سبب لتيسير طريق الجنة."},
    {"text": "«من صلى عليّ صلاة صلى الله عليه بها عشراً»", "source": "رواه مسلم", "explanation": "فضل الصلاة على النبي ﷺ وثوابها المضاعف."},
    {"text": "«أحب الأعمال إلى الله أدومها وإن قل»", "source": "رواه البخاري ومسلم", "explanation": "الاستمرار على الطاعة ولو كانت قليلة أحب إلى الله من العمل الكثير المنقطع."},
    {"text": "«الطهور شطر الإيمان، والحمد لله تملأ الميزان»", "source": "رواه مسلم", "explanation": "عِظم فضل الطهارة والذكر والحمد في ميزان العبد."},
    {"text": "«لا تحقرن من المعروف شيئاً ولو أن تلقى أخاك بوجه طلق»", "source": "رواه مسلم", "explanation": "عدم الاستهانة بأي عمل معروف مهما بدا صغيراً."},
    {"text": "«من دل على خير فله مثل أجر فاعله»", "source": "رواه مسلم", "explanation": "الدلالة على الخير والإرشاد إليه يثمر أجراً مستمراً."},
    {"text": "«أنا وكافل اليتيم في الجنة هكذا، وأشار بالسبابة والوسطى»", "source": "رواه البخاري", "explanation": "عِظم أجر كفالة اليتيم والقرب من النبي ﷺ في الجنة."},
    {"text": "«ما نقصت صدقة من مال، وما زاد الله عبداً بعفو إلا عِزاً»", "source": "رواه مسلم", "explanation": "الصدقة تبارك المال وتزيده، والعفو يرفع قدر صاحبه ويعزّه."},
    {"text": "«يسروا ولا تعسروا، وبشروا ولا تنفروا»", "source": "رواه البخاري ومسلم", "explanation": "التيسير والتبشير في الدعوة والتعليم والمعاملة."},
    {"text": "«من قال: سبحان الله وبحمده في يوم مائة مرة حُطّت خطاياه وإن كانت مثل زبد البحر»", "source": "رواه البخاري ومسلم", "explanation": "مغفرة الذنوب بكثرة هذا الذكر العظيم."},
    {"text": "«دع ما يريبك إلى ما لا يريبك»", "source": "رواه الترمذي والنسائي", "explanation": "ترك المشتبهات والشكوك والتمسك بما تطمئن إليه النفس."},
    {"text": "«إن الله رفيق يحب الرفق في الأمر كله»", "source": "رواه البخاري ومسلم", "explanation": "الرفق واللين يزيّن الأمور ويُحصّل ما لا يحصّله العنف."},
    {"text": "«من لزم الاستغفار جعل الله له من كل هم فرجاً، ومن كل ضيق مخرجاً، ورزقه من حيث لا يحتسب»", "source": "رواه أبو داود", "explanation": "من ثمرات الاستغفار تفريج الهموم وتوسيع الرزق."},
    {"text": "«من يرد الله به خيراً يفقهه في الدين»", "source": "رواه البخاري ومسلم", "explanation": "الفقه في الدين علامة إرادة الله الخير بالعبد."},
    {"text": "«أفضل الذكر: لا إله إلا الله، وأفضل الدعاء: الحمد لله»", "source": "رواه الترمذي وحسنه", "explanation": "بيان فضل كلمة التوحيد والحمد على غيرهما."},
    {"text": "«إن الله حرم عليكم عقوق الأمهات، ووأد البنات، ومنعاً وهات، وكره لكم قيل وقال، وكثرة السؤال، وإضاعة المال»", "source": "رواه البخاري ومسلم", "explanation": "محرمات يجب اجتنابها."},
    {"text": "«من قال حين يسمع النداء: اللهم رب هذه الدعوة التامة والصلاة القائمة آت محمداً الوسيلة والفضيلة»", "source": "رواه البخاري", "explanation": "فضل الدعاء بعد الأذان."}
]

BISMILLAH = "بسم الله الرحمن الرحيم"
MIN_AYAH_CHARS = 75
MIN_MERGED_CHARS = 95

_QURAN_CACHE = None
_HADITH_BOOK_CACHE = {}


def norm(text):
    text = re.sub(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]", "", text)
    text = text.replace("ٱ", "ا").replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    return text.replace("ة", "ه").replace("ى", "ي").strip()


def strip_bismillah(text):
    words = text.split()
    if len(words) > 4 and norm(" ".join(words[:4])) == BISMILLAH:
        return " ".join(words[4:])
    return text


def clean_clean_hadith_text(raw):
    t = str(raw or "").strip()
    t = re.sub(r"\u200f", "", t)
    t = re.sub(r"\s*[.،]\s*[.،]+", "، ", t)
    t = re.sub(r"\s*،\s*،", "،", t)
    t = re.sub(r"\s*\.\s*\.", ".", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = t.strip('"').strip()
    if not t.startswith("«"):
        t = f"«{t}"
    if not t.endswith("»"):
        t = f"{t}»"
    return t


def summarize_hadith_benefit(text):
    n = norm(text)
    if "صلاه" in n or "مسجد" in n or "اذان" in n or "نداء" in n:
        return "تعظيم شأن الصلاة والذكر والمحافظة عليهما."
    if "والد" in n or "ام" in n or "عقوق" in n or "رحم" in n:
        return "الحرص على البر وصلة الرحم وتجنب العقوق والقطيعة."
    if "صدق" in n or "كذب" in n or "امان" in n:
        return "التمسك بالصدق والأمانة وحفظ الحقوق."
    if "علم" in n or "قران" in n:
        return "فضل العلم الشرعي وتعلّم القرآن وتعليمه."
    if "صدقه" in n or "انفاق" in n or "رزق" in n or "مال" in n:
        return "الحث على الإنفاق في الخير وصيانة المال من الإضاعة."
    if "غضب" in n or "خلق" in n or "رحم" in n or "رفق" in n:
        return "التحلي بمكارم الأخلاق والرفق والرحمة بالناس."
    if "استغفار" in n or "توب" in n or "ذكر" in n or "سبحان" in n:
        return "دوام الذكر والاستغفار واللجوء إلى الله."
    return "العمل بما دلت عليه السنة النبوية والتمسك بهدي النبي ﷺ."


def fetch_json(url, timeout=12):
    try:
        res = requests.get(url, timeout=timeout)
        res.raise_for_status()
        return res.json()
    except Exception:
        return None


def surah_name(number):
    if 1 <= number <= len(SURAHS):
        return SURAHS[number - 1]
    return str(number)


def format_quran_quote(raw_text, header_bism=""):
    escaped = html.escape(raw_text.strip(), quote=False)
    bism_html = f"{html.escape(header_bism, quote=False)}\n\n" if header_bism else ""
    return f"<blockquote>{bism_html}﴿ {escaped} ﴾</blockquote>"


def format_hadith_quote(text, source, explanation):
    t_esc = html.escape(text, quote=False)
    s_esc = html.escape(source, quote=False)
    e_esc = html.escape(explanation, quote=False)
    return (
        "📜 <b>حديث نبوي </b>\n\n"
        f"<blockquote>{t_esc}</blockquote>\n\n"
        f"📚 <b>المصدر:</b> {s_esc}\n\n"
        f"💡 <b>الشرح:</b> {e_esc}"
    )


def load_platform_quran():
    global _QURAN_CACHE
    if _QURAN_CACHE is not None:
        return _QURAN_CACHE
    data = fetch_json(f"{PLATFORM}/api/v1/quran.json")
    surahs = None
    if isinstance(data, dict):
        d = data.get("data")
        if isinstance(d, dict) and isinstance(d.get("surahs"), list):
            surahs = d["surahs"]
        elif isinstance(d, list):
            surahs = d
    elif isinstance(data, list):
        surahs = data
    if surahs:
        _QURAN_CACHE = surahs
    return _QURAN_CACHE


def get_platform_surah_ayahs(surah_num):
    surahs = load_platform_quran()
    if surahs:
        for idx, sr in enumerate(surahs):
            s_id = sr.get("number") or sr.get("id") or (idx + 1)
            if int(s_id) == int(surah_num) and isinstance(sr.get("ayahs"), list):
                if len(sr["ayahs"]) > 0:
                    return sr["ayahs"]

    backup = fetch_json(f"{BACKUP_QURAN_API}/surah/{surah_num}/quran-uthmani")
    if backup and isinstance(backup.get("data"), dict):
        return backup["data"].get("ayahs") or []
    return []


def get_platform_random_ayah_item():
    surahs = load_platform_quran()
    if surahs:
        for _ in range(15):
            sr = random.choice(surahs)
            s_num = int(sr.get("number") or sr.get("id") or 1)
            ayahs = sr.get("ayahs") or []
            if not ayahs:
                continue
            ay = random.choice(ayahs)
            a_num = int(ay.get("numberInSurah") or ay.get("ayah") or ay.get("number") or 1)
            txt = ay.get("text") or ""
            if txt:
                return {"surah": s_num, "ayah": a_num, "text": txt}

    backup = fetch_json(f"{BACKUP_QURAN_API}/ayah/{random.randint(1, 6236)}/quran-uthmani")
    if backup and isinstance(backup.get("data"), dict):
        d = backup["data"]
        return {
            "surah": int(d["surah"]["number"]),
            "ayah": int(d["numberInSurah"]),
            "text": d["text"],
        }
    return None


def get_long_single_ayah():
    for _ in range(18):
        item = get_platform_random_ayah_item()
        if not item:
            continue
        surah = item["surah"]
        number = item["ayah"]
        text = item["text"]
        if number == 1 and surah not in (1, 9):
            text = strip_bismillah(text)
        clean_len = len(norm(text))
        if MIN_AYAH_CHARS <= clean_len <= 1200:
            return (
                "📖 <b>آية اليوم </b> 🍁\n\n"
                f"{format_quran_quote(text)}\n\n"
                f"📌 سورة {surah_name(surah)} — الآية ({number})"
            )
    return None


def get_merged_ayahs():
    for _ in range(12):
        surah_num = random.randint(1, 114)
        if surah_num in SHORT_SURAHS:
            continue
        ayahs = get_platform_surah_ayahs(surah_num)
        if len(ayahs) < 3:
            continue
        start_idx = random.randint(0, max(0, len(ayahs) - 3))
        merged_parts = []
        total_clean_len = 0
        start_num = int(ayahs[start_idx].get("numberInSurah") or ayahs[start_idx].get("ayah") or (start_idx + 1))
        end_num = start_num

        for offset, a in enumerate(ayahs[start_idx : start_idx + 5]):
            num = int(a.get("numberInSurah") or a.get("ayah") or (start_idx + offset + 1))
            txt = a.get("text") or ""
            if not txt:
                continue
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
    candidates = [random.choice(SHORT_SURAHS)] + [s for s in SHORT_SURAHS if s != SHORT_SURAHS[0]][:5]
    for surah_num in candidates:
        ayahs = get_platform_surah_ayahs(surah_num)
        if not ayahs:
            continue

        parts = []
        for idx, a in enumerate(ayahs):
            num = int(a.get("numberInSurah") or a.get("ayah") or (idx + 1))
            txt = a.get("text") or ""
            if not txt:
                continue
            if num == 1 and surah_num not in (1, 9):
                txt = strip_bismillah(txt)
            parts.append(f"{txt} ﴿{num}﴾")

        if not parts:
            continue

        body = " ".join(parts)
        header_bism = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ" if surah_num not in (1, 9) else ""
        return (
            f"📖 <b>سورة {surah_name(surah_num)} كاملة</b> 🌿\n\n"
            f"{format_quran_quote(body, header_bism)}"
        )
    return None


def get_quran_post(force_short_surah=False):
    if force_short_surah:
        return get_short_surah_post() or get_long_single_ayah() or get_merged_ayahs()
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


def fetch_hadith_from_book(edition_code):
    if edition_code not in _HADITH_BOOK_CACHE:
        payload = fetch_json(f"{BACKUP_HADITH_CDN}/{edition_code}.min.json", timeout=15)
        if not payload:
            payload = fetch_json(f"{BACKUP_HADITH_CDN}/{edition_code}.json", timeout=15)
        hadiths = payload.get("hadiths") if isinstance(payload, dict) else None
        if isinstance(hadiths, list) and hadiths:
            _HADITH_BOOK_CACHE[edition_code] = hadiths
        else:
            _HADITH_BOOK_CACHE[edition_code] = []

    pool = _HADITH_BOOK_CACHE.get(edition_code) or []
    for _ in range(18):
        item = random.choice(pool)
        raw_txt = str(item.get("text") or "").strip()
        clean_len = len(norm(raw_txt))
        if 25 <= clean_len <= 650:
            return clean_clean_hadith_text(raw_txt)
    return None


def get_hadith_post():
    weights = [x["weight"] for x in HADITH_EDITIONS_WEIGHTED]
    for _ in range(len(HADITH_EDITIONS_WEIGHTED) + 2):
        ed = random.choices(HADITH_EDITIONS_WEIGHTED, weights=weights, k=1)[0]
        clean_txt = fetch_hadith_from_book(ed["code"])
        if clean_txt:
            expl = summarize_hadith_benefit(clean_txt)
            return format_hadith_quote(clean_txt, ed["book"], expl)

    data = fetch_json(f"{PLATFORM}/api/v1/hadith.json")
    items = data.get("data") if isinstance(data, dict) else None
    if items:
        h = random.choice(items)
        clean_txt = clean_clean_hadith_text(h["text"])
        expl = h.get("explanation") or summarize_hadith_benefit(clean_txt)
        return format_hadith_quote(clean_txt, h["source"], expl)

    h = random.choice(HADITHS_FALLBACK)
    clean_txt = clean_clean_hadith_text(h["text"])
    expl = h.get("explanation") or summarize_hadith_benefit(clean_txt)
    return format_hadith_quote(clean_txt, h["source"], expl)


def generate_post():
    if POST_TYPE == "short_surah":
        res = get_quran_post(force_short_surah=True)
        if not res:
            raise RuntimeError("تعذر جلب السورة القصيرة كاملة من المصادر المتاحة.")
        return res
    if POST_TYPE == "ayah":
        return get_quran_post(force_short_surah=False) or get_hadith_post()
    if POST_TYPE == "hadith":
        return get_hadith_post()

    kind = random.choice(["ayah", "hadith"])
    if kind == "ayah":
        return get_quran_post(force_short_surah=False) or get_hadith_post()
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
    signature = f'🕌 <a href="{PLATFORM}">منصة الفتح</a>'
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
