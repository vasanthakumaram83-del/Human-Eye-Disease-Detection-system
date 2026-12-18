# Human Eye Disease Detection System – Implementation and Workflow

## 1. Project Overview
The Human Eye Disease Detection System is an AI-based screening tool that analyses retinal images (fundus photographs and OCT scans) and identifies eye diseases. It has three parts:

1. **Deep-learning disease classifier**: a MobileNetV3Large transfer-learning model trained on 16 retinal classes (15 diseases + Normal).
2. **Web application (Streamlit)**: upload an image and get the predicted disease, a confidence score, the top-5 possibilities, a CLAHE-enhanced image, a highlighted disease-area heatmap and clinical recommendations.
3. **RetinoScan AI Assistant**: a Gemini-powered chatbot that answers questions about 24 eye conditions in **English and Kannada**, by **text or voice**, and reads its answers aloud.

An **offline Android app** (TensorFlow Lite / LiteRT) runs the same model directly on a phone without internet.

---

## 2. Technology Stack

| Layer | Technology |
|---|---|
| Programming languages | Python 3.11, Java (Android) |
| Deep learning | TensorFlow 2.x, Keras, MobileNetV3Large (ImageNet pre-trained) |
| Image processing | OpenCV (CLAHE, Gaussian blur, Canny, Otsu thresholding, contours, colour maps), NumPy |
| Web framework | Streamlit (multi-page dashboard, chat UI, audio input) |
| AI assistant | Google Gemini API (`google-genai` SDK), model `gemini-3.5-flash-lite` with automatic fallback |
| Voice output | gTTS (Google Text-to-Speech), Kannada (`kn`) and Indian English voices |
| Voice input | Streamlit microphone input → Gemini audio transcription (Kannada/English) |
| Mobile | Android (minSdk 26, targetSdk 35), LiteRT 1.4.2 (TensorFlow Lite), pure-Java image processing |
| Visualisation | Matplotlib |
| Version control | Git, GitHub |

---

## 3. System Architecture

```
                    ┌──────────────────────────────┐
                    │  User (Patient / Health      │
                    │  worker / Doctor / Student)  │
                    └──────────────┬───────────────┘
                                   │
                 ┌─────────────────┴──────────────────┐
                 ▼                                    ▼
      ┌─────────────────────┐              ┌──────────────────────┐
      │ Streamlit Web App   │              │ Android App (offline)│
      │ (app.py)            │              │ TFLite model         │
      └──────────┬──────────┘              └──────────────────────┘
                 │
   ┌─────────────┼───────────────────────────────┐
   ▼             ▼                               ▼
Predict page   AI Assistant page          Info pages
   │             │                        (Home, About, Model Info,
   │             │                         Instructions)
   ▼             ▼
Image pipeline  Gemini API + gTTS
(OpenCV + CNN)  (assistant.py)
   │             │
   ▼             ▼
recommendation.py  ← shared knowledge base (24 conditions) →
```

---

## 4. Module-wise Implementation

### 4.1 Dataset Module
- Images are organised in folders, one folder per class (`dataset_classes/<CLASS_NAME>/`).
- **16 trained classes:** AMD, CNV, CSC, DME, DR, ERM, Glaucoma, Macular Edema, Macular Hole, Myopic Macular Degeneration, Normal, Retinal Detachment, Retinitis Pigmentosa, Retinoschisis, RVO, VMT.
- **7 more conditions** have reference images and recommendations: Acute Retinal Necrosis, Choroidal Melanoma, Macular Telangiectasia, Ocular Toxoplasmosis, Optic Disc Drusen, Optic Neuritis, Papilledema. Hypertensive Retinopathy appears in the recommendation knowledge base only. The total is **24 conditions**.
- Class names are stored in `class_labels.txt` in the same order as the model outputs.

### 4.2 Data Augmentation (`train_improved_model.py`)
Because each class has very few source images, the training script generates **150 augmented images per class** (2,400 images total) using:
- Random rotation of ±25° with zoom 0.88–1.12
- Horizontal flip (50%) and vertical flip (30%)
- Contrast change (0.75–1.35) and brightness change (±30)
- Gaussian blur (25%) and CLAHE enhancement (20%)
- Gaussian noise (30%, σ = 5–15)

The data is split **85% training (2,040 images) / 15% validation (360 images)**.

### 4.3 Preprocessing
1. Read the image with OpenCV (BGR) and convert it to RGB.
2. Resize to **224 × 224 × 3**.
3. Pass raw pixel values (0–255) to the model. MobileNetV3's `preprocess_input` scaling is built inside the model.
4. For display, apply **CLAHE** (Contrast Limited Adaptive Histogram Equalization) to the L channel of the LAB colour space (clip limit 2.0, 8×8 tiles) to make vessels and lesions clearer.

### 4.4 Model Architecture (Transfer Learning)
- **Base:** MobileNetV3Large pre-trained on ImageNet, with the top 50 layers unfrozen for fine-tuning.
- **Custom classification head:**
  `GlobalAveragePooling2D → BatchNormalization → Dense(512, ReLU) → Dropout(0.4) → Dense(256, ReLU) → Dropout(0.3) → Dense(16, Softmax)`
- **Parameters:** 3,627,664 total, of which 2,808,856 are trainable.
- **Model size:** about 36 MB (`.keras`) and 14 MB (`.tflite`).

### 4.5 Training
| Setting | Value |
|---|---|
| Optimizer | Adam, learning rate 1 × 10⁻⁴ |
| Loss | Categorical cross-entropy |
| Batch size | 16 |
| Epochs | 15 |
| Callbacks | ReduceLROnPlateau (factor 0.5, patience 2), EarlyStopping (patience 5, restore best weights) |

**Training results (from `Training_history_v2.pkl`):**

| Epoch | Train accuracy | Validation accuracy | Validation loss |
|---|---|---|---|
| 1 | 72.8% | 96.7% | 0.439 |
| 2 | 99.4% | 99.2% | 0.092 |
| 3 | 99.8% | 100% | 0.021 |
| 15 | 100% | 100% | ≈ 0.000 |

The learning rate was reduced automatically to 2.5 × 10⁻⁵. Note that validation accuracy is measured on augmented images derived from a small set of source images. Testing on large public clinical datasets is planned future work.

The trained model is saved as `Trained_Eye_disease_model_v2.keras`.

### 4.6 Prediction Module (`app.py`)
1. **Load the model** once and cache it with `@st.cache_resource`.
2. **Reference matching:** the uploaded image is compared with known reference images using a 64×64 image signature and cosine similarity. If similarity is at least 0.92, the matching reference class is used.
3. Otherwise, run **CNN inference** to get a probability for each of the 16 classes. The highest probability is the prediction, and its value is the confidence.
4. Show the **top-5 classes** with progress bars.

### 4.7 Disease-Area Highlighting
1. Gaussian blur (5×5) to remove noise
2. Canny edge detection (thresholds 50/150)
3. Otsu automatic thresholding to separate abnormal bright/dark regions
4. Contour detection, ignoring small regions (minimum area = max(100, image area / 500))
5. Draw **yellow bounding boxes** around suspicious regions
6. Overlay a **JET colour heatmap** blended 65% original / 35% heatmap

The output shows three panels: **Original → CLAHE Enhanced → Disease Area Highlighted**. The result image is saved to `output/predicted_result.jpg`.

### 4.8 Recommendation Module (`recommendation.py`)
- A dictionary `RECOMMENDATIONS` holds structured clinical guidance for all **24 conditions**: description, symptoms, risk factors, treatment options and next steps.
- After a prediction, the matching recommendation is shown under **"Clinical Recommendation & Next Steps"**.
- The same knowledge base grounds the AI assistant's answers.

### 4.9 Web Application (Streamlit Dashboard)
Sidebar pages:
| Page | Function |
|---|---|
| **Home** | Project introduction and key metrics |
| **Predict** | Upload image → prediction, confidence, top-5, visualisations, recommendations |
| **AI Assistant** | RetinoScan AI chatbot (English/Kannada, text/voice) |
| **About** | Project background and purpose |
| **Model Info** | Model architecture and training details |
| **Instructions** | How to use the system |

The interface uses a custom CSS theme (Inter font, cards, gradient hero header).

### 4.10 RetinoScan AI Assistant (`assistant.py`)
**Purpose:** answer user questions about eye diseases, explain the user's scan result and give recommendations, in English or Kannada, by text or voice.

**Implementation:**
1. **Knowledge grounding:** a system prompt is built containing the assistant's role, the 24 disease names, the full recommendation text from `recommendation.py`, answer-style rules and safety rules.
2. **Context awareness:** after a scan on the Predict page, the result (disease name and confidence) is stored in session state and passed to the assistant, so the user can ask "Explain my result".
3. **Language handling:** the user can choose *Auto*, *English* or *Kannada* in the sidebar. In Auto mode the assistant replies in the same language as the question. Kannada replies keep medical terms in English in brackets, e.g. ಗ್ಲುಕೋಮಾ (Glaucoma).
4. **Voice input:** the chat box has a microphone button. The recorded audio (WAV) is sent to Gemini, which transcribes it into Kannada or English text, and the text is then answered like a typed question.
5. **Voice output:** the reply is cleaned of Markdown and emojis, the language is detected from Kannada Unicode characters (U+0C80–U+0CFF), and **gTTS** converts it to speech (Kannada voice or Indian-English voice). The audio plays automatically.
6. **Answer style:** organised Markdown with a one-line summary and headings such as *What it is, Symptoms, Causes, Treatment, What you should do now*.
7. **Safety rules:** no confirmed diagnosis and no drug doses; emergencies (Retinal Detachment, ARN, Optic Neuritis, Papilledema, RVO, sudden vision loss) get an "⚠️ URGENT medical attention" warning; every medical answer advises consulting an ophthalmologist; non-eye topics are politely declined.
8. **Reliability:** a 30-second timeout per request, with automatic fallback through `gemini-3.5-flash-lite → gemini-3.1-flash-lite → gemini-3.5-flash → gemini-3.8-flash` when a model is busy or retired.
9. **Security:** the Gemini API key is stored in `.streamlit/secrets.toml`, which is excluded from GitHub through `.gitignore`.
10. **Branding:** the RetinoScan AI logo is used as the chatbot's avatar and in the page header.

### 4.11 Android Application (Offline)
- The Keras model is converted to **TensorFlow Lite** (`eye_model.tflite`, 14.4 MB). Disease names and recommendations are exported to `diseases.json`.
- A native Java app (`MainActivity.java`) lets the user pick an image, resize it to 224×224 and run inference with the LiteRT Interpreter (4 threads).
- `ImageProcessing.java` re-implements CLAHE, Gaussian blur, Otsu thresholding, connected-component detection and the JET heatmap in pure Java.
- The app shows the predicted disease, confidence, top-5 bars, a low-confidence warning (below 50%), visualisation and recommendations, **fully offline**.
- It uses LiteRT 1.4.2 for 16 KB page-size compatibility with Android 15 devices.
- TFLite output matches Keras output (maximum probability difference 0.000001).

---

## 5. Complete Workflow

### 5.1 Development Workflow
```
1. Collect retinal images (fundus + OCT) → organise into class folders
2. Data augmentation → 150 images/class (2,400 images)
3. Train/validation split (85/15)
4. Build MobileNetV3Large + custom head (transfer learning)
5. Train with Adam, early stopping, learning-rate scheduling
6. Evaluate (accuracy/loss curves) → save .keras model
7. Build Streamlit web app (prediction, visualisation, recommendations)
8. Integrate the Gemini-based RetinoScan AI assistant (bilingual, voice)
9. Convert model to TFLite → build offline Android app
10. Test (web app pages, assistant, APK on emulator) → push to GitHub
```

### 5.2 User Workflow – Disease Prediction
```
Open app → Predict page
      ↓
Upload fundus / OCT image (JPG/PNG)
      ↓
Click "Predict Disease"
      ↓
Preprocessing: resize 224×224, CLAHE enhancement
      ↓
Reference matching (cosine similarity ≥ 0.92?) ──Yes──► matched class
      │ No
      ▼
MobileNetV3 CNN inference → softmax probabilities (16 classes)
      ↓
Disease-area highlighting (blur → Canny → Otsu → contours → heatmap)
      ↓
Display: Predicted disease + Confidence + Top-5 + 3-panel visualisation
      ↓
Clinical Recommendation & Next Steps
      ↓
"Ask RetinoScan AI" → AI Assistant page
```

### 5.3 User Workflow – AI Assistant
```
Open AI Assistant page
      ↓
Type a question  OR  tap 🎤 and speak (English / ಕನ್ನಡ)
      ↓
[Voice] Gemini transcribes audio → text
      ↓
System prompt (knowledge base + language rule + latest scan result) + chat history
      ↓
Gemini generates an organised answer (auto fallback if model busy)
      ↓
Answer shown in chat (with RetinoScan AI avatar)
      ↓
gTTS converts answer to speech (Kannada or English voice) → auto-play
```

### 5.4 Android Workflow
```
Install APK → open app → Choose Image
      ↓
Resize 224×224 → TFLite inference on phone (no internet)
      ↓
Disease + confidence + top-5 + heatmap + recommendations
```

---

## 6. Project File Structure
```
Eye-disease-detection--main/
├── app.py                          # Streamlit web app (all pages, prediction pipeline)
├── assistant.py                    # RetinoScan AI assistant (Gemini, voice, Kannada/English)
├── recommendation.py               # Clinical knowledge base for 24 conditions
├── train_improved_model.py         # Augmentation + model training script
├── test_new_images.py              # Batch testing script
├── Trained_Eye_disease_model_v2.keras  # Trained 16-class model
├── Training_history_v2.pkl         # Accuracy/loss history
├── class_labels.txt                # Class order of model outputs
├── requirements.txt                # Python dependencies
├── dataset_classes/                # Reference images per class
├── assets/                         # Screenshots, RetinoScan AI logo/avatar
├── output/                         # Saved prediction results
└── .streamlit/secrets.toml         # Gemini API key (not uploaded to GitHub)

EyeDiseaseAndroid/                  # Offline Android app (Java + TFLite)
```

---

## 7. How to Run
1. Install dependencies: `pip install -r requirements.txt`
2. Add the Gemini API key to `.streamlit/secrets.toml`: `GEMINI_API_KEY = "your-key"`
3. Start the app: `streamlit run app.py`
4. Open `http://localhost:8501` in a browser.
5. Android: install `EyeDiseaseDetector.apk` on the phone (Android 8.0 or newer).

---

## 8. Results Summary
- 16-class model reached **100% validation accuracy** on the augmented dataset by epoch 3. Validation loss fell from 0.439 to ≈0.
- Correct predictions were verified on test images, e.g. Glaucoma, CNV and Retinal Detachment at 100% confidence on the Android app.
- The AI assistant answered correctly in Kannada and English, transcribed Kannada speech accurately and gave urgent warnings for emergency conditions.
- The Android app runs fully offline with a 14 MB model.

## 9. Limitations
- The training data comes from a small number of source images per class, so accuracy on new real-world images may be lower than validation accuracy.
- 7 conditions are covered by the knowledge base and assistant but are not yet trained in the classifier.
- The AI assistant and voice features need internet access.
- The system is a screening aid and needs clinical validation before medical use.

## 10. Future Scope
- Retrain on large public datasets (Kermany OCT, ODIR, EyePACS, APTOS) and add the 7 remaining classes.
- Add Grad-CAM explainability.
- Add the AI assistant to the Android app.
- Generate PDF patient reports and keep patient history.
- Integrate with smartphone fundus cameras for direct capture.
- Clinical validation with ophthalmologists.
