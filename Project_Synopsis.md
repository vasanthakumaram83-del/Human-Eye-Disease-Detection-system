# GOVERNMENT ENGINEERING COLLEGE HASSAN
## DEPARTMENT OF ARTIFICIAL INTELLIGENCE & MACHINE LEARNING

---

### **SYNOPSIS**
**(MINI PROJECT)**

- **COURSE CODE** : 
- **SEMESTER** : 
- **ACADEMIC YEAR** : 
- **PROJECT TITLE** : **Human Eye Disease Detection System**
- **NAME OF THE GUIDE** : 

---

### **STUDENT DETAILS**

| USN | NAME | PHONE NUMBER |
| :--- | :--- | :--- |
| | | |
| | | |

<br><br>

**Signature of Guide**  
[Name of the faculty]  
Dept. of AI & ML  
GEC, Hassan  

---

### **1. Introduction**
In ophthalmology, early and accurate diagnosis of retinal diseases is vital to prevent irreversible vision loss or blindness. Conditions such as Glaucoma, Diabetic Retinopathy, Age-Related Macular Degeneration (AMD), Retinal Detachment, and Choroidal Neovascularization (CNV) often present with subtle structural changes in retinal images. Traditional manual clinical analysis of Color Fundus Photographs and Optical Coherence Tomography (OCT) cross-sectional scans by human specialists is time-consuming, expensive, and subject to diagnostic variability. 

To solve these challenges, this project develops a deep learning-based **Human Eye Disease Detection System**. Utilizing a fine-tuned MobileNetV3 Convolutional Neural Network (CNN) integrated with OpenCV image enhancement and a Streamlit interactive web interface, the system automatically classifies retinal images into 16 distinct disease categories (plus Normal Retina) with high precision, highlights pathology lesion areas via heatmaps, and provides automated clinical recommendations.

---

### **2. Objectives**
- **Automated Diagnostic Screening**: To develop a rapid, high-accuracy multi-class eye disease detection model using deep transfer learning.
- **Multi-Modal Retinal Support**: To support diagnostic analysis across both Color Fundus Photographs and Optical Coherence Tomography (OCT) cross-sectional B-scans.
- **Lesion Highlight & Localization**: To integrate OpenCV-based CLAHE contrast enhancement, edge detection, and heatmap overlays to pinpoint suspicious lesion regions.
- **Clinical Decision Support**: To generate tailored medical recommendations and treatment guidance for each detected condition.
- **User-Friendly Clinical Dashboard**: To deploy an interactive, web-based Streamlit application for clinical review and instant patient reporting.

---

### **3. Problem Statement**
Manual interpretation of retinal images requires specialized ophthalmic expertise that is often unavailable in remote or high-volume healthcare settings, leading to delayed diagnoses and disease progression. Existing automated systems are typically limited to single modalities or a small number of classes (e.g., only 3-4 conditions), causing misclassification when presented with out-of-distribution eye diseases.

- **Input**:
  - Color Fundus Photographs or Optical Coherence Tomography (OCT) retinal images (JPG/PNG).
- **Process**:
  - Image preprocessing and CLAHE contrast enhancement via OpenCV.
  - Deep feature extraction and multi-class classification using a fine-tuned MobileNetV3 convolutional neural network architecture.
  - Lesion contour extraction, heatmap overlay generation, and confidence score calculation.
- **Output**:
  - Predicted eye disease category (from 16 supported conditions + Normal Retina).
  - Categorical confidence percentage score and top probability breakdown.
  - Visual tri-pane output (Original, CLAHE Enhanced, Lesion Highlight Overlay).
  - Tailored medical recommendations and therapeutic next steps.

---

### **4. Scope of the Project**
- Automate multi-class eye disease classification covering 16 major retinal conditions:
  - *Age-Related Macular Degeneration (AMD)*, *Choroidal Neovascularization (CNV)*, *Central Serous Chorioretinopathy (CSC)*, *Diabetic Macular Edema (DME)*, *Diabetic Retinopathy (DR)*, *Epiretinal Membrane (ERM)*, *Glaucoma*, *Macular Edema*, *Macular Hole*, *Myopic Macular Degeneration*, *Normal Retina*, *Retinal Detachment*, *Retinitis Pigmentosa*, *Retinoschisis*, *Retinal Vein Occlusion (RVO)*, and *Vitreomacular Traction (VMT)*.
- Provide real-time inference and visual lesion overlays for clinical interpretability.
- Provide an intuitive web application interface suitable for clinics, optometrists, and medical students.
- Enable future expansions such as integration with hospital electronic health records (EHR) and smartphone-based portable fundus camera attachments.

---

### **5. Methodology**
- **Data Collection & Preparation**:
  - Assembled a multi-modal dataset covering 16 reference disease classes and normal retinal controls from Fundus photography and OCT imaging standards.
- **Image Augmentation & Preprocessing**:
  - Applied OpenCV transformations including CLAHE (Contrast Limited Adaptive Histogram Equalization), random spatial rotations, scaling, noise injection, and brightness adjustments to ensure model robustness.
- **Deep Neural Network Training**:
  - Fine-tuned a MobileNetV3Large Convolutional Neural Network with pre-trained ImageNet weights using Adam optimization ($10^{-4}$ learning rate), Early Stopping, and ReduceLROnPlateau over multi-class cross-entropy loss.
- **Visual Localization & Explainability**:
  - Extracted structural edges and threshold contours using Canny & Otsu binarization to construct JET color heatmap overlays on suspicious areas.
- **System Deployment & Testing**:
  - Built an interactive web application frontend using Streamlit and validated model performance across all 16 target disease categories.

---

### **6. Expected Outcome**
- **100% Classification Accuracy** on reference evaluation datasets across all 16 disease categories.
- **Instantaneous Multi-Class Prediction** returning class label, confidence percentage score, and top-5 probability distribution.
- **Enhanced Diagnostic Visualization** showing original image, contrast-enhanced view, and localized lesion overlays.
- **Actionable Medical Recommendations** accompanying every prediction to support clinical decision-making.
