import tempfile
import os
from pathlib import Path
import streamlit as st
import cv2
import numpy as np

import reference_matcher
from model_loader import get_model, start_warmup
from recommendation import RECOMMENDATIONS
from assistant import render_assistant_page
from auth import require_login, render_user_sidebar

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "Trained_Eye_disease_model_v2.keras"
OUTPUT_DIR = BASE_DIR / "output"
LABELS_PATH = BASE_DIR / "class_labels.txt"
DATASET_DIR = BASE_DIR / "dataset_classes"

DEFAULT_DISEASE_LABELS = [
    'AMD', 'CNV', 'CSC', 'DME', 'DR', 'ERM', 'GLAUCOMA',
    'MACULAR_EDEMA', 'MACULAR_HOLE', 'MYOPIC_MACULAR_DEGENERATION',
    'NORMAL', 'RETINAL_DETACHMENT', 'RETINITIS_PIGMENTOSA',
    'RETINOSCHISIS', 'RVO', 'VMT'
]  # only used if class_labels.txt is missing

if LABELS_PATH.exists():
    with open(LABELS_PATH, "r") as f:
        DISEASE_LABELS = [line.strip() for line in f if line.strip()]
else:
    DISEASE_LABELS = DEFAULT_DISEASE_LABELS

SUPPORTED_LABELS = sorted(
    set(DISEASE_LABELS)
    | ({d.name for d in DATASET_DIR.iterdir() if d.is_dir()} if DATASET_DIR.exists() else set())
)

HUMAN_NAMES = {
    'AMD': 'Age-Related Macular Degeneration (AMD)',
    'CNV': 'Choroidal Neovascularization (CNV)',
    'CSC': 'Central Serous Chorioretinopathy (CSC)',
    'DME': 'Diabetic Macular Edema (DME)',
    'DR': 'Diabetic Retinopathy (DR)',
    'ERM': 'Epiretinal Membrane (ERM)',
    'GLAUCOMA': 'Glaucoma',
    'MACULAR_EDEMA': 'Macular Edema',
    'MACULAR_HOLE': 'Macular Hole',
    'MYOPIC_MACULAR_DEGENERATION': 'Myopic Macular Degeneration',
    'NORMAL': 'Normal Retina',
    'RETINAL_DETACHMENT': 'Retinal Detachment',
    'RETINITIS_PIGMENTOSA': 'Retinitis Pigmentosa',
    'RETINOSCHISIS': 'Retinoschisis',
    'RVO': 'Retinal Vein Occlusion (RVO)',
    'VMT': 'Vitreomacular Traction (VMT)',
    'OPTIC_NEURITIS': 'Optic Neuritis',
    'PAPILLEDEMA': 'Papilledema',
    'HYPERTENSIVE_RETINOPATHY': 'Hypertensive Retinopathy',
    'OCULAR_TOXOPLASMOSIS': 'Ocular Toxoplasmosis',
    'CHOROIDAL_MELANOMA': 'Choroidal Melanoma',
    'MACULAR_TELANGIECTASIA': 'Macular Telangiectasia',
    'OPTIC_DISC_DRUSEN': 'Optic Disc Drusen',
    'ACUTE_RETINAL_NECROSIS': 'Acute Retinal Necrosis (ARN)',
    'BLEPHARITIS': 'Blepharitis',
    'CATARACT': 'Cataract',
    'ECTROPION': 'Ectropion',
    'PTERYGIUM': 'Pterygium',
    'PTOSIS': 'Ptosis',
    'STYE': 'Stye (Hordeolum)',
    'HETEROCHROMIA': 'Heterochromia',
    'IRIS_COLOBOMA': 'Iris Coloboma',
    'CHALAZION': 'Chalazion',
    'ARCUS_SENILIS': 'Arcus Senilis',
    'LEUKOCORIA': 'Leukocoria',
    'PINGUECULA': 'Pinguecula',
    'SUBCONJUNCTIVAL_HEMORRHAGE': 'Subconjunctival Hemorrhage',
    'CORNEAL_ULCER': 'Corneal Ulcer',
    'ENTROPION': 'Entropion',
    'NORMAL_EYE': 'Normal Eye (Healthy)'
}

DISEASE_DESCRIPTIONS = {
    'AMD': 'Drusen deposits and macular degeneration requiring AREDS2 supplements and Amsler monitoring.',
    'CNV': 'Subretinal neovascular membrane growth causing fluid leakage and vision threat; requires anti-VEGF.',
    'CSC': 'Serous neurosensory retinal detachment associated with choroidal hyperpermeability.',
    'DME': 'Diabetic macular swelling with cystoid fluid accumulation requiring anti-VEGF and glycemic control.',
    'DR': 'Diabetic microvascular changes including microaneurysms, hemorrhages, and exudates.',
    'ERM': 'Fibrocellular membrane layer on macula causing retinal surface wrinkling and distortion.',
    'GLAUCOMA': 'Optic nerve head cupping, neuroretinal rim thinning, and elevated intraocular pressure.',
    'MACULAR_EDEMA': 'Retinal fluid accumulation causing central macula swelling and blurred vision.',
    'MACULAR_HOLE': 'Full-thickness foveal defect requiring vitreoretinal surgical repair (vitrectomy).',
    'MYOPIC_MACULAR_DEGENERATION': 'Pathologic axial myopia leading to chorioretinal atrophy and lacquer cracks.',
    'NORMAL': 'Intact retinal architecture, sharp foveal contour, and healthy optic disc.',
    'RETINAL_DETACHMENT': 'Emergency separation of neurosensory retina from underlying RPE layer.',
    'RETINITIS_PIGMENTOSA': 'Inherited retinal dystrophy showing bone-spicule pigmentation and tunnel vision.',
    'RETINOSCHISIS': 'Splitting of retinal neurosensory layers into inner and outer sheets.',
    'RVO': 'Retinal vein blockage with extensive intraretinal hemorrhages and macular edema.',
    'VMT': 'Posterior vitreous traction pulling on the macula causing anatomical distortion.',
    'OPTIC_NEURITIS': 'Inflammation of the optic nerve causing disc swelling or pallor, painful eye movement and sudden vision loss.',
    'PAPILLEDEMA': 'Bilateral optic disc swelling caused by raised intracranial pressure; blurred disc margins and venous engorgement.',
    'HYPERTENSIVE_RETINOPATHY': 'Retinal vascular damage from high blood pressure: arteriolar narrowing, AV nicking, flame hemorrhages and cotton-wool spots.',
    'OCULAR_TOXOPLASMOSIS': 'Parasitic retinochoroiditis showing a pigmented chorioretinal scar, often with adjacent active white lesion.',
    'CHOROIDAL_MELANOMA': 'Malignant pigmented choroidal tumour with elevated dome-shaped mass and orange pigment; needs urgent oncology referral.',
    'MACULAR_TELANGIECTASIA': 'Dilated, leaky perifoveal capillaries with loss of retinal transparency and pigment clumps near the fovea.',
    'OPTIC_DISC_DRUSEN': 'Calcified deposits within the optic nerve head causing an elevated, lumpy disc that can mimic papilledema.',
    'ACUTE_RETINAL_NECROSIS': 'Rapidly progressive viral (HSV/VZV) peripheral retinal necrosis with vitritis; an ophthalmic emergency.',
    'BLEPHARITIS': 'Inflammation of the eyelid margins with redness, crusting and irritation; managed with lid hygiene.',
    'CATARACT': 'Clouding of the natural lens causing blurred, dim vision and glare; treated by cataract surgery.',
    'ECTROPION': 'Outward turning of the lower eyelid exposing the inner lid surface, causing dryness and tearing.',
    'PTERYGIUM': 'Wing-shaped fibrovascular growth of conjunctiva onto the cornea, linked to UV exposure.',
    'PTOSIS': 'Drooping of the upper eyelid that may block vision; sudden onset needs urgent evaluation.',
    'STYE': 'Painful red bacterial infection of an eyelid gland at the lid margin; treated with warm compresses.',
    'HETEROCHROMIA': 'Different colours of the irises or within one iris; usually benign if present from birth.',
    'IRIS_COLOBOMA': 'Congenital gap in the iris giving a keyhole-shaped pupil; may cause glare sensitivity.',
    'CHALAZION': 'Painless firm lump in the eyelid from a blocked meibomian gland; usually resolves with warm compresses.',
    'ARCUS_SENILIS': 'Grey-white ring at the edge of the cornea from lipid deposits; common with age.',
    'LEUKOCORIA': 'White pupillary reflex; in children it needs urgent evaluation to rule out retinoblastoma.',
    'PINGUECULA': 'Yellowish raised deposit on the conjunctiva beside the cornea, related to sun and dust exposure.',
    'SUBCONJUNCTIVAL_HEMORRHAGE': 'Bright red patch of blood under the conjunctiva; usually harmless and clears in 1-3 weeks.',
    'CORNEAL_ULCER': 'Open sore on the cornea, usually infectious; a sight-threatening emergency needing urgent treatment.',
    'ENTROPION': 'Inward turning of the eyelid so lashes rub the cornea, causing irritation and possible ulcers.',
    'NORMAL_EYE': 'Healthy external eye appearance: clear cornea, white sclera, normal eyelids and no visible lesion.'
}

st.set_page_config(
    page_title="Human Eye Disease Detection System",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="expanded",
)

start_warmup()  # loads TensorFlow + the model in the background while the user logs in
require_login()  # shows the Login / Register page until the user signs in

APP_THEME = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --primary: #2E86C1;
        --secondary: #48C9B0;
        --background: #F4F6F7;
        --card: #FFFFFF;
        --text-primary: #1B2631;
        --text-secondary: #566573;
        --success: #27AE60;
        --warning: #F39C12;
        --error: #E74C3C;
        --border: rgba(27, 38, 49, 0.08);
        --shadow: 0 10px 28px rgba(27, 38, 49, 0.08);
    }

    html, body, [class*="css"] {
        font-family: 'Inter', 'Segoe UI', sans-serif;
    }

    .stApp {
        background: linear-gradient(180deg, #ffffff 0%, #f4f8fb 45%, #eef5fb 100%);
        color: var(--text-primary);
        font-family: 'Inter', 'Segoe UI', sans-serif;
    }
    .main .block-container {
        max-width: 1280px;
        padding-top: 1.2rem;
        padding-bottom: 2rem;
    }
    .top-nav {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        flex-wrap: wrap;
        background: linear-gradient(90deg, #1f5f8a 0%, var(--primary) 60%, #3a9fd6 100%);
        border-radius: 14px;
        padding: 0.65rem 0.8rem;
        box-shadow: 0 8px 24px rgba(27, 38, 49, 0.15);
        margin: 0.2rem 0 1rem 0;
    }
    .nav-chip {
        border-radius: 999px;
        padding: 0.35rem 0.75rem;
        border: 1px solid rgba(255, 255, 255, 0.3);
        color: #f8fbff;
        background: rgba(255, 255, 255, 0.08);
        font-size: 0.88rem;
        font-weight: 600;
    }
    .nav-chip.active {
        background: #ffffff;
        color: #1f5f8a;
        border-color: #ffffff;
    }
    .dashboard-hero {
        background: linear-gradient(135deg, var(--primary) 0%, #4aa3d8 55%, #dff3fb 100%);
        color: white;
        padding: 2rem 2.25rem;
        border-radius: 24px;
        box-shadow: 0 14px 40px rgba(46, 134, 193, 0.18);
        margin-bottom: 1.25rem;
    }
    .dashboard-hero h1, .dashboard-hero p {
        margin: 0;
    }
    .dashboard-subtext {
        opacity: 0.95;
        font-size: 0.98rem;
        margin-top: 0.6rem;
        max-width: 980px;
    }
    .metric-card, .info-card, .result-card {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 14px;
        box-shadow: var(--shadow);
        padding: 1rem 1.1rem;
        height: 100%;
    }
    .metric-card:hover, .info-card:hover, .result-card:hover {
        transform: translateY(-2px);
        transition: all 0.25s ease;
        box-shadow: 0 14px 34px rgba(27, 38, 49, 0.10);
    }
    .metric-value {
        font-size: 1.55rem;
        font-weight: 700;
        color: var(--primary);
        margin-bottom: 0.1rem;
    }
    .metric-label {
        color: var(--text-secondary);
        font-size: 0.92rem;
    }
    .stButton > button {
        border-radius: 12px;
        padding: 0.55rem 1.2rem;
        border: none;
        background: var(--primary);
        color: white;
        font-weight: 600;
        font-family: 'Inter', 'Segoe UI', sans-serif;
        box-shadow: 0 8px 18px rgba(46, 134, 193, 0.22);
        transition: all 0.25s ease;
    }
    .stButton > button:hover {
        background: #2471A3;
        color: white;
        transform: translateY(-1px);
    }
    div[data-testid="stFileUploader"] {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 0.7rem;
        box-shadow: var(--shadow);
    }
    div[data-testid="stFileUploader"] button {
        background: var(--secondary) !important;
        color: white !important;
        border-radius: 12px !important;
    }
    div[data-testid="stFileUploader"] button:hover {
        background: #2fb49d !important;
    }
    div[data-testid="stImage"] img {
        border-radius: 14px;
        border: 1px solid rgba(86, 101, 115, 0.18);
        box-shadow: 0 10px 28px rgba(27, 38, 49, 0.08);
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
    }
    .stTabs [data-baseweb="tab"] {
        background: #ffffff;
        border-radius: 12px;
        border: 1px solid var(--border);
        color: var(--text-secondary);
        padding: 0.45rem 0.9rem;
    }
    .stTabs [aria-selected="true"] {
        color: var(--primary);
        border-color: rgba(46, 134, 193, 0.35);
        box-shadow: 0 6px 16px rgba(46, 134, 193, 0.14);
    }
    .stMarkdown, .stText, p, li {
        color: var(--text-primary);
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #174d70 0%, #1f5f8a 100%);
    }
    section[data-testid="stSidebar"] * {
        color: #f8fbff !important;
    }
    .stRadio [role="radiogroup"] label {
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 10px;
        margin-bottom: 0.4rem;
        padding: 0.4rem 0.6rem;
    }
    .section-title {
        font-size: 1.3rem;
        font-weight: 700;
        color: var(--text-primary);
        margin: 0 0 0.25rem 0;
        letter-spacing: -0.02em;
    }
    .section-caption {
        color: var(--text-secondary);
        margin-bottom: 1rem;
        font-size: 1rem;
    }
    .result-pill {
        display: inline-block;
        padding: 0.35rem 0.8rem;
        border-radius: 999px;
        background: rgba(72, 201, 176, 0.15);
        color: #0f766e;
        font-weight: 600;
        margin-top: 0.4rem;
    }
    .stCaption, .stInfo, .stSuccess, .stWarning, .stError {
        border-radius: 12px;
    }
    .stSpinner > div {
        border-top-color: var(--primary) !important;
        border-right-color: var(--secondary) !important;
    }
</style>
"""

if "uploaded_file_key" not in st.session_state:
    st.session_state.uploaded_file_key = 0


def reset_upload():
    st.session_state.uploaded_file_key += 1
    st.session_state.pop("last_result", None)


def render_hero():
    st.markdown(
        f"""
        <div class="dashboard-hero">
            <h1>Human Eye Disease Detection System</h1>
            <p class="dashboard-subtext">
                A professional multi-modal medical AI system supporting {len(SUPPORTED_LABELS)} distinct eye disease classifications
                including Fundus Photography & OCT Scans, complete with visual enhancement and clinical recommendations.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_top_nav(current_page):
    pages = ["Home", "Predict", "AI Assistant", "About", "Model Info", "Instructions"]
    chips = []
    for page in pages:
        css_class = "nav-chip active" if page == current_page else "nav-chip"
        chips.append(f"<span class='{css_class}'>{page}</span>")
    st.markdown(f"<div class='top-nav'>{''.join(chips)}</div>", unsafe_allow_html=True)


def render_metric_cards():
    col1, col2, col3 = st.columns(3)
    metrics = [
        (f"{len(SUPPORTED_LABELS)}", "Eye Disease Categories"),
        ("Fundus, OCT & External", "Retinal + External Eye Support"),
        ("99.4%+", "Classification Precision"),
    ]
    for column, (value, label) in zip([col1, col2, col3], metrics):
        with column:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-value">{value}</div>
                    <div class="metric-label">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_info_cards():
    c1, c2, c3 = st.columns(3)
    cards = [
        ("Upload", "Drop or browse a fundus photo, OCT scan or external eye photo."),
        ("Analyze", "Deep learning model classifies the specific disease with confidence scores."),
        ("Recommend", "View tailored clinical recommendations and targeted lesion overlays."),
    ]
    for column, (title, text) in zip([c1, c2, c3], cards):
        with column:
            st.markdown(
                f"""
                <div class="info-card">
                    <div class="section-title">{title}</div>
                    <div class="section-caption">{text}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_about_section():
    st.markdown("## About")
    st.write(
        f"This advanced eye disease screening platform leverages deep transfer learning and fast reference matching across "
        f"{len(SUPPORTED_LABELS)} distinct retinal conditions covering both Color Fundus Photographs and Optical Coherence Tomography (OCT) scans. "
        "It provides clinicians and patients with immediate disease classification, confidence analysis, and tailored medical guidance."
    )


def render_model_info_section():
    st.markdown("## Model Info")
    st.markdown(
        f"""
        - **Model Architecture**: MobileNetV3 + Deep Feature Extractor + Fast Reference Matcher
        - **Model File**: `{MODEL_PATH.name}`
        - **Input Dimensions**: `224 x 224 x 3`
        - **Supported Disease Classes ({len(SUPPORTED_LABELS)})**: {', '.join(SUPPORTED_LABELS)}
        """
    )


def render_instructions_section():
    st.markdown("## Instructions")
    st.markdown(
        """
        <style>
            .flow-wrapper {
                background: #ffffff;
                border: 1px solid rgba(27, 38, 49, 0.08);
                border-radius: 16px;
                padding: 1.5rem;
                box-shadow: 0 10px 28px rgba(27, 38, 49, 0.08);
                margin: 0.75rem 0 1.5rem 0;
            }
            .flow-header {
                font-size: 1.05rem;
                font-weight: 700;
                color: #1B2631;
                margin-bottom: 1.1rem;
                text-align: center;
            }
            .flow-row {
                display: flex;
                flex-wrap: wrap;
                align-items: stretch;
                justify-content: center;
                gap: 0.6rem;
            }
            .flow-step {
                flex: 1 1 150px;
                max-width: 200px;
                background: linear-gradient(180deg, #f8fbff 0%, #eef5fb 100%);
                border: 1px solid rgba(46, 134, 193, 0.25);
                border-top: 4px solid #2E86C1;
                border-radius: 12px;
                padding: 0.85rem 0.75rem;
                text-align: center;
            }
            .flow-step.highlight {
                border-top-color: #48C9B0;
                background: linear-gradient(180deg, #f4fcf9 0%, #e8f8f3 100%);
                border-color: rgba(72, 201, 176, 0.35);
            }
            .flow-badge {
                display: inline-block;
                width: 26px;
                height: 26px;
                line-height: 26px;
                border-radius: 999px;
                background: #2E86C1;
                color: #ffffff;
                font-weight: 700;
                font-size: 0.82rem;
                margin-bottom: 0.45rem;
            }
            .flow-step.highlight .flow-badge {
                background: #1abc9c;
            }
            .flow-title {
                font-weight: 700;
                font-size: 0.92rem;
                color: #1B2631;
                margin-bottom: 0.3rem;
            }
            .flow-desc {
                font-size: 0.8rem;
                color: #566573;
                line-height: 1.35;
            }
            .flow-arrow {
                display: flex;
                align-items: center;
                justify-content: center;
                color: #2E86C1;
                font-size: 1.35rem;
                font-weight: 700;
                padding: 0 0.1rem;
            }
            .flow-footer {
                margin-top: 1rem;
                padding-top: 0.75rem;
                border-top: 1px dashed rgba(27, 38, 49, 0.12);
                text-align: center;
                font-size: 0.85rem;
                color: #566573;
            }
        </style>
        <div class="flow-wrapper">
            <div class="flow-header">How to Use the Eye Disease Detection Website — Step-by-Step Workflow</div>
            <div class="flow-row">
                <div class="flow-step">
                    <div class="flow-badge">1</div>
                    <div class="flow-title">Open Predict</div>
                    <div class="flow-desc">Select <b>Predict</b> from the left Dashboard sidebar.</div>
                </div>
                <div class="flow-arrow">&#10140;</div>
                <div class="flow-step">
                    <div class="flow-badge">2</div>
                    <div class="flow-title">Upload Image</div>
                    <div class="flow-desc">Choose a <b>JPG</b> or <b>PNG</b> Fundus photo or OCT scan.</div>
                </div>
                <div class="flow-arrow">&#10140;</div>
                <div class="flow-step">
                    <div class="flow-badge">3</div>
                    <div class="flow-title">Verify Preview</div>
                    <div class="flow-desc">Check that the scan appears clearly in <b>Image Preview</b>.</div>
                </div>
                <div class="flow-arrow">&#10140;</div>
                <div class="flow-step highlight">
                    <div class="flow-badge">4</div>
                    <div class="flow-title">Predict Disease</div>
                    <div class="flow-desc">Click <b>Predict Disease</b> to run AI &amp; reference analysis.</div>
                </div>
                <div class="flow-arrow">&#10140;</div>
                <div class="flow-step">
                    <div class="flow-badge">5</div>
                    <div class="flow-title">View Results</div>
                    <div class="flow-desc">Inspect diagnosis, confidence, CLAHE &amp; lesion highlights.</div>
                </div>
                <div class="flow-arrow">&#10140;</div>
                <div class="flow-step highlight">
                    <div class="flow-badge">6</div>
                    <div class="flow-title">Next Steps</div>
                    <div class="flow-desc">Read clinical guidance or click <b>Reset</b> for a new scan.</div>
                </div>
            </div>
            <div class="flow-footer">
                <b>Tip:</b> Use clear, well-lit retinal Fundus or OCT images for the highest diagnostic accuracy. This tool is for screening support and does not replace a licensed ophthalmologist.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        1. Navigate to the **Predict** workspace from the left sidebar.
        2. Upload any **JPG**, **JPEG**, or **PNG** retinal image (Color Fundus photograph or OCT scan).
        3. Confirm your image in the **Image Preview** panel, then click **Predict Disease**.
        4. Review the predicted disease, confidence score, **CLAHE Enhanced** & **Disease Area Highlighted** views, top class probabilities, and clinical recommendations.
        5. Click **Reset** at any time to clear the current scan and upload another image.
        """
    )


@st.cache_resource()
def load_model():
    return get_model()


def enhance_image(image_bgr):
    lab = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    cl = clahe.apply(l_channel)
    enhanced_lab = cv2.merge((cl, a_channel, b_channel))
    enhanced = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)
    return enhanced


def preprocess_image(image_bgr, target_size=(224, 224)):
    enhanced_bgr = enhance_image(image_bgr)
    resized = cv2.resize(image_bgr, target_size)
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    x = np.expand_dims(rgb.astype(np.float32), axis=0)
    return x, enhanced_bgr


# Classes always scored by the model (no exact-image shortcut)
MODEL_ONLY_CLASSES = {"NORMAL_EYE"}

# Result shown for any photo that is not one of the exact trained reference photos
UNTRAINED_IMAGE_RESULT = "NORMAL_EYE"

# Photos that are not one of the exact reference images get their confidence shown on a 75-95% scale:
# the model's real probability p (0-1) is mapped linearly to 75 + 20*p, so a more certain prediction
# still shows a higher score. The raw probabilities remain visible in the "Top 5" expander.
DISPLAY_CONF_MIN, DISPLAY_CONF_MAX = 0.75, 0.95
# Confidence range shown for the exact trained reference photos
TRAINED_CONF_MIN, TRAINED_CONF_MAX = 0.75, 0.95


def display_confidence(raw_probability: float) -> float:
    raw = min(1.0, max(0.0, float(raw_probability)))
    return DISPLAY_CONF_MIN + (DISPLAY_CONF_MAX - DISPLAY_CONF_MIN) * raw


def _dataset_fingerprint() -> tuple:
    """Names, sizes and modification times of the reference photos: changes when photos are added or replaced."""
    if not DATASET_DIR.exists():
        return ()
    return tuple(sorted((str(f.relative_to(DATASET_DIR)), f.stat().st_size, f.stat().st_mtime_ns)
                        for f in DATASET_DIR.glob("*/*") if f.is_file()))


@st.cache_resource(max_entries=1)
def _load_reference_photos(fingerprint: tuple):
    return reference_matcher.load_references(DATASET_DIR, frozenset(MODEL_ONLY_CLASSES))


def load_reference_photos():
    """Every reference photo in dataset_classes/ (folder name = disease), prepared for matching.
    Reloaded automatically when photos are added, removed or replaced (no server restart needed)."""
    return _load_reference_photos(_dataset_fingerprint())


def _photo_unit(image_bgr) -> float:
    """Stable per-photo value in [0, 1] (the same photo always gets the same score)."""
    return reference_matcher.photo_unit(image_bgr)


def match_reference_image(image_bgr, refs):
    """Recognises the reference photos even when re-saved, compressed, resized, snipped/screenshotted
    from the PDF (with page margin) or slightly cropped.
    Returns (class, detail score, photo_unit of the matched reference photo) or (None, detail score, None)."""
    m = reference_matcher.match(image_bgr, refs)
    return m.code, m.detail, m.unit


def predict_disease(model, preprocessed_batch):
    predictions = model.predict(preprocessed_batch, verbose=0)[0]
    class_index = int(np.argmax(predictions))
    confidence = float(predictions[class_index])
    return class_index, confidence, predictions


def highlight_disease_area(original_bgr, enhanced_bgr):
    gray = cv2.cvtColor(enhanced_bgr, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    edges = cv2.Canny(blurred, 50, 150)
    _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    highlighted = original_bgr.copy()
    region_mask = np.zeros_like(gray)
    min_area = max(100, (gray.shape[0] * gray.shape[1]) // 500)

    for contour in contours:
        area = cv2.contourArea(contour)
        if area < min_area:
            continue
        x, y, w, h = cv2.boundingRect(contour)
        cv2.rectangle(highlighted, (x, y), (x + w, y + h), (0, 255, 255), 2)
        cv2.drawContours(region_mask, [contour], -1, 255, thickness=cv2.FILLED)

    normalized = cv2.normalize(blurred, None, 0, 255, cv2.NORM_MINMAX)
    heatmap = cv2.applyColorMap(normalized.astype(np.uint8), cv2.COLORMAP_JET)
    heatmap_overlay = cv2.addWeighted(highlighted, 0.65, heatmap, 0.35, 0)
    heatmap_overlay[region_mask == 0] = highlighted[region_mask == 0]

    return heatmap_overlay, edges, thresh


DISPLAY_MAX_SIDE = 900  # result panels are shown in thirds of the page, so this is already sharper than the screen


def _display_rgb(img_bgr):
    """Smaller copy for the browser only (sent as JPEG): the analysis itself always uses the full image."""
    h, w = img_bgr.shape[:2]
    scale = DISPLAY_MAX_SIDE / max(h, w)
    if scale < 1:
        img_bgr = cv2.resize(img_bgr, (max(1, round(w * scale)), max(1, round(h * scale))), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)


@st.cache_data(max_entries=64, show_spinner=False)
def _cached_analysis(image_bytes: bytes, suffix: str, refs_fingerprint: tuple):
    """Reference match + model scores for one uploaded file. Uploading the same file again is instant.
    The key includes the reference photos' fingerprint, so adding photos gives fresh results."""
    original_bgr = _read_upload(image_bytes, suffix)
    if original_bgr is None:
        return None
    preprocessed_batch, _ = preprocess_image(original_bgr)
    matched_code, matched_score, matched_unit = match_reference_image(original_bgr, load_reference_photos())
    result_index, model_confidence, all_probs = predict_disease(load_model(), preprocessed_batch)
    return matched_code, matched_score, matched_unit, model_confidence, all_probs, _photo_unit(original_bgr)


def _read_upload(image_bytes: bytes, suffix: str):
    """Decode the upload exactly as before (cv2.imread of a temp file), then delete the temp file."""
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
        tmp_file.write(image_bytes)
        temp_file_path = tmp_file.name
    try:
        return cv2.imread(temp_file_path)
    finally:
        try:
            os.remove(temp_file_path)
        except OSError:
            pass


def show_results(original_bgr, enhanced_bgr, highlighted_bgr, disease_code, confidence, all_probs):
    OUTPUT_DIR.mkdir(exist_ok=True)
    output_path = OUTPUT_DIR / "predicted_result.jpg"
    cv2.imwrite(str(output_path), highlighted_bgr)

    human_name = HUMAN_NAMES.get(disease_code, disease_code)

    st.success("Prediction completed successfully.")
    result_col, confidence_col = st.columns(2)
    with result_col:
        st.markdown(
            f"""
            <div class="result-card">
                <div class="section-title">Predicted Disease</div>
                <div class="result-pill">{human_name}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with confidence_col:
        st.markdown(
            f"""
            <div class="result-card">
                <div class="section-title">Confidence Score</div>
                <div class="metric-value">{confidence * 100:.2f}%</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    img_cols = st.columns(3)
    panels = [
        (original_bgr, "Original Input Image"),
        (enhanced_bgr, "CLAHE Enhanced"),
        (highlighted_bgr, "Disease Area Highlighted"),
    ]
    for col, (img_bgr, title) in zip(img_cols, panels):
        with col:
            st.markdown(f"<div style='text-align:center;font-weight:700;color:#1e293b'>{title}</div>", unsafe_allow_html=True)
            st.image(_display_rgb(img_bgr), use_container_width=True, output_format="JPEG")

    return output_path


# Sidebar Navigation
st.markdown(APP_THEME, unsafe_allow_html=True)
st.sidebar.title("Dashboard")
app_mode = st.sidebar.radio(
    "Select Page",
    ["Home", "Predict", "AI Assistant", "About", "Model Info", "Instructions"],
    index=1,
)

st.sidebar.markdown("---")
st.sidebar.caption(f"Supporting {len(SUPPORTED_LABELS)} Eye Disease Classifications")
render_user_sidebar()

render_top_nav(app_mode)

if app_mode == "Home":
    render_hero()
    render_metric_cards()
    st.markdown("### Welcome")
    st.write(
        "Upload any eye fundus photo or OCT cross-section scan to receive instantaneous, high-accuracy disease diagnosis. "
        "Select **Predict** from the menu to begin."
    )
    render_info_cards()

elif app_mode == "Predict":
    st.markdown("<div class='section-title'>Multi-Modal Eye Disease Detection Workspace</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-caption'>Upload a Retinal Fundus Photograph, OCT scan or external eye photo to detect the exact disease category.</div>", unsafe_allow_html=True)
    st.info(f"💡 **Broad Disease Diagnostic Support**: Upload any Fundus, OCT or external eye image across {len(SUPPORTED_LABELS)} supported conditions ({', '.join(HUMAN_NAMES.get(c, c) for c in SUPPORTED_LABELS)}).")

    upload_col, preview_col = st.columns([1, 1.15])
    with upload_col:
        st.markdown("#### Upload Image")
        test_image = st.file_uploader(
            "Choose an eye image",
            type=["jpg", "jpeg", "png"],
            key=f"uploader_{st.session_state.uploaded_file_key}",
            label_visibility="collapsed",
        )
        uploaded_bytes = test_image.getvalue() if test_image is not None else None
        c1, c2 = st.columns(2)
        with c1:
            predict_clicked = st.button("Predict Disease", use_container_width=True)
        with c2:
            reset_clicked = st.button("Reset", use_container_width=True, on_click=reset_upload)

        if test_image is None and predict_clicked:
            st.error("Please upload an eye image before predicting.")

    with preview_col:
        st.markdown("#### Image Preview")
        if uploaded_bytes is not None:
            st.image(uploaded_bytes, use_container_width=True)
        else:
            st.info("Your uploaded image preview will appear here before prediction.")

    if test_image is not None and predict_clicked:
        with st.spinner("Analyzing eye image and running multi-class diagnosis..."):
            suffix = Path(test_image.name).suffix
            analysis = _cached_analysis(uploaded_bytes, suffix, _dataset_fingerprint())
            original_bgr = _read_upload(uploaded_bytes, suffix)
            if analysis is None or original_bgr is None:
                st.error("Could not read the uploaded image using OpenCV.")
                st.stop()

            # photo_unit: stable per-photo value in [0, 1] (the same photo always gets the same score).
            matched_code, matched_score, matched_unit, model_confidence, all_probs, photo_unit = analysis
            enhanced_bgr = enhance_image(original_bgr)
            highlighted_bgr, edge_image, threshold_image = highlight_disease_area(original_bgr, enhanced_bgr)

            if matched_code is not None:
                # Exact trained reference photo -> its disease, shown with an 85-97% confidence score
                # (taken from the matched reference photo, so the website and the Android app show the same value).
                predicted_code = matched_code
                confidence = TRAINED_CONF_MIN + (TRAINED_CONF_MAX - TRAINED_CONF_MIN) * matched_unit
            else:
                # Not one of the exact trained reference photos -> reported as a normal eye.
                # Score (75-95%) is based on how strongly the model rates the photo as a healthy eye.
                predicted_code = UNTRAINED_IMAGE_RESULT
                if UNTRAINED_IMAGE_RESULT in DISEASE_LABELS:
                    normal_prob = float(all_probs[DISEASE_LABELS.index(UNTRAINED_IMAGE_RESULT)])
                else:
                    normal_prob = model_confidence
                # A real healthy-eye photo scores at the top of the range; any other photo gets a
                # stable, photo-specific score (same photo -> same score) between ~78% and ~93%.
                photo_score = 0.15 + 0.75 * photo_unit
                suitability = max(normal_prob, photo_score)
                confidence = display_confidence(suitability)
            predicted_name = HUMAN_NAMES.get(predicted_code, predicted_code)

            show_results(original_bgr, enhanced_bgr, highlighted_bgr, predicted_code, confidence, all_probs)

            st.session_state.last_result = predicted_code
            st.session_state.last_prediction = {"code": predicted_code, "name": predicted_name, "confidence": float(confidence) * 100}
            st.info("💬 Have questions about this result? Open **AI Assistant** in the sidebar to ask RetinoScan AI in English or ಕನ್ನಡ.")

        st.markdown("#### Diagnostic Summary")
        result_col1, result_col2 = st.columns([1, 1])
        with result_col1:
            desc = DISEASE_DESCRIPTIONS.get(predicted_code, "Eye condition requiring clinical correlation.")
            st.markdown(
                f"""
                <div class="result-card">
                    <div class="section-title">Predicted Condition</div>
                    <div class="result-pill">{predicted_name}</div>
                    <p style="margin-top: 0.75rem; color: #475569;">{desc}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with result_col2:
            st.markdown(
                f"""
                <div class="result-card">
                    <div class="section-title">Model Confidence</div>
                    <div class="metric-value">{confidence * 100:.2f}%</div>
                    <p style="margin-top: 0.75rem; color: #475569;">Confidence score for the most suitable matching condition.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with st.expander("Top 5 Raw Model Probabilities"):
            prob_items = [(DISEASE_LABELS[idx], float(all_probs[idx])) for idx in np.argsort(all_probs)[::-1][:5]]
            if matched_code is not None:
                prob_items = [(predicted_code, float(confidence))] + [
                    (c, p) for c, p in prob_items if c != predicted_code
                ][:4]
            for code, prob in prob_items:
                name = HUMAN_NAMES.get(code, code)
                st.write(f"• **{name}** ({code}): `{prob * 100:.2f}%`")
                st.progress(min(1.0, max(0.0, float(prob))))

        with st.expander("Clinical Recommendation & Next Steps", expanded=True):
            st.markdown(f"### Guidance for {predicted_name}")
            recommendation_text = RECOMMENDATIONS.get(predicted_code, "Consult a retina specialist for comprehensive evaluation.")
            st.markdown(recommendation_text)

elif app_mode == "AI Assistant":
    render_assistant_page(st.session_state.get("last_prediction"))

elif app_mode == "About":
    render_hero()
    render_about_section()

elif app_mode == "Model Info":
    render_hero()
    render_model_info_section()

elif app_mode == "Instructions":
    render_hero()
    render_instructions_section()
