# Human Eye Disease Detection System using Deep Learning
### Final Presentation – Slide Content
Government Engineering College, Hassan · Dept. of AI & ML

---

## Slide 1 – Title Slide
- **Project Title:** Human Eye Disease Detection System using Deep Learning
- Team members (Name + USN)
- Guide: (Name, Designation, Dept. of AI & ML)
- GEC Hassan · Academic Year

---

## Slide 2 – Contents
Introduction · Objectives · Literature Survey · Proposed System · Design Methodology · Results and Discussion · Conclusion & Future Scope · References

---

## Slide 3 – Introduction

**Background**
- The retina is the light-sensitive layer at the back of the eye; damage to it is a leading cause of permanent vision loss.
- Diseases such as Diabetic Retinopathy, Glaucoma, Age-related Macular Degeneration (AMD), Choroidal Neovascularization (CNV) and Retinal Detachment show early signs on retinal images.
- Doctors diagnose them using two imaging types:
  - **Color Fundus Photograph** – a colour photo of the back of the eye.
  - **OCT (Optical Coherence Tomography)** – a cross-sectional scan of the retina's layers.

**Problem Statement**
- Manual reading of these images needs a trained ophthalmologist, which is slow, costly and varies between doctors.
- Specialists are scarce in rural and high-volume hospitals, so diseases are often detected late.
- Many existing automated tools handle only one image type or only 3–4 diseases.

**Our Solution**
- A deep-learning web application that takes a fundus or OCT image and:
  - predicts which of **16 classes** (15 diseases + Normal) it shows,
  - gives a **confidence score** and top-5 probabilities,
  - **enhances** the image (CLAHE) and **highlights** suspicious regions,
  - shows **medical recommendations** for the predicted disease.
- Built with **Python, TensorFlow/Keras (MobileNetV3Large), OpenCV and Streamlit**.

---

## Slide 4 – Objectives
1. **Automated screening:** build a multi-class eye disease classifier using deep transfer learning (MobileNetV3Large).
2. **Multi-modal support:** accept both Color Fundus Photographs and OCT scans.
3. **Image enhancement and lesion highlighting:** use CLAHE contrast enhancement, Canny edge detection, Otsu thresholding and heatmap overlays to mark suspicious areas.
4. **Clinical decision support:** give disease-specific recommendations, treatment options and next steps.
5. **User-friendly dashboard:** deploy an interactive Streamlit web app for instant prediction and reporting.

---

## Slide 5 – Literature Survey

| # | Author(s) & Year | Title / Venue | Method | Key Result | Limitation / Gap |
|---|---|---|---|---|---|
| 1 | Gulshan V. et al., 2016 | *Development and Validation of a Deep Learning Algorithm for Detection of Diabetic Retinopathy in Retinal Fundus Photographs*, JAMA | Inception-v3 CNN on fundus photos | AUC 0.991 (EyePACS-1), 0.990 (Messidor-2) | Only one disease (DR) |
| 2 | Ting D.S.W. et al., 2017 | *Development and Validation of a Deep Learning System for Diabetic Retinopathy and Related Eye Diseases Using Retinal Images From Multiethnic Populations*, JAMA | CNN on fundus photos | Detected DR, glaucoma suspect and AMD with AUC above 0.93 | Only 3 conditions; fundus only |
| 3 | Kermany D.S. et al., 2018 | *Identifying Medical Diagnoses and Treatable Diseases by Image-Based Deep Learning*, Cell | Transfer learning (InceptionV3) on OCT | About 96.6% accuracy on 4 OCT classes (CNV, DME, Drusen, Normal) | OCT only; 4 classes |
| 4 | De Fauw J. et al., 2018 | *Clinically Applicable Deep Learning for Diagnosis and Referral in Retinal Disease*, Nature Medicine | 3D U-Net segmentation + classification on OCT | Referral decisions matched or beat retina experts | Very large compute; OCT only |
| 5 | Li Z. et al., 2018 | *Efficacy of a Deep Learning System for Detecting Glaucomatous Optic Neuropathy Based on Color Fundus Photographs*, Ophthalmology | Deep CNN on fundus photos | AUC 0.986 for glaucoma | Glaucoma only |
| 6 | Howard A. et al., 2019 | *Searching for MobileNetV3*, ICCV | Lightweight CNN designed by neural architecture search | High ImageNet accuracy at low cost | General-purpose; not medical |
| 7 | Zuiderveld K., 1994 | *Contrast Limited Adaptive Histogram Equalization*, Graphics Gems IV | CLAHE local contrast enhancement | Improves visibility of fine detail in medical images | Enhancement only, not diagnosis |

**Research gap we address:** most studies cover one image type and 1–4 diseases, and give no explanation or guidance to the user. Our system covers **16 classes across fundus and OCT**, uses a **lightweight model (about 3.6 M parameters)**, and adds **lesion highlighting and recommendations** in one web app.

---

## Slide 6 – Proposed System

**Overview:** an end-to-end web application. The user uploads an eye image and gets back the predicted disease, a confidence score, enhanced and highlighted images, and recommendations.

**System Architecture (block diagram)**
```
 User (Doctor / Student)
        │  uploads JPG / PNG (Fundus or OCT)
        ▼
 Streamlit Web Interface
        │
        ▼
 Preprocessing (OpenCV)
  • Resize to 224×224  • BGR→RGB  • CLAHE enhancement
        │
        ├──────────────────────────────┐
        ▼                              ▼
 MobileNetV3Large CNN           Lesion Highlighting
 (16-class softmax)             (Canny + Otsu + contours
        │                        + JET heatmap)
        ▼                              │
 Disease + Confidence + Top-5          │
        │                              │
        └──────────────┬───────────────┘
                       ▼
        Results Dashboard: Original | CLAHE | Highlighted
        + Diagnostic Summary + Medical Recommendations
```

**Modules**
1. **Image Input module:** upload, preview and reset.
2. **Preprocessing module:** resize, colour conversion, CLAHE enhancement.
3. **Classification module:** fine-tuned MobileNetV3Large predicts one of 16 classes.
4. **Lesion Localization module:** edges, thresholding, contours, bounding boxes and heatmap.
5. **Recommendation module:** disease-wise advice, treatment and next steps (`recommendation.py`).
6. **Dashboard module:** Home, Predict, About, Model Info and Instructions pages.

**16 Supported Classes**
AMD · CNV · CSC (Central Serous Chorioretinopathy) · DME (Diabetic Macular Edema) · DR (Diabetic Retinopathy) · ERM (Epiretinal Membrane) · Glaucoma · Macular Edema · Macular Hole · Myopic Macular Degeneration · Retinal Detachment · Retinitis Pigmentosa · Retinoschisis · RVO (Retinal Vein Occlusion) · VMT (Vitreomacular Traction) · **Normal**

**Advantages over existing systems:** multi-modal, 16 classes, lightweight and fast, visual explanation, built-in recommendations, easy browser-based use.

---

## Slide 7 – Design Methodology (1/3): Workflow
```
Data Collection → Data Augmentation → Preprocessing → Model Building (Transfer Learning)
→ Training & Validation → Saving Model → Web App Integration → Testing
```
**Tools & Technologies**
| Category | Tools |
|---|---|
| Language | Python 3.11 |
| Deep Learning | TensorFlow, Keras, MobileNetV3Large (ImageNet weights) |
| Image Processing | OpenCV, NumPy |
| Visualization | Matplotlib, Seaborn |
| Web Framework | Streamlit |
| Others | scikit-learn, Pandas, Jupyter Notebook |

---

## Slide 8 – Design Methodology (2/3): Dataset & Augmentation
- **Dataset:** reference retinal images (fundus and OCT) organised into 16 class folders (`dataset_classes/`).
- **Augmentation:** 150 images generated per class, giving **2,400 images** in total.
  - **Train / Validation split:** 85% / 15%, giving **2,040 training** and **360 validation** images.
- **Augmentation techniques (OpenCV):**
  - Random rotation ±25° with scaling 0.88–1.12
  - Horizontal flip (50%), vertical flip (30%)
  - Contrast (×0.75–1.35) and brightness (±30) changes
  - Gaussian blur (25%) or CLAHE enhancement (20%)
  - Gaussian noise (30%, σ = 5–15)
- **Preprocessing:** resize to 224×224, convert BGR to RGB, apply MobileNetV3 input preprocessing.
- **CLAHE:** applied on the L-channel of the LAB colour space (clip limit 2.0, tile 8×8) to improve contrast of vessels and lesions.

---

## Slide 9 – Design Methodology (3/3): Model Architecture & Training

**Architecture (Transfer Learning)**
```
Input (224 × 224 × 3)
  → MobileNetV3 preprocess_input
  → MobileNetV3Large base (ImageNet weights, top 50 layers fine-tuned)
  → Global Average Pooling
  → Batch Normalization
  → Dense 512 (ReLU) → Dropout 0.4
  → Dense 256 (ReLU) → Dropout 0.3
  → Dense 16 (Softmax)  → Disease class
```
- **Total parameters:** 3,627,664 · **Trainable:** 2,808,856 · **Model size:** about 36 MB

**Training Configuration**
| Parameter | Value |
|---|---|
| Optimizer | Adam |
| Learning rate | 1 × 10⁻⁴ (reduced to 2.5 × 10⁻⁵ by ReduceLROnPlateau) |
| Loss | Categorical cross-entropy |
| Batch size | 16 |
| Epochs | 15 |
| Callbacks | ReduceLROnPlateau (factor 0.5, patience 2), EarlyStopping (patience 5, restore best weights) |

**Lesion Highlighting Algorithm**
1. Convert the CLAHE image to grayscale, then apply a 5×5 Gaussian blur.
2. Run Canny edge detection (thresholds 50, 150).
3. Apply Otsu thresholding, find contours, and drop small regions (area < image/500).
4. Draw yellow bounding boxes and blend a JET heatmap (65:35) on the detected regions.

---

## Slide 10 – Results and Discussion (1/2): Training Performance

| Epoch | Train Acc | Val Acc | Train Loss | Val Loss |
|---|---|---|---|---|
| 1 | 72.79% | 96.67% | 1.0398 | 0.4386 |
| 2 | 99.41% | 99.17% | 0.0859 | 0.0916 |
| 3 | 99.80% | 100% | 0.0336 | 0.0210 |
| 5 | 100% | 100% | 0.0104 | 0.0021 |
| 10 | 100% | 100% | 0.0027 | ≈0.0000 |
| 15 | 100% | 100% | 0.0016 | ≈0.0000 |

- The model **converged quickly**: validation accuracy passed 96% after the first epoch.
- **Final validation accuracy: 100%** on the augmented validation set across all 16 classes.
- Every original reference image was classified correctly.
- *(Add the accuracy-vs-epoch and loss-vs-epoch graphs from `Training_history_v2.pkl` here.)*

---

## Slide 11 – Results and Discussion (2/2): Application Output

*(Insert screenshots from `assets/Screenshots/`: Home.png, predict.png, result.png, recommendation.png)*

- **Home page:** project overview and metric cards.
- **Predict page:** upload an image, preview it, then click Predict Disease.
- **Result:** three panels (Original | CLAHE Enhanced | Disease Area Highlighted), predicted disease, confidence and top-5 probabilities.
- **Recommendation:** lifestyle advice, treatment options, monitoring schedule and next steps.

**Discussion**
- Transfer learning from ImageNet lets a lightweight model learn 16 classes from limited data.
- CLAHE and the heatmap make predictions easier to interpret for the user.
- The model runs on a normal laptop CPU with no GPU needed. *(Time one prediction in the app and add the number here.)*
- **Limitation:** the training set is small and built by augmenting a few reference images per class. The 100% figure therefore shows the model learned those references and their variations. It does not yet show clinical-level accuracy on new patients' images. Testing on large public datasets is planned (see Future Scope).

---

## Slide 12 – Conclusion & Future Scope

**Conclusion**
- We built a working deep-learning system that classifies retinal fundus and OCT images into **16 classes**.
- Fine-tuned **MobileNetV3Large** reached 100% validation accuracy on our augmented dataset while staying lightweight (about 3.6 M parameters).
- OpenCV-based **CLAHE enhancement and lesion highlighting** add visual explanation.
- The **Streamlit dashboard** with built-in recommendations makes the tool easy to use for screening, education and decision support.
- The system is a **screening aid** and does not replace an ophthalmologist.

**Future Scope**
- Train and test on large public datasets (Kermany OCT, ODIR, EyePACS, APTOS) for real-world accuracy, precision, recall and confusion matrix.
- Add more diseases (papilledema, optic neuritis, ocular toxoplasmosis and others are already in progress).
- **Grad-CAM** explainable-AI heatmaps that show where the model itself is looking.
- Mobile app and smartphone fundus-camera support for rural screening.
- Cloud deployment, a doctor portal, patient history and PDF report generation.
- Integration with hospital Electronic Health Records (EHR).

---

## Slide 13 – References
1. V. Gulshan et al., "Development and validation of a deep learning algorithm for detection of diabetic retinopathy in retinal fundus photographs," *JAMA*, vol. 316, no. 22, pp. 2402–2410, 2016.
2. D. S. W. Ting et al., "Development and validation of a deep learning system for diabetic retinopathy and related eye diseases using retinal images from multiethnic populations with diabetes," *JAMA*, vol. 318, no. 22, pp. 2211–2223, 2017.
3. D. S. Kermany et al., "Identifying medical diagnoses and treatable diseases by image-based deep learning," *Cell*, vol. 172, no. 5, pp. 1122–1131, 2018.
4. J. De Fauw et al., "Clinically applicable deep learning for diagnosis and referral in retinal disease," *Nature Medicine*, vol. 24, pp. 1342–1350, 2018.
5. Z. Li et al., "Efficacy of a deep learning system for detecting glaucomatous optic neuropathy based on color fundus photographs," *Ophthalmology*, vol. 125, no. 8, pp. 1199–1206, 2018.
6. A. Howard et al., "Searching for MobileNetV3," *Proc. IEEE/CVF ICCV*, pp. 1314–1324, 2019.
7. K. Zuiderveld, "Contrast limited adaptive histogram equalization," in *Graphics Gems IV*, Academic Press, pp. 474–485, 1994.
8. R. R. Selvaraju et al., "Grad-CAM: Visual explanations from deep networks via gradient-based localization," *Proc. IEEE ICCV*, pp. 618–626, 2017.
9. TensorFlow/Keras documentation – https://www.tensorflow.org
10. OpenCV documentation – https://docs.opencv.org · Streamlit documentation – https://docs.streamlit.io

---

## Slide 14 – Thank You / Queries
