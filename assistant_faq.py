"""Instant (fixed) answers and language detection for the RetinoScan AI assistant.

Fixed answers are returned immediately without calling Gemini, in English or Kannada.
"""

from __future__ import annotations

import re

KANNADA_RE = re.compile(r"[ಀ-೿]")

# Romanised Kannada ("Kanglish") words that signal the user wants Kannada
KANGLISH_WORDS = {
    "enu", "yenu", "endarenu", "endarenu?", "endrenu", "andarenu", "andrenu", "bagge", "heli", "helu",
    "namaskara", "namaskaara", "hegide", "hege", "yaake", "yake", "kannu", "kannina", "roga", "kayile",
    "kaayile", "nanage", "nimma", "maadi", "beku", "illa", "ide", "kannadadalli", "kannadalli",
}

# ---- explicit language switch requests ------------------------------------
_TO_KANNADA = re.compile(
    r"(in\s+kannada|kannada\s+(please|pls|plz|language|alli|dalli)|speak\s+kannada|reply\s+in\s+kannada|"
    r"switch\s+to\s+kannada|change\s+to\s+kannada|kannadadalli|kannadalli|ಕನ್ನಡದಲ್ಲಿ|ಕನ್ನಡಕ್ಕೆ|ಕನ್ನಡ\s*ಭಾಷೆ|^kannada$|^ಕನ್ನಡ$)",
    re.IGNORECASE,
)
_TO_ENGLISH = re.compile(
    r"(in\s+english|english\s+(please|pls|plz|language|alli|dalli)|speak\s+english|reply\s+in\s+english|"
    r"switch\s+to\s+english|change\s+to\s+english|englishalli|ಇಂಗ್ಲಿಷ್‌?ನಲ್ಲಿ|ಇಂಗ್ಲೀಷ್‌?ನಲ್ಲಿ|ಇಂಗ್ಲಿಷ್‌?ಗೆ|"
    r"ಆಂಗ್ಲ\s*ಭಾಷೆ(ಯಲ್ಲಿ)?|^english$|^ಇಂಗ್ಲಿಷ್$)",
    re.IGNORECASE,
)


def requested_language(text: str) -> str | None:
    """'kn' / 'en' if the user explicitly asks for a language, else None."""
    t = text.strip().lower()
    if _TO_KANNADA.search(t):
        return "kn"
    if _TO_ENGLISH.search(t):
        return "en"
    return None


def strip_language_request(text: str) -> str:
    t = _TO_KANNADA.sub(" ", text)
    t = _TO_ENGLISH.sub(" ", t)
    t = re.sub(r"\b(please|pls|plz|reply|answer|tell|explain|switch|change|to|speak|me|now|from|language)\b", " ", t, flags=re.IGNORECASE)
    t = re.sub(r"(ಹೇಳಿ|ಹೇಳು|ಮಾತನಾಡಿ|ಮಾತಾಡಿ|ಉತ್ತರಿಸಿ|ಉತ್ತರ\s*ಕೊಡಿ|ದಯವಿಟ್ಟು|ಈಗ|ಇನ್ನು\s*ಮುಂದೆ|heli|helu|maatadi|matadi)", " ", t)
    return re.sub(r"\s+", " ", t).strip(" ,.?!")


def detect_language(text: str) -> str:
    """'kn' if the text is Kannada script or Kanglish, else 'en'."""
    if len(KANNADA_RE.findall(text)) >= 2:
        return "kn"
    words = set(re.findall(r"[a-z]+", text.lower()))
    if words & KANGLISH_WORDS:
        return "kn"
    return "en"


SWITCH_REPLY = {
    "kn": "✅ ಸರಿ! ಇನ್ನು ಮುಂದೆ ನಾನು **ಕನ್ನಡದಲ್ಲಿ** ಉತ್ತರಿಸುತ್ತೇನೆ. ಕಣ್ಣಿನ ಆರೋಗ್ಯದ ಬಗ್ಗೆ ಏನು ಬೇಕಾದರೂ ಕೇಳಿ.",
    "en": "✅ Sure! From now on I will reply in **English**. Ask me anything about eye health.",
}

# ---- fixed answers ---------------------------------------------------------
FAQ = {
    "greeting": {
        "en": """👋 **Hello! I'm RetinoScan AI**, your eye-health assistant.

**I can help you with:**
- Information about **39 eye conditions** (retina, optic nerve, front of the eye and eyelids): symptoms, causes and treatment
- Explaining your scan result from the **Predict** page
- Eye-care tips and when to see a doctor

Ask me in **English** or **ಕನ್ನಡ**. Type your question or tap 🎤 to speak.""",
        "kn": """👋 **ನಮಸ್ಕಾರ! ನಾನು RetinoScan AI**, ನಿಮ್ಮ ಕಣ್ಣಿನ ಆರೋಗ್ಯ ಸಹಾಯಕ.

**ನಾನು ಇವುಗಳಲ್ಲಿ ಸಹಾಯ ಮಾಡಬಲ್ಲೆ:**
- **39 ಕಣ್ಣಿನ ಸ್ಥಿತಿಗಳ** (ರೆಟಿನಾ, ಆಪ್ಟಿಕ್ ನರ, ಕಣ್ಣಿನ ಮುಂಭಾಗ ಮತ್ತು ರೆಪ್ಪೆಗಳು) ಮಾಹಿತಿ: ಲಕ್ಷಣಗಳು, ಕಾರಣಗಳು ಮತ್ತು ಚಿಕಿತ್ಸೆ
- **Predict** ಪುಟದಲ್ಲಿನ ನಿಮ್ಮ ಸ್ಕ್ಯಾನ್ ಫಲಿತಾಂಶದ ವಿವರಣೆ
- ಕಣ್ಣಿನ ಆರೈಕೆಯ ಸಲಹೆಗಳು ಮತ್ತು ವೈದ್ಯರನ್ನು ಯಾವಾಗ ಭೇಟಿ ಮಾಡಬೇಕು

**ಇಂಗ್ಲಿಷ್** ಅಥವಾ **ಕನ್ನಡದಲ್ಲಿ** ಕೇಳಿ. ಪ್ರಶ್ನೆಯನ್ನು ಟೈಪ್ ಮಾಡಿ ಅಥವಾ 🎤 ಒತ್ತಿ ಮಾತನಾಡಿ.""",
    },
    "macular_edema": {
        "en": """**Macular Edema** is swelling of the **macula**, the small central part of the retina that gives sharp, detailed vision. It happens when fluid leaks from damaged blood vessels into the retina.

**Common causes**
- Diabetes (Diabetic Macular Edema, DME)
- Retinal Vein Occlusion (RVO)
- Eye surgery or inflammation (uveitis)
- Wet Age-related Macular Degeneration (AMD)

**Symptoms**
- Blurred or wavy central vision
- Colours look faded or washed out
- Difficulty reading or recognising faces

**Diagnosis:** OCT scan (shows retinal thickening and fluid), dilated fundus examination, fluorescein angiography.

**Treatment**
- Anti-VEGF injections into the eye
- Steroid injections or implants
- Laser treatment
- Good control of blood sugar and blood pressure

👨‍⚕️ Please consult an ophthalmologist for proper diagnosis and treatment.""",
        "kn": """**ಮ್ಯಾಕ್ಯುಲರ್ ಎಡಿಮಾ (Macular Edema)** ಎಂದರೆ ರೆಟಿನಾದ ಮಧ್ಯಭಾಗವಾದ **ಮ್ಯಾಕ್ಯುಲಾ (Macula)** ಊದಿಕೊಳ್ಳುವುದು. ಸ್ಪಷ್ಟವಾದ ಮಧ್ಯದ ದೃಷ್ಟಿಗೆ ಮ್ಯಾಕ್ಯುಲಾ ಕಾರಣ. ಹಾನಿಗೊಳಗಾದ ರಕ್ತನಾಳಗಳಿಂದ ದ್ರವ ಸೋರಿಕೆಯಾದಾಗ ಇದು ಉಂಟಾಗುತ್ತದೆ.

**ಸಾಮಾನ್ಯ ಕಾರಣಗಳು**
- ಮಧುಮೇಹ (Diabetic Macular Edema, DME)
- ರೆಟಿನಲ್ ವೇನ್ ಅಕ್ಲೂಷನ್ (RVO)
- ಕಣ್ಣಿನ ಶಸ್ತ್ರಚಿಕಿತ್ಸೆ ಅಥವಾ ಉರಿಯೂತ (Uveitis)
- ವೆಟ್ ಏಜ್-ರಿಲೇಟೆಡ್ ಮ್ಯಾಕ್ಯುಲರ್ ಡಿಜೆನರೇಶನ್ (Wet AMD)

**ಲಕ್ಷಣಗಳು**
- ಮಧ್ಯದ ದೃಷ್ಟಿ ಮಸುಕಾಗುವುದು ಅಥವಾ ಅಲೆಅಲೆಯಾಗಿ ಕಾಣುವುದು
- ಬಣ್ಣಗಳು ಮಂದವಾಗಿ ಕಾಣುವುದು
- ಓದಲು ಅಥವಾ ಮುಖಗಳನ್ನು ಗುರುತಿಸಲು ಕಷ್ಟವಾಗುವುದು

**ಪತ್ತೆ ಮಾಡುವ ವಿಧಾನ:** OCT ಸ್ಕ್ಯಾನ್, ಫಂಡಸ್ ಪರೀಕ್ಷೆ, ಫ್ಲೋರೆಸಿನ್ ಆಂಜಿಯೋಗ್ರಫಿ (Fluorescein Angiography).

**ಚಿಕಿತ್ಸೆ**
- ಕಣ್ಣಿಗೆ ಆಂಟಿ-VEGF ಚುಚ್ಚುಮದ್ದು (Anti-VEGF injections)
- ಸ್ಟೀರಾಯ್ಡ್ ಚುಚ್ಚುಮದ್ದು ಅಥವಾ ಇಂಪ್ಲಾಂಟ್
- ಲೇಸರ್ ಚಿಕಿತ್ಸೆ
- ರಕ್ತದ ಸಕ್ಕರೆ ಮತ್ತು ರಕ್ತದೊತ್ತಡದ ಉತ್ತಮ ನಿಯಂತ್ರಣ

👨‍⚕️ ಸರಿಯಾದ ರೋಗನಿರ್ಣಯ ಮತ್ತು ಚಿಕಿತ್ಸೆಗಾಗಿ ದಯವಿಟ್ಟು ನೇತ್ರತಜ್ಞರನ್ನು (Ophthalmologist) ಸಂಪರ್ಕಿಸಿ.""",
    },
    "eye_diseases": {
        "en": """**Eye diseases** are conditions that affect any part of the eye (cornea, lens, retina, macula or optic nerve) and can blur, distort or permanently damage vision. Many retinal diseases cause **no pain in the early stages**, so regular eye check-ups are very important.

**Main groups (covered by this system)**
- **Retina and macula:** Diabetic Retinopathy, AMD, Macular Edema, DME, Macular Hole, CNV, CSC, ERM, VMT
- **Blood vessels:** Retinal Vein Occlusion, Hypertensive Retinopathy
- **Optic nerve:** Glaucoma, Optic Neuritis, Papilledema, Optic Disc Drusen
- **Structural or inherited:** Retinal Detachment, Retinitis Pigmentosa, Retinoschisis, Myopic Macular Degeneration
- **Infection or tumour:** Ocular Toxoplasmosis, Acute Retinal Necrosis, Choroidal Melanoma
- **Front of the eye and eyelids:** Cataract, Corneal Ulcer, Pterygium, Pinguecula, Subconjunctival Hemorrhage, Arcus Senilis, Heterochromia, Iris Coloboma, Leukocoria, Blepharitis, Stye, Chalazion, Ptosis, Entropion, Ectropion

**Warning signs:** blurred or wavy vision, flashes of light, many new floaters, a dark curtain or shadow, loss of side vision, eye pain.

**Prevention:** a yearly eye examination (especially for diabetics and people over 40), control of blood sugar and blood pressure, UV protection, and no smoking.

👨‍⚕️ Any sudden change in vision needs an eye doctor immediately.""",
        "kn": """**ಕಣ್ಣಿನ ಕಾಯಿಲೆಗಳು (Eye diseases)** ಎಂದರೆ ಕಣ್ಣಿನ ಯಾವುದೇ ಭಾಗಕ್ಕೆ (ಕಾರ್ನಿಯಾ, ಲೆನ್ಸ್, ರೆಟಿನಾ, ಮ್ಯಾಕ್ಯುಲಾ ಅಥವಾ ಆಪ್ಟಿಕ್ ನರ) ತೊಂದರೆ ಉಂಟುಮಾಡಿ, ದೃಷ್ಟಿಯನ್ನು ಮಸುಕುಗೊಳಿಸುವ ಅಥವಾ ಶಾಶ್ವತವಾಗಿ ಹಾನಿ ಮಾಡುವ ಸ್ಥಿತಿಗಳು. ಅನೇಕ ರೆಟಿನಾ ಕಾಯಿಲೆಗಳು **ಆರಂಭದಲ್ಲಿ ನೋವು ಉಂಟುಮಾಡುವುದಿಲ್ಲ**, ಆದ್ದರಿಂದ ನಿಯಮಿತ ಕಣ್ಣಿನ ಪರೀಕ್ಷೆ ಬಹಳ ಮುಖ್ಯ.

**ಮುಖ್ಯ ವಿಧಗಳು (ಈ ವ್ಯವಸ್ಥೆಯಲ್ಲಿ ಒಳಗೊಂಡಿರುವವು)**
- **ರೆಟಿನಾ ಮತ್ತು ಮ್ಯಾಕ್ಯುಲಾ:** ಡಯಾಬಿಟಿಕ್ ರೆಟಿನೋಪತಿ, AMD, ಮ್ಯಾಕ್ಯುಲರ್ ಎಡಿಮಾ, DME, ಮ್ಯಾಕ್ಯುಲರ್ ಹೋಲ್, CNV, CSC, ERM, VMT
- **ರಕ್ತನಾಳಗಳು:** ರೆಟಿನಲ್ ವೇನ್ ಅಕ್ಲೂಷನ್ (RVO), ಹೈಪರ್‌ಟೆನ್ಸಿವ್ ರೆಟಿನೋಪತಿ
- **ಆಪ್ಟಿಕ್ ನರ:** ಗ್ಲುಕೋಮಾ, ಆಪ್ಟಿಕ್ ನ್ಯೂರೈಟಿಸ್, ಪ್ಯಾಪಿಲೆಡಿಮಾ, ಆಪ್ಟಿಕ್ ಡಿಸ್ಕ್ ಡ್ರೂಸೆನ್
- **ರಚನಾತ್ಮಕ ಅಥವಾ ಆನುವಂಶಿಕ:** ರೆಟಿನಲ್ ಡಿಟ್ಯಾಚ್‌ಮೆಂಟ್, ರೆಟಿನೈಟಿಸ್ ಪಿಗ್ಮೆಂಟೋಸಾ, ರೆಟಿನೋಸ್ಕಿಸಿಸ್, ಮಯೋಪಿಕ್ ಮ್ಯಾಕ್ಯುಲರ್ ಡಿಜೆನರೇಶನ್
- **ಸೋಂಕು ಅಥವಾ ಗಡ್ಡೆ:** ಆಕ್ಯುಲರ್ ಟಾಕ್ಸೊಪ್ಲಾಸ್ಮೋಸಿಸ್, ಅಕ್ಯೂಟ್ ರೆಟಿನಲ್ ನೆಕ್ರೋಸಿಸ್, ಕೊರಾಯ್ಡಲ್ ಮೆಲನೋಮಾ
- **ಕಣ್ಣಿನ ಮುಂಭಾಗ ಮತ್ತು ರೆಪ್ಪೆಗಳು:** ಕಣ್ಣಿನ ಪೊರೆ (Cataract), ಕಾರ್ನಿಯಲ್ ಅಲ್ಸರ್, ಟೆರಿಜಿಯಮ್, ಪಿಂಗ್ಯುಕುಲಾ, ಸಬ್‌ಕಂಜಂಕ್ಟೈವಲ್ ಹೆಮರೇಜ್, ಆರ್ಕಸ್ ಸೆನಿಲಿಸ್, ಹೆಟೆರೋಕ್ರೋಮಿಯಾ, ಐರಿಸ್ ಕೊಲೊಬೊಮಾ, ಲ್ಯುಕೋಕೋರಿಯಾ, ಬ್ಲೆಫರೈಟಿಸ್, ರೆಪ್ಪೆಯ ಕುರು (Stye), ಕೆಲಾಜಿಯಾನ್, ಟೋಸಿಸ್, ಎಂಟ್ರೋಪಿಯಾನ್, ಎಕ್ಟ್ರೋಪಿಯಾನ್

**ಎಚ್ಚರಿಕೆಯ ಲಕ್ಷಣಗಳು:** ಮಸುಕಾದ ಅಥವಾ ಅಲೆಅಲೆಯಾದ ದೃಷ್ಟಿ, ಬೆಳಕಿನ ಮಿಂಚುಗಳು, ಹೊಸ ತೇಲುವ ಚುಕ್ಕೆಗಳು (Floaters), ಕಪ್ಪು ಪರದೆ ಅಥವಾ ನೆರಳು, ಬದಿಯ ದೃಷ್ಟಿ ಕಡಿಮೆಯಾಗುವುದು, ಕಣ್ಣಿನ ನೋವು.

**ತಡೆಗಟ್ಟುವಿಕೆ:** ವರ್ಷಕ್ಕೊಮ್ಮೆ ಕಣ್ಣಿನ ಪರೀಕ್ಷೆ (ವಿಶೇಷವಾಗಿ ಮಧುಮೇಹಿಗಳು ಮತ್ತು 40 ವರ್ಷ ಮೇಲ್ಪಟ್ಟವರು), ರಕ್ತದ ಸಕ್ಕರೆ ಮತ್ತು ರಕ್ತದೊತ್ತಡ ನಿಯಂತ್ರಣ, UV ಕಿರಣಗಳಿಂದ ರಕ್ಷಣೆ, ಧೂಮಪಾನ ಬೇಡ.

👨‍⚕️ ದೃಷ್ಟಿಯಲ್ಲಿ ಹಠಾತ್ ಬದಲಾವಣೆಯಾದರೆ ತಕ್ಷಣ ನೇತ್ರತಜ್ಞರನ್ನು ಭೇಟಿ ಮಾಡಿ.""",
    },
    "glaucoma": {
        "en": """**Glaucoma** is a group of eye diseases that **damage the optic nerve**, the nerve that carries images from the eye to the brain. It is usually linked to **high pressure inside the eye** (intraocular pressure, IOP). It is called the **"silent thief of sight"** because early stages have no symptoms.

**Symptoms**
- Early stage: usually none
- Gradual loss of **side (peripheral) vision**, leading to tunnel vision
- **Acute angle-closure glaucoma:** sudden severe eye pain, red eye, headache, nausea and rainbow halos around lights. ⚠️ **This is an emergency.**

**Risk factors:** age over 40, family history, diabetes, high myopia, long-term steroid use.

**Diagnosis:** eye pressure test (tonometry), optic disc examination (fundus), visual field test, OCT of the nerve fibre layer.

**Treatment**
- Daily pressure-lowering eye drops
- Laser treatment (SLT or laser iridotomy)
- Surgery (trabeculectomy or drainage devices)

Vision lost to glaucoma **cannot be restored**, but early treatment can stop further loss.

👨‍⚕️ Please consult an ophthalmologist for a full glaucoma check-up.""",
        "kn": """**ಗ್ಲುಕೋಮಾ (Glaucoma)** ಎಂದರೆ ಕಣ್ಣಿನಿಂದ ಮೆದುಳಿಗೆ ಚಿತ್ರಗಳನ್ನು ಕೊಂಡೊಯ್ಯುವ **ಆಪ್ಟಿಕ್ ನರಕ್ಕೆ (Optic Nerve) ಹಾನಿ** ಮಾಡುವ ಕಾಯಿಲೆ. ಇದು ಸಾಮಾನ್ಯವಾಗಿ **ಕಣ್ಣಿನೊಳಗಿನ ಒತ್ತಡ (IOP) ಹೆಚ್ಚಾಗುವುದರಿಂದ** ಉಂಟಾಗುತ್ತದೆ. ಆರಂಭದಲ್ಲಿ ಯಾವುದೇ ಲಕ್ಷಣಗಳು ಇಲ್ಲದ ಕಾರಣ ಇದನ್ನು **"ದೃಷ್ಟಿಯ ಮೌನ ಕಳ್ಳ"** ಎಂದು ಕರೆಯುತ್ತಾರೆ.

**ಲಕ್ಷಣಗಳು**
- ಆರಂಭಿಕ ಹಂತ: ಸಾಮಾನ್ಯವಾಗಿ ಯಾವುದೇ ಲಕ್ಷಣಗಳಿಲ್ಲ
- **ಬದಿಯ ದೃಷ್ಟಿ (Peripheral vision)** ಕ್ರಮೇಣ ಕಡಿಮೆಯಾಗಿ, ಸುರಂಗ ದೃಷ್ಟಿ (Tunnel vision)
- **ಅಕ್ಯೂಟ್ ಆಂಗಲ್-ಕ್ಲೋಸರ್ ಗ್ಲುಕೋಮಾ:** ಹಠಾತ್ ತೀವ್ರ ಕಣ್ಣು ನೋವು, ಕೆಂಪು ಕಣ್ಣು, ತಲೆನೋವು, ವಾಕರಿಕೆ, ದೀಪಗಳ ಸುತ್ತ ಕಾಮನಬಿಲ್ಲಿನ ವರ್ತುಲಗಳು. ⚠️ **ಇದು ತುರ್ತು ಪರಿಸ್ಥಿತಿ.**

**ಅಪಾಯಕಾರಿ ಅಂಶಗಳು:** 40 ವರ್ಷ ಮೇಲ್ಪಟ್ಟ ವಯಸ್ಸು, ಕುಟುಂಬದ ಇತಿಹಾಸ, ಮಧುಮೇಹ, ಹೆಚ್ಚಿನ ಸಮೀಪದೃಷ್ಟಿ (High myopia), ದೀರ್ಘಕಾಲದ ಸ್ಟೀರಾಯ್ಡ್ ಬಳಕೆ.

**ಪತ್ತೆ ಮಾಡುವ ವಿಧಾನ:** ಕಣ್ಣಿನ ಒತ್ತಡ ಪರೀಕ್ಷೆ (Tonometry), ಆಪ್ಟಿಕ್ ಡಿಸ್ಕ್ ಪರೀಕ್ಷೆ (Fundus), ದೃಷ್ಟಿ ಕ್ಷೇತ್ರ ಪರೀಕ್ಷೆ (Visual field test), OCT.

**ಚಿಕಿತ್ಸೆ**
- ಒತ್ತಡ ಕಡಿಮೆ ಮಾಡುವ ಕಣ್ಣಿನ ಹನಿಗಳು (ಪ್ರತಿದಿನ)
- ಲೇಸರ್ ಚಿಕಿತ್ಸೆ (SLT / Laser iridotomy)
- ಶಸ್ತ್ರಚಿಕಿತ್ಸೆ (Trabeculectomy)

ಗ್ಲುಕೋಮಾದಿಂದ ಕಳೆದುಹೋದ ದೃಷ್ಟಿಯನ್ನು **ಮರಳಿ ಪಡೆಯಲು ಸಾಧ್ಯವಿಲ್ಲ**, ಆದರೆ ಬೇಗನೆ ಚಿಕಿತ್ಸೆ ಪಡೆದರೆ ಮುಂದಿನ ಹಾನಿಯನ್ನು ತಡೆಯಬಹುದು.

👨‍⚕️ ಸಂಪೂರ್ಣ ಗ್ಲುಕೋಮಾ ಪರೀಕ್ಷೆಗಾಗಿ ದಯವಿಟ್ಟು ನೇತ್ರತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.""",
    },
    "fundus": {
        "en": """A **fundus image** is a **colour photograph of the inside back surface of the eye** (the *fundus*). It is taken through the pupil with a special **fundus camera**, often after dilating eye drops.

**What it shows**
- **Retina:** the light-sensitive layer
- **Optic disc:** where the optic nerve leaves the eye
- **Macula and fovea:** the centre of sharp vision
- **Retinal blood vessels:** arteries and veins

**Diseases it helps detect:** Diabetic Retinopathy (bleeding spots, exudates), Glaucoma (optic disc cupping), AMD (drusen), Papilledema (swollen disc), Retinal Vein Occlusion, Hypertensive Retinopathy, Retinitis Pigmentosa.

**Advantages:** quick, painless, inexpensive, and easy to store and compare over time.

**In this project:** upload a fundus photo on the **Predict** page. The AI model analyses it, highlights suspicious areas and shows the possible disease with recommendations.""",
        "kn": """**ಫಂಡಸ್ ಚಿತ್ರ (Fundus image)** ಎಂದರೆ **ಕಣ್ಣಿನ ಒಳಗಿನ ಹಿಂಭಾಗದ (Fundus) ಬಣ್ಣದ ಛಾಯಾಚಿತ್ರ**. ಇದನ್ನು ವಿಶೇಷ **ಫಂಡಸ್ ಕ್ಯಾಮೆರಾ** ಬಳಸಿ ಕಣ್ಣಿನ ಪಾಪೆಯ (Pupil) ಮೂಲಕ ತೆಗೆಯಲಾಗುತ್ತದೆ. ಹೆಚ್ಚಾಗಿ ಪಾಪೆಯನ್ನು ಹಿಗ್ಗಿಸುವ ಹನಿಗಳನ್ನು ಹಾಕಿದ ನಂತರ ತೆಗೆಯುತ್ತಾರೆ.

**ಇದರಲ್ಲಿ ಕಾಣುವ ಭಾಗಗಳು**
- **ರೆಟಿನಾ (Retina):** ಬೆಳಕನ್ನು ಗ್ರಹಿಸುವ ಪದರ
- **ಆಪ್ಟಿಕ್ ಡಿಸ್ಕ್ (Optic disc):** ಆಪ್ಟಿಕ್ ನರ ಕಣ್ಣಿನಿಂದ ಹೊರಡುವ ಸ್ಥಳ
- **ಮ್ಯಾಕ್ಯುಲಾ ಮತ್ತು ಫೋವಿಯಾ:** ಸ್ಪಷ್ಟ ದೃಷ್ಟಿಯ ಕೇಂದ್ರ
- **ರೆಟಿನಾದ ರಕ್ತನಾಳಗಳು:** ಅಪಧಮನಿಗಳು ಮತ್ತು ಅಭಿಧಮನಿಗಳು

**ಪತ್ತೆ ಮಾಡಲು ಸಹಾಯವಾಗುವ ಕಾಯಿಲೆಗಳು:** ಡಯಾಬಿಟಿಕ್ ರೆಟಿನೋಪತಿ, ಗ್ಲುಕೋಮಾ (ಆಪ್ಟಿಕ್ ಡಿಸ್ಕ್ ಕಪ್ಪಿಂಗ್), AMD (ಡ್ರೂಸೆನ್), ಪ್ಯಾಪಿಲೆಡಿಮಾ, ರೆಟಿನಲ್ ವೇನ್ ಅಕ್ಲೂಷನ್, ಹೈಪರ್‌ಟೆನ್ಸಿವ್ ರೆಟಿನೋಪತಿ, ರೆಟಿನೈಟಿಸ್ ಪಿಗ್ಮೆಂಟೋಸಾ.

**ಪ್ರಯೋಜನಗಳು:** ವೇಗವಾದ, ನೋವುರಹಿತ, ಕಡಿಮೆ ವೆಚ್ಚದ ಪರೀಕ್ಷೆ. ಚಿತ್ರಗಳನ್ನು ಸಂಗ್ರಹಿಸಿ ಕಾಲಕ್ರಮೇಣ ಹೋಲಿಸಬಹುದು.

**ಈ ಯೋಜನೆಯಲ್ಲಿ:** **Predict** ಪುಟದಲ್ಲಿ ಫಂಡಸ್ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ. AI ಮಾದರಿ ಅದನ್ನು ವಿಶ್ಲೇಷಿಸಿ, ಸಮಸ್ಯೆಯ ಭಾಗಗಳನ್ನು ಗುರುತಿಸಿ, ಸಂಭವನೀಯ ಕಾಯಿಲೆ ಮತ್ತು ಸಲಹೆಗಳನ್ನು ತೋರಿಸುತ್ತದೆ.""",
    },
    "oct": {
        "en": """An **OCT image** (**Optical Coherence Tomography**) is a **cross-sectional scan of the retina** made with light waves. It works like an ultrasound, but uses light instead of sound. It shows each **layer of the retina** in very fine detail, at micrometre resolution.

**How it is done:** the patient looks into the machine for a few minutes. It is **painless, with no injection and no radiation**.

**Diseases it helps detect**
- Macular Edema and Diabetic Macular Edema (fluid and retinal thickening)
- CNV and wet AMD (abnormal new vessels, fluid)
- Macular Hole, Epiretinal Membrane (ERM), Vitreomacular Traction (VMT)
- Central Serous Chorioretinopathy (CSC), Retinoschisis
- Glaucoma (thinning of the nerve fibre layer)

**Fundus vs OCT:** a fundus photo shows the **surface** of the retina, while OCT shows the **layers beneath it**.

**In this project:** upload an OCT scan on the **Predict** page to get the predicted condition, confidence and recommendations.""",
        "kn": """**OCT ಚಿತ್ರ (Optical Coherence Tomography)** ಎಂದರೆ ಬೆಳಕಿನ ತರಂಗಗಳನ್ನು ಬಳಸಿ ತೆಗೆಯುವ **ರೆಟಿನಾದ ಅಡ್ಡ-ಛೇದ (Cross-sectional) ಸ್ಕ್ಯಾನ್**. ಇದು ಅಲ್ಟ್ರಾಸೌಂಡ್‌ನಂತೆಯೇ ಕೆಲಸ ಮಾಡುತ್ತದೆ, ಆದರೆ ಶಬ್ದದ ಬದಲಿಗೆ ಬೆಳಕನ್ನು ಬಳಸುತ್ತದೆ. ಇದು **ರೆಟಿನಾದ ಪ್ರತಿಯೊಂದು ಪದರವನ್ನು** ಅತ್ಯಂತ ಸೂಕ್ಷ್ಮವಾಗಿ ತೋರಿಸುತ್ತದೆ.

**ಹೇಗೆ ಮಾಡಲಾಗುತ್ತದೆ:** ರೋಗಿಯು ಕೆಲವು ನಿಮಿಷಗಳ ಕಾಲ ಯಂತ್ರದೊಳಗೆ ನೋಡುತ್ತಾರೆ. ಇದು **ನೋವುರಹಿತ. ಚುಚ್ಚುಮದ್ದು ಇಲ್ಲ, ವಿಕಿರಣ ಇಲ್ಲ**.

**ಪತ್ತೆ ಮಾಡಲು ಸಹಾಯವಾಗುವ ಕಾಯಿಲೆಗಳು**
- ಮ್ಯಾಕ್ಯುಲರ್ ಎಡಿಮಾ ಮತ್ತು ಡಯಾಬಿಟಿಕ್ ಮ್ಯಾಕ್ಯುಲರ್ ಎಡಿಮಾ (ದ್ರವ, ರೆಟಿನಾ ದಪ್ಪವಾಗುವುದು)
- CNV ಮತ್ತು ವೆಟ್ AMD (ಅಸಹಜ ಹೊಸ ರಕ್ತನಾಳಗಳು)
- ಮ್ಯಾಕ್ಯುಲರ್ ಹೋಲ್, ಎಪಿರೆಟಿನಲ್ ಮೆಂಬ್ರೇನ್ (ERM), ವಿಟ್ರಿಯೋಮ್ಯಾಕ್ಯುಲರ್ ಟ್ರ್ಯಾಕ್ಷನ್ (VMT)
- ಸೆಂಟ್ರಲ್ ಸೀರಸ್ ಕೊರಿಯೊರೆಟಿನೋಪತಿ (CSC), ರೆಟಿನೋಸ್ಕಿಸಿಸ್
- ಗ್ಲುಕೋಮಾ (ನರ ನಾರಿನ ಪದರ ತೆಳುವಾಗುವುದು)

**ಫಂಡಸ್ ಮತ್ತು OCT ವ್ಯತ್ಯಾಸ:** ಫಂಡಸ್ ಚಿತ್ರವು ರೆಟಿನಾದ **ಮೇಲ್ಮೈಯನ್ನು** ತೋರಿಸುತ್ತದೆ, OCT ಅದರ **ಒಳಗಿನ ಪದರಗಳನ್ನು** ತೋರಿಸುತ್ತದೆ.

**ಈ ಯೋಜನೆಯಲ್ಲಿ:** **Predict** ಪುಟದಲ್ಲಿ OCT ಸ್ಕ್ಯಾನ್ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ. ಸಂಭವನೀಯ ಕಾಯಿಲೆ, ವಿಶ್ವಾಸಾರ್ಹತೆ ಮತ್ತು ಸಲಹೆಗಳನ್ನು ಪಡೆಯಿರಿ.""",
    },
}

# Quick-question buttons shown in the UI (label per language)
QUICK_QUESTIONS = [
    ("greeting", "👋 Hii", "👋 ನಮಸ್ಕಾರ"),
    ("macular_edema", "What is Macular Edema?", "ಮ್ಯಾಕ್ಯುಲರ್ ಎಡಿಮಾ ಎಂದರೇನು?"),
    ("eye_diseases", "What are eye diseases?", "ಕಣ್ಣಿನ ಕಾಯಿಲೆಗಳು ಎಂದರೇನು?"),
    ("glaucoma", "What is Glaucoma?", "ಗ್ಲುಕೋಮಾ ಎಂದರೇನು?"),
    ("fundus", "What is a Fundus image?", "ಫಂಡಸ್ ಚಿತ್ರ ಎಂದರೇನು?"),
    ("oct", "What is an OCT image?", "OCT ಚಿತ್ರ ಎಂದರೇನು?"),
]

# ---- matching --------------------------------------------------------------
_GREETING = re.compile(
    r"^(h+i+|h+e+l+o+|hey+|hai+|hlo+|helo+|namaskara?|namaskaara|namaste|good\s+(morning|afternoon|evening)|"
    r"ನಮಸ್ಕಾರ|ನಮಸ್ತೆ|ಹಾಯ್|ಹಲೋ|ಹೈ)(\s+(there|retinoscan|ai|bot|sir|madam|ji))*$"
)
_TOPICS = {
    "macular_edema": re.compile(r"macul[ae]r?\s*(o)?edema|macul[ae]r?\s*oedema|macula\s*edema|ಮ್ಯಾಕ್ಯುಲರ್\s*ಎಡಿಮಾ|ಮ್ಯಾಕ್ಯುಲರ್\s*ಎಡೀಮಾ|ಮ್ಯಾಕುಲರ್\s*ಎಡಿಮಾ"),
    "eye_diseases": re.compile(r"\beye\s*(disease|diseases|problem|problems|disorder|disorders)\b|ಕಣ್ಣಿನ\s*(ಕಾಯಿಲೆ|ರೋಗ|ಸಮಸ್ಯೆ)|kannina\s*(kayile|kaayile|roga)"),
    "glaucoma": re.compile(r"gl[au]+c+o+m+a|glucoma|glocoma|ಗ್ಲುಕೋಮಾ|ಗ್ಲಾಕೋಮಾ|ಗ್ಲೂಕೋಮಾ|ಗ್ಲುಕೊಮಾ|ಗ್ಲೋಕೋಮಾ"),
    "fundus": re.compile(r"fund[ou]s|ಫಂಡಸ್"),
    "oct": re.compile(r"\boct\b|optical\s+coherence|ಒಸಿಟಿ|ಓಸಿಟಿ|ಓ\s*ಸಿ\s*ಟಿ|\bOCT\b"),
}
# Words that mean the user asks something more specific than a definition -> use the AI
_SPECIFIC = re.compile(
    r"\b(diabetic|difference|compare|vs|versus|my|result|report|cure|surgery|cost|price|drops?\s+name|"
    r"child|baby|pregnan|age\s+\d|years?\s+old|both)\b|ವ್ಯತ್ಯಾಸ|ನನ್ನ|ಮಗು|ಡಯಾಬಿಟಿಕ್"
)


def _normalise(text: str) -> str:
    t = text.lower().strip()
    t = re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F\u200d]", " ", t)  # emojis
    t = re.sub(r"[?!.,;:¿'\"`~]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def match_faq(text: str) -> str | None:
    """Return the FAQ key if the question is one of the fixed questions, else None."""
    t = _normalise(text)
    if not t:
        return None
    if _GREETING.match(t):
        return "greeting"
    if len(t.split()) > 9 or _SPECIFIC.search(t):
        return None
    hits = [key for key, rx in _TOPICS.items() if rx.search(t)]
    # "macular edema" must not also count as a generic "eye disease" question
    if len(hits) > 1 and "eye_diseases" in hits:
        hits.remove("eye_diseases")
    return hits[0] if len(hits) == 1 else None
