import html
import io
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

import requests

BOT_TOKEN = os.environ.get("BOT_TOKEN")
POST_TYPE = (os.environ.get("POST_TYPE") or "random").strip().lower()
PLATFORM = "https://alfathplatform.vercel.app"
BACKUP_QURAN_API = "https://api.alquran.cloud/v1"
EVERYAYAH_BASE = "https://everyayah.com/data"

# قراء بصيغة SSSAAA.mp3 (مجلدات everyayah.com)
# يُختار قارئ عشوائياً في كل مرة، ويُتحقق من توفر ملفاته قبل النشر
RECITERS = [
    {"id": "Khalid_Jalil_128kbps", "name": "خالد الجليل"},
    {"id": "Abdurrahmaan_As-Sudais_192kbps", "name": "عبدالرحمن السديس"},
    {"id": "Yasser_Ad-Dussary_128kbps", "name": "ياسر الدوسري"},
    {"id": "Abdullah_Al-Mousa_128kbps", "name": "عبدالله الموسى"},
    {"id": "Maher_AlMuaiqly_128kbps", "name": "ماهر المعيقلي"},
    {"id": "Alafasy_128kbps", "name": "مشاري راشد العفاسي"},
    {"id": "Husary_128kbps", "name": "محمود خليل الحصري"},
    {"id": "Minshawy_Murattal_128kbps", "name": "محمد صديق المنشاوي"},
    {"id": "Abdul_Basit_Murattal_64kbps", "name": "عبدالباسط عبدالصمد"},
    {"id": "Abdullah_Matroud_128kbps", "name": "عبدالله المطرود"},
    {"id": "Abdullah_Basfar_192kbps", "name": "عبدالله بصفر"},
    {"id": "Saood_ash-Shuraym_128kbps", "name": "سعود الشريم"},
    {"id": "Ghamadi_40kbps", "name": "سعد الغامدي"},
    {"id": "Fares_Abbad_64kbps", "name": "فارس عباد"},
]

# مصادر الأحاديث المتنوعة
HADEETH_ENC_API = "https://hadeethenc.com/api/v1"
UMMAH_API = "https://ummahapi.com/api"
HADEETH_ENC_CATEGORIES = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
UMMAH_COLLECTIONS = [
    ("bukhari", "رواه البخاري"),
    ("muslim", "رواه مسلم"),
    ("tirmidhi", "رواه الترمذي"),
    ("abudawud", "رواه أبو داود"),
    ("nasai", "رواه النسائي"),
    ("ibnmajah", "رواه ابن ماجه"),
    ("nawawi40", "الأربعون النووية"),
]

CHANNELS_WITH_SOURCE = [
    "@VlP_2P",
    "@zz28r",
    "@A7s_AliAlaa",
    "@Nartaqee57",
    "@Auction_Elon",
    "@ahmedhskm",
    "@religious_channel00",
    "@hafzs207",
    "@azoza505 ", 
    "@affv0029VbB5nhMA89Mfn1g3E61P",
    "@r_s_2027 ", 
    " @ASG515OA",
    "NOORALQLOB",
    "@ISLAMSALAH2",
    "@PUREHEARTSO", 
]

CHANNELS_WITHOUT_SOURCE = [
    "@abcdefghiqklmnoprstu",
    "@NvgecQtEsP1lYTQ0",
]

SHORT_SURAHS = [
    1, 93, 94, 95, 97, 99, 100, 101, 102, 103, 104, 105, 106, 107,
    108, 109, 110, 111, 112, 113, 114,
]

SURAHS = [
    "الفاتحة", "البقرة", "آل عمران", "النساء", "المائدة", "الأنعام", "الأعراف", "الأنفال", "التوبة", "يونس", "هود", "يوسف",
    "الرعد", "إبراهيم", "الحجر", "النحل", "الإسراء", "الكهف", "مريم", "طه", "الأنبياء", "الحج", "المؤمنون", "النور", "الفرقان",
    "الشعراء", "النمل", "القصص", "العنكبوت", "الروم", "لقمان", "السجدة", "الأحزاب", "سبأ", "فاطر", "يس", "الصافات", "ص",
    "الزمر", "غافر", "فصلت", "الشورى", "الزخرف", "الدخان", "الجاثية", "الأحقاف", "محمد", "الفتح", "الحجرات", "ق", "الذاريات",
    "الطور", "النجم", "القمر", "الرحمن", "الواقعة", "الحديد", "المجادلة", "الحشر", "الممتحنة", "الصف", "الجمعة", "المنافقون",
    "التغابن", "الطلاق", "التحريم", "الملك", "القلم", "الحاقة", "المعارج", "نوح", "الجن", "المزمل", "المدثر", "القيامة", "الإنسان",
    "المرسلات", "النبأ", "النازعات", "عبس", "التكوير", "الانفطار", "المطففين", "الانشقاق", "البروج", "الطارق", "الأعلى", "الغاشية",
    "الفجر", "البلد", "الشمس", "الليل", "الضحى", "الشرح", "التين", "العلق", "القدر", "البينة", "الزلزلة", "العاديات", "القارعة",
    "التكاثر", "العصر", "الهمزة", "الفيل", "قريش", "الماعون", "الكوثر", "الكافرون", "النصر", "المسد", "الإخلاص", "الفلق", "الناس",
]

CLEAR_HADITHS_BANK = [
    {"text": "وَالَّذِي نَفْسِي بِيَدِهِ، لَتَأْمُرُنَّ بِالْمَعْرُوفِ، وَلَتَنْهَوُنَّ عَنِ الْمُنْكَرِ، أَوْ لَيُوشِكَنَّ اللَّهُ أَنْ يَبْعَثَ عَلَيْكُمْ عِقَابًا مِنْهُ، ثُمَّ تَدْعُونَهُ فَلَا يُسْتَجَابُ لَكُمْ", "source": "رواه الترمذي (2169)"},
    {"text": "اتَّقُوا الظُّلْمَ، فَإِنَّ الظُّلْمَ ظُلُمَاتٌ يَوْمَ الْقِيَامَةِ", "source": "رواه مسلم (2578)"},
    {"text": "أَلَا وَإِنَّ فِي الْجَسَدِ مُضْغَةً، إِذَا صَلَحَتْ صَلَحَ الْجَسَدُ كُلُّهُ، وَإِذَا فَسَدَتْ فَسَدَ الْجَسَدُ كُلُّهُ، أَلَا وَهِيَ الْقَلْبُ", "source": "متفق عليه"},
    {"text": "لَا يَدْخُلُ الْجَنَّةَ مَنْ كَانَ فِي قَلْبِهِ مِثْقَالُ ذَرَّةٍ مِنْ كِبْرٍ", "source": "رواه مسلم (91)"},
    {"text": "إِذَا ضُيِّعَتِ الْأَمَانَةُ فَانْتَظِرِ السَّاعَةَ", "source": "رواه البخاري (6496)"},
    {"text": "لَا تَقُومُ السَّاعَةُ حَتَّى يَكْثُرَ الْهَرْجُ. قَالُوا: وَمَا الْهَرْجُ؟ قَالَ: الْقَتْلُ الْقَتْلُ", "source": "متفق عليه"},
    {"text": "لَا يَدْخُلُ الْجَنَّةَ نَمَّامٌ", "source": "متفق عليه"},
    {"text": "مَنْ كَانَ يُؤْمِنُ بِاللَّهِ وَالْيَوْمِ الْآخِرِ فَلْيَقُلْ خَيْرًا أَوْ لِيَصْمُتْ", "source": "متفق عليه"},
    {"text": "إِنَّ الْمُفْلِسَ مِنْ أُمَّتِي يَأْتِي يَوْمَ الْقِيَامَةِ بِصَلَاةٍ وَصِيَامٍ وَزَكَاةٍ، وَيَأْتِي قَدْ شَتَمَ هَذَا، وَقَذَفَ هَذَا، وَأَكَلَ مَالَ هَذَا...", "source": "رواه مسلم (2581)"},
    {"text": "الْعِبَادَةُ فِي الْهَرْجِ كَهِجْرَةٍ إِلَيَّ", "source": "رواه مسلم (2948)"},
    {"text": "إِنَّ اللَّهَ يَبْسُطُ يَدَهُ بِاللَّيْلِ لِيَتُوبَ مُسِيءُ النَّهَارِ، وَيَبْسُطُ يَدَهُ بِالنَّهَارِ لِيَتُوبَ مُسِيءُ اللَّيْلِ", "source": "رواه مسلم (2759)"},
    {"text": "إِذَا مَاتَ الْإِنْسَانُ انْقَطَعَ عَنْهُ عَمَلُهُ إِلَّا مِنْ ثَلَاثَةٍ: إِلَّا مِنْ صَدَقَةٍ جَارِيَةٍ، أَوْ عِلْمٍ يُنْتَفَعُ بِهِ، أَوْ وَلَدٍ صَالِحٍ يَدْعُو لَهُ", "source": "رواه مسلم (1631)"},
    {"text": "مَنْ كَانَتِ الْآخِرَةُ هَمَّهُ، جَعَلَ اللَّهُ غِنَاهُ فِي قَلْبِهِ، وَجَمَعَ لَهُ شَمْلَهُ، وَأَتَتْهُ الدُّنْيَا وَهِيَ رَاغِمَةٌ", "source": "رواه الترمذي (2465)"},
    {"text": "اتَّقُوا النَّارَ وَلَوْ بِشِقِّ تَمْرَةٍ", "source": "متفق عليه"},
    {"text": "فَوَاللَّهِ مَا الْفَقْرَ أَخْشَى عَلَيْكُمْ، وَلَكِنِّي أَخْشَى أَنْ تُبْسَطَ عَلَيْكُمُ الدُّنْيَا كَمَا بُسِطَتْ عَلَى مَنْ كَانَ قَبْلَكُمْ، فَتَنَافَسُوهَا كَمَا تَنَافَسُوهَا، وَتُهْلِكَكُمْ كَمَا أَهْلَكَتْهُمْ", "source": "متفق عليه"},
    {"text": "حَقُّ اللَّهِ عَلَى الْعِبَادِ أَنْ يَعْبُدُوهُ وَلَا يُشْرِكُوا بِهِ شَيْئًا", "source": "متفق عليه"},
    {"text": "إِيَّاكُمْ وَالْكَذِبَ، فَإِنَّ الْكَذِبَ يَهْدِي إِلَى الْفُجُورِ، وَإِنَّ الْفُجُورَ يَهْدِي إِلَى النَّارِ", "source": "متفق عليه"},
    {"text": "كُلُّ الْمُسْلِمِ عَلَى الْمُسْلِمِ حَرَامٌ: دَمُهُ وَمَالُهُ وَعِرْضُهُ", "source": "رواه مسلم (2564)"},
    {"text": "لَا تَزُولُ قَدَمَا عَبْدٍ يَوْمَ الْقِيَامَةِ حَتَّى يُسْأَلَ عَنْ عُمُرِهِ فِيمَا أَفْنَاهُ، وَعَنْ عِلْمِهِ فِيمَ فَعَلَ، وَعَنْ مَالِهِ مِنْ أَيْنَ اكْتَسَبَهُ وَفِيمَ أَنْفَقَهُ، وَعَنْ جِسْمِهِ فِيمَ أَبْلَاهُ", "source": "رواه الترمذي (2417)"},
    {"text": "مَنْ مَاتَ وَهُوَ يَعْلَمُ أَنَّهُ لَا إِلَهَ إِلَّا اللَّهُ دَخَلَ الْجَنَّةَ", "source": "رواه مسلم (26)"},
    {"text": "إنما الأعمالُ بالنيات، وإنما لكل امرئ ما نوى", "source": "رواه البخاري ومسلم"},
    {"text": "لا يؤمن أحدكم حتى يحب لأخيه ما يحب لنفسه", "source": "رواه البخاري ومسلم"},
    {"text": "المسلم من سلم المسلمون من لسانه ويده", "source": "رواه البخاري ومسلم"},
    {"text": "الكلمة الطيبة صدقة", "source": "رواه البخاري"},
    {"text": "خيركم من تعلم القرآن وعلمه", "source": "رواه البخاري"},
    {"text": "من يرد الله به خيراً يفقهه في الدين", "source": "رواه البخاري ومسلم"},
    {"text": "إن الله رفيق يحب الرفق في الأمر كله", "source": "رواه البخاري ومسلم"},
    {"text": "كلمتان خفيفتان على اللسان، ثقيلتان في الميزان، حبيبتان إلى الرحمن: سبحان الله وبحمده، سبحان الله العظيم", "source": "رواه البخاري ومسلم"},
    {"text": "من صلى عليّ صلاة صلى الله عليه بها عشراً", "source": "رواه مسلم"},
    {"text": "من دل على خير فله مثل أجر فاعله", "source": "رواه مسلم"},
    {"text": "أحب الأعمال إلى الله أدومها وإن قل", "source": "رواه البخاري ومسلم"},
    {"text": "يسروا ولا تعسروا، وبشروا ولا تنفروا", "source": "رواه البخاري ومسلم"},
    {"text": "الطهور شطر الإيمان، والحمد لله تملأ الميزان", "source": "رواه مسلم"},
    {"text": "من سلك طريقاً يلتمس فيه علماً سهل الله له به طريقاً إلى الجنة", "source": "رواه مسلم"},
    {"text": "أنا وكافل اليتيم في الجنة هكذا، وأشار بالسبابة والوسطى", "source": "رواه البخاري"},
]

BISMILLAH = "بسم الله الرحمن الرحيم"
MIN_AYAH_CHARS = 75
MIN_MERGED_CHARS = 95

_QURAN_CACHE = None
_ENC_CATEGORY_IDS_CACHE = {}


def norm(text):
    text = re.sub(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]", "", text)
    text = text.replace("ٱ", "ا").replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    return text.replace("ة", "ه").replace("ى", "ي").strip()


def strip_bismillah(text):
    words = text.split()
    if len(words) > 4 and norm(" ".join(words[:4])) == BISMILLAH:
        return " ".join(words[4:])
    return text


def strip_isnad_prefix(text):
    t = text.strip()
    if re.match(r"^(حَدَّثَنَا|حدثنا|أَخْبَرَنَا|اخبرنا|حَدَّثَنِي|حدثني|أَخْبَرَنِي|اخبرني)\b", t):
        m = re.search(
            r"(?:قَالَ\s*رَسُولُ\s*اللَّهِ\s*(?:ﷺ|صلى\s*الله\s*عليه\s*وسلم)?\s*:?|أَنَّ\s*رَسُولَ\s*اللَّهِ\s*(?:ﷺ|صلى\s*الله\s*عليه\s*وسلم)?\s*قَالَ\s*:?)\s*",
            t,
        )
        if m and len(t) - m.end() >= 25:
            t = t[m.end():].strip()
    return t


def clean_clear_hadith_text(raw):
    t = str(raw or "").strip()
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"\u200f", "", t)
    t = strip_isnad_prefix(t)
    t = re.sub(r"\s*[.،]\s*[.،]+", "، ", t)
    t = re.sub(r"\s*،\s*،", "،", t)
    t = re.sub(r"\s*\.\s*\.", ".", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = t.strip('"«»').strip()
    return f"«{t}»"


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


def build_ayah_audio_url(reciter_id, surah_num, ayah_num):
    return f"{EVERYAYAH_BASE}/{reciter_id}/{int(surah_num):03d}{int(ayah_num):03d}.mp3"


def verify_audio_url(url, timeout=10):
    try:
        res = requests.head(url, timeout=timeout, allow_redirects=True)
        if res.status_code == 200:
            return True
        if res.status_code in (405, 403):
            get_res = requests.get(url, timeout=timeout, stream=True, headers={"Range": "bytes=0-1024"})
            ok = get_res.status_code in (200, 206) and len(get_res.content) > 0
            get_res.close()
            return ok
        return False
    except Exception:
        return False


def choose_working_reciter(ayah_refs):
    pool = list(RECITERS)
    random.shuffle(pool)
    for rec in pool:
        if not ayah_refs:
            return rec
        sample_refs = ayah_refs if len(ayah_refs) <= 3 else [ayah_refs[0], ayah_refs[-1]]
        if all(verify_audio_url(build_ayah_audio_url(rec["id"], s, a)) for s, a in sample_refs):
            return rec
    return None


def download_audio_bytes(url, timeout=20):
    try:
        res = requests.get(url, timeout=timeout)
        res.raise_for_status()
        if res.content and len(res.content) > 512:
            return res.content
        return None
    except Exception:
        return None


def merge_mp3_chunks_with_ffmpeg(mp3_chunks):
    """يدمج عدة مقاطع MP3 في ملف MP3 واحد متصل باستخدام ffmpeg إذا كان متاحاً."""
    if not mp3_chunks:
        return None
    if len(mp3_chunks) == 1:
        return mp3_chunks[0]

    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        return None

    with tempfile.TemporaryDirectory() as tmpdir:
        list_path = os.path.join(tmpdir, "inputs.txt")
        out_path = os.path.join(tmpdir, "merged.mp3")
        input_files = []

        for i, chunk in enumerate(mp3_chunks):
            part_path = os.path.join(tmpdir, f"part_{i:03d}.mp3")
            with open(part_path, "wb") as f:
                f.write(chunk)
            input_files.append(part_path)

        with open(list_path, "w", encoding="utf-8") as lf:
            for p in input_files:
                safe_p = p.replace("'", "'\\''")
                lf.write(f"file '{safe_p}'\n")

        cmd = [
            ffmpeg_bin,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", list_path,
            "-c", "copy",
            out_path,
        ]
        try:
            proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=45)
            if proc.returncode == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 512:
                with open(out_path, "rb") as out_f:
                    return out_f.read()
        except Exception:
            return None
    return None


def format_quran_quote(raw_text):
    """نص قرآني داخل إطار الاقتباس، من اليمين."""
    escaped = html.escape(raw_text.strip(), quote=False)
    return f"<blockquote>{escaped}</blockquote>"


def rtl_ayah(txt, num):
    """آية واحدة مع رقمها، بعلامة اتجاه يمين-يسار لتفادي الفراغ."""
    return f"\u200f{txt} ﴿{num}﴾"


def format_hadith_quote(text, source):
    t_esc = html.escape(text, quote=False)
    s_esc = html.escape(source, quote=False)
    return (
        "📜 <b>حديث نبوي</b>\n\n"
        f"<blockquote>{t_esc}</blockquote>\n\n"
        f"📚 <b>المصدر:</b> {s_esc}"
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
        if MIN_AYAH_CHARS <= clean_len <= 900:
            body = (
                "📖 <b>آية اليوم</b> 🍁\n\n"
                f"{format_quran_quote(rtl_ayah(text, number))}\n\n"
                f"📌 سورة {surah_name(surah)} — الآية ({number})"
            )
            return {
                "kind": "ayah",
                "body": body,
                "ayah_refs": [(surah, number)],
                "label": f"سورة {surah_name(surah)} - الآية {number}",
            }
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
        ayah_refs = []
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
            merged_parts.append(rtl_ayah(txt, num))
            ayah_refs.append((surah_num, num))
            total_clean_len += len(norm(txt))
            end_num = num
            if total_clean_len >= MIN_MERGED_CHARS and len(merged_parts) >= 2:
                if total_clean_len >= 130 or len(merged_parts) >= 4:
                    break

        if MIN_MERGED_CHARS <= total_clean_len <= 800 and end_num > start_num:
            combined = " ".join(merged_parts)
            body = (
                "📖 <b>آيات بيّنات</b> 🍁\n\n"
                f"{format_quran_quote(combined)}\n\n"
                f"📌 سورة {surah_name(surah_num)} — الآيات ({start_num} - {end_num})"
            )
            return {
                "kind": "merged_ayahs",
                "body": body,
                "ayah_refs": ayah_refs,
                "label": f"سورة {surah_name(surah_num)} ({start_num}-{end_num})",
            }
    return None


def get_short_surah_post():
    candidates = [random.choice(SHORT_SURAHS)] + [s for s in SHORT_SURAHS if s != SHORT_SURAHS[0]][:5]
    for surah_num in candidates:
        ayahs = get_platform_surah_ayahs(surah_num)
        if not ayahs:
            continue

        parts = []
        ayah_refs = []
        for idx, a in enumerate(ayahs):
            num = int(a.get("numberInSurah") or a.get("ayah") or (idx + 1))
            txt = a.get("text") or ""
            if not txt:
                continue
            if num == 1 and surah_num not in (1, 9):
                txt = strip_bismillah(txt)
            parts.append(rtl_ayah(txt, num))
            ayah_refs.append((surah_num, num))

        if not parts:
            continue

        body_quote = " ".join(parts)
        bism_line = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"
        head = f"📖 <b>سورة {surah_name(surah_num)} كاملة</b> 🌿\n\n"
        if surah_num not in (1, 9):
            head += f"{html.escape(bism_line, quote=False)}\n\n"
        body = head + format_quran_quote(body_quote)
        return {
            "kind": "short_surah",
            "body": body,
            "ayah_refs": ayah_refs,
            "surah_num": surah_num,
            "label": f"سورة {surah_name(surah_num)} كاملة",
        }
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


def fetch_hadith_hadeethenc():
    cat_id = random.choice(HADEETH_ENC_CATEGORIES)
    if cat_id not in _ENC_CATEGORY_IDS_CACHE:
        listing = fetch_json(
            f"{HADEETH_ENC_API}/hadeeths/list/?language=ar&category_id={cat_id}&page=1&per_page=30",
            timeout=10,
        )
        items = listing.get("data") if isinstance(listing, dict) else None
        ids = [x.get("id") for x in items if isinstance(x, dict) and x.get("id")] if isinstance(items, list) else []
        _ENC_CATEGORY_IDS_CACHE[cat_id] = ids

    ids_pool = _ENC_CATEGORY_IDS_CACHE.get(cat_id) or []
    if not ids_pool:
        return None

    for _ in range(4):
        h_id = random.choice(ids_pool)
        detail = fetch_json(f"{HADEETH_ENC_API}/hadeeths/one/?language=ar&id={h_id}", timeout=10)
        if not isinstance(detail, dict):
            continue
        raw_txt = str(detail.get("hadeeth") or "").strip()
        if 25 <= len(norm(raw_txt)) <= 650:
            attribution = str(detail.get("attribution") or "").strip()
            grade = str(detail.get("grade") or "").strip()
            source = attribution or "موسوعة الأحاديث النبوية"
            if grade:
                source = f"{source} ({grade})"
            return {
                "text": clean_clear_hadith_text(raw_txt),
                "source": source,
            }
    return None


def fetch_hadith_ummah_api():
    col_code, col_label = random.choice(UMMAH_COLLECTIONS)
    data = fetch_json(f"{UMMAH_API}/hadith/random?collection={col_code}", timeout=10)
    payload = data.get("data") if isinstance(data, dict) else None
    if not isinstance(payload, dict):
        return None

    raw_txt = str(
        payload.get("hadith_arabic")
        or payload.get("arabic")
        or payload.get("text_ar")
        or ""
    ).strip()
    if not raw_txt or not (25 <= len(norm(raw_txt)) <= 650):
        return None

    num = payload.get("hadith_number") or payload.get("number")
    source = col_label if not num else f"{col_label} ({num})"
    return {
        "text": clean_clear_hadith_text(raw_txt),
        "source": source,
    }


def fetch_hadith_curated_bank():
    h = random.choice(CLEAR_HADITHS_BANK)
    return {
        "text": clean_clear_hadith_text(h["text"]),
        "source": h["source"],
    }


def get_hadith_post():
    providers = [
        ("hadeethenc", fetch_hadith_hadeethenc),
        ("ummah_api", fetch_hadith_ummah_api),
        ("curated_bank", fetch_hadith_curated_bank),
    ]
    random.shuffle(providers)

    for name, fn in providers:
        try:
            item = fn()
            if item and item.get("text"):
                print(f"🔀 مصدر الحديث المختار: {name}")
                body = format_hadith_quote(item["text"], item["source"])
                return {"kind": "hadith", "body": body}
        except Exception:
            continue

    fallback = fetch_hadith_curated_bank()
    body = format_hadith_quote(fallback["text"], fallback["source"])
    return {"kind": "hadith", "body": body}


def prepare_quran_audios(ayah_refs, kind="ayah", surah_num=None):
    """
    يجهّز مقطعاً صوتياً واحداً فقط:
    - آية واحدة: صوت الآية.
    - آيات متتالية أو سورة كاملة: يتم دمج مقاطعها في ملف واحد (ffmpeg).
    إذا تعذر الدمج يرجع قائمة فارغة، فيُنشر النص وحده ولا يُرسل مقاطع متفرقة.
    """
    if not ayah_refs:
        return None, []
    reciter = choose_working_reciter(ayah_refs)
    if not reciter:
        return None, []

    chunks = []
    for s_num, a_num in ayah_refs:
        url = build_ayah_audio_url(reciter["id"], s_num, a_num)
        content = download_audio_bytes(url)
        if not content:
            return None, []
        chunks.append(content)

    if len(chunks) == 1:
        merged = chunks[0]
    else:
        merged = merge_mp3_chunks_with_ffmpeg(chunks)
        if not merged:
            print("⚠️ تعذر دمج المقاطع الصوتية (تأكد من تثبيت ffmpeg)؛ سيتم نشر النص فقط.")
            return None, []

    first_s, first_a = ayah_refs[0]
    last_s, last_a = ayah_refs[-1]
    if kind == "short_surah":
        s_id = int(surah_num or first_s)
        title = f"سورة {surah_name(s_id)} كاملة"
        fname = f"surah_{s_id:03d}_{reciter['id']}.mp3"
    elif len(ayah_refs) == 1:
        title = f"سورة {surah_name(first_s)} - الآية {first_a}"
        fname = f"{first_s:03d}_{first_a:03d}_{reciter['id']}.mp3"
    else:
        title = f"سورة {surah_name(first_s)} ({first_a}-{last_a})"
        fname = f"{first_s:03d}_{first_a:03d}-{last_a:03d}_{reciter['id']}.mp3"

    return reciter, [{
        "filename": fname,
        "content": merged,
        "title": title,
        "performer": reciter["name"],
    }]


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


def send_message(base_url, chat, message):
    url = f"{base_url}/sendMessage"
    payload = {
        "chat_id": chat,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    res = requests.post(url, json=payload, timeout=15).json()
    if not res.get("ok") and res.get("error_code") == 429:
        time.sleep(min(res.get("parameters", {}).get("retry_after", 3), 30))
        res = requests.post(url, json=payload, timeout=15).json()
    return res


def send_audio_file(base_url, chat, audio_item, caption=""):
    url = f"{base_url}/sendAudio"
    data = {
        "chat_id": str(chat),
        "title": audio_item["title"],
        "performer": audio_item["performer"],
        "parse_mode": "HTML",
    }
    if caption:
        data["caption"] = caption
    files = {
        "audio": (audio_item["filename"], io.BytesIO(audio_item["content"]), "audio/mpeg"),
    }
    res = requests.post(url, data=data, files=files, timeout=30).json()
    if not res.get("ok") and res.get("error_code") == 429:
        time.sleep(min(res.get("parameters", {}).get("retry_after", 3), 30))
        files["audio"] = (audio_item["filename"], io.BytesIO(audio_item["content"]), "audio/mpeg")
        res = requests.post(url, data=data, files=files, timeout=30).json()
    return res


def deliver(base_url, chat, text, audio_items):
    """
    يرسل الرسالة كرسالة واحدة:
    - إذا فيه مقطع صوتي: يُرسل الصوت والنص معاً (النص هو التعليق على الصوت).
    - إذا النص أطول من حد تعليق تيليجرام (1024 حرف): يُرسل الصوت مع عنوانه، ثم النص.
    - بدون صوت: نص عادي.
    """
    if not audio_items:
        return send_message(base_url, chat, text)
    item = audio_items[0]
    if len(text) <= 1024:
        return send_audio_file(base_url, chat, item, caption=text)
    short_cap = f"🎧 {html.escape(item['title'])} — {html.escape(item['performer'])}"
    res = send_audio_file(base_url, chat, item, caption=short_cap)
    if res.get("ok"):
        send_message(base_url, chat, text)
    return res


def broadcast():
    if not BOT_TOKEN:
        print("خطأ: لم يتم العثور على BOT_TOKEN في المتغيرات البيئية.")
        sys.exit(1)

    with_source, without_source = load_channels()
    if not with_source and not without_source:
        print("خطأ: لا توجد قنوات في CHANNELS_WITH_SOURCE أو CHANNELS_WITHOUT_SOURCE.")
        sys.exit(1)

    post_obj = generate_post()
    base_post = post_obj["body"]

    reciter = None
    audio_items = []
    if post_obj.get("kind") in ("ayah", "merged_ayahs", "short_surah"):
        reciter, audio_items = prepare_quran_audios(
            post_obj.get("ayah_refs") or [],
            kind=post_obj.get("kind"),
            surah_num=post_obj.get("surah_num"),
        )
        if reciter and audio_items:
            print(f"🎙️ القارئ المختار: {reciter['name']} ({len(audio_items)} مقطع صوتي)")
            base_post += f"\n🎙️ <b>القارئ:</b> {html.escape(reciter['name'])}"
        else:
            print("⚠️ تعذر تحضير الصوت بصيغة السورة الكاملة؛ سيتم نشر النص القرآني فقط.")

    signature = f'🕌 <a href="{PLATFORM}">منصة الفتح</a>'
    msg_with_source = f"{base_post}\n\n---\n{signature}"
    msg_without_source = base_post

    base_url = f"https://api.telegram.org/bot{BOT_TOKEN}"
    success_count = 0
    total_targets = len(with_source) + len(without_source)

    for chat in with_source:
        try:
            res = deliver(base_url, chat, msg_with_source, audio_items)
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
            res = deliver(base_url, chat, msg_without_source, audio_items)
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
