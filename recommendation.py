## Recommendations based on eye medical condition

amd = """**For Age-Related Macular Degeneration (AMD)**:
- **Recommendation**:
    - **Dietary & Lifestyle Modifications**: 
      - **Antioxidant-Rich Diet**: Consume dark leafy greens (spinach, kale), fish high in omega-3 fatty acids, and citrus fruits.
      - **Supplements**: The **AREDS2** formulation (Vitamins C, E, Zinc, Copper, Lutein, Zeaxanthin) is strongly recommended to slow progression.
      - **Smoking Cessation**: Stop smoking immediately, as it significantly accelerates macular degeneration.
    - **Self-Monitoring & Examination**:
      - **Amsler Grid**: Daily home self-testing to detect sudden distortion or central blind spots.
      - **Regular Retinal Scans**: Repeat Fundus photo and OCT every 6 to 12 months.
    - **Next Steps**:
      - Consult a retinal specialist for baseline OCT classification (dry vs. wet AMD).
"""

cnv = """**For Choroidal Neovascularization (CNV)**:
- **Recommendation**: 
    - **Immediate Referral**: Urgent evaluation by a retina specialist within 24–48 hours.
    - **Treatment Options**: 
      - **Anti-VEGF Therapy**: Intravitreal injections (e.g., Aflibercept, Ranibizumab, Faricimab) to suppress abnormal vessel growth and reduce leakage.
      - **Photodynamic Therapy (PDT)**: Secondary option for specific sub-types or resistant cases.
    - **Monitoring**: 
      - Serial OCT B-scans every 4 to 8 weeks to assess subretinal fluid regression.
    - **Next Steps**: 
      - Initiate intravitreal anti-VEGF injection protocol as recommended by retina consultant.
"""

csc = """**For Central Serous Chorioretinopathy (CSC)**:
- **Recommendation**:
    - **Systemic Management**:
      - **Steroid Cessation**: Discontinue or taper systemic, topical, or inhaled corticosteroids under physician supervision (corticosteroids are a major trigger).
      - **Stress Reduction**: Implement stress management techniques and maintain regular sleep hygiene.
    - **Treatment Options**:
      - **Observation**: 80-90% of acute cases resolve spontaneously within 3 to 4 months.
      - **Micropulse Laser / PDT**: Half-dose Photodynamic Therapy or subthreshold micropulse laser for persistent fluid >3 months.
    - **Next Steps**:
      - Repeat fundus autofluorescence and OCT in 6-8 weeks to confirm fluid resolution.
"""

dme = """**For Diabetic Macular Edema (DME)**:
- **Recommendation**:
    - **Multidisciplinary Management**:
      - **Endocrinology Care**: Tight glycemic control (target HbA1c < 7.0%).
      - **Cardiovascular & Renal**: Maintain blood pressure (< 130/80 mmHg) and lipid control.
    - **Ophthalmic Interventions**:
      - **Anti-VEGF Injections**: First-line therapy to clear intraretinal cysts and restore central macula structure.
      - **Intravitreal Steroid Implants**: Dexamethasone or Fluocinolone implants for pseudophakic eyes or anti-VEGF non-responders.
      - **Focal Grid Laser**: Laser photocoagulation for extrafoveal leaking microaneurysms.
    - **Next Steps**:
      - Monthly anti-VEGF loading phase followed by treat-and-extend regimen.
"""

dr = """**For Diabetic Retinopathy (DR)**:
- **Recommendation**:
    - **Systemic Optimization**:
      - Maintain strict HbA1c, blood pressure, and renal function parameters.
    - **Classification & Care**:
      - **NPDR (Non-Proliferative)**: Regular dilated exam and OCT screening every 3 to 6 months.
      - **PDR (Proliferative)**: Panretinal Photocoagulation (PRP) laser or anti-VEGF therapy to prevent vitreous hemorrhage and tractional detachment.
    - **Next Steps**:
      - Schedule immediate wide-field fluorescein angiography or OCT Angiography (OCTA).
"""

erm = """**For Epiretinal Membrane (ERM / Macular Pucker)**:
- **Recommendation**:
    - **Evaluation**:
      - Quantify distortion with Amsler grid and measure retinal thickness on OCT.
    - **Management**:
      - **Observation**: If visual acuity is mild (>20/40) and visual distortion is minimal.
      - **Surgical Peeling**: Pars plana vitrectomy (PPV) with internal limiting membrane (ILM) peeling for progressive distortion or reduced vision.
    - **Next Steps**:
      - Follow-up OCT scan every 6 months to monitor macular traction.
"""

glaucoma = """**For Glaucoma**:
- **Recommendation**:
    - **IOP Reduction**:
      - **Topical Hypotensive Drops**: Prostaglandin analogs, beta-blockers, or alpha-agonists to lower intraocular pressure.
      - **Laser Trabeculoplasty (SLT)**: First-line or adjunctive procedure to facilitate aqueous humor drainage.
    - **Diagnostic Workup**:
      - Automated visual field testing (Humphrey 24-2), pachymetry (corneal thickness), and OCT optic nerve head scan.
    - **Next Steps**:
      - Establish baseline target IOP with glaucoma specialist and schedule 3-month field checks.
"""

macular_edema = """**For Macular Edema**:
- **Recommendation**:
    - **Etiology Identification**:
      - Investigate underlying cause (post-surgical Irvine-Gass, uveitis, vascular occlusion, or diabetic etiology).
    - **Treatment**:
      - Topical NSAID and steroid drops, intravitreal anti-VEGF, or steroid therapy based on primary etiology.
    - **Next Steps**:
      - Repeat high-definition OCT raster scan in 4 weeks.
"""

macular_hole = """**For Macular Hole**:
- **Recommendation**:
    - **Urgent Surgical Consultation**:
      - Full-thickness macular holes (Gass Stage 2-4) require surgical repair to restore foveal structure.
    - **Treatment**:
      - **Pars Plana Vitrectomy (PPV)**: Vitrectomy with ILM peeling and intraocular gas tamponade (SF6 or C3F8).
      - **Postoperative Positioning**: Face-down or prone positioning for 3-7 days as instructed by retinal surgeon.
    - **Next Steps**:
      - Urgent evaluation by vitreoretinal surgeon.
"""

myopic_macular_degeneration = """**For Myopic Macular Degeneration**:
- **Recommendation**:
    - **High Myopia Management**:
      - Monitor for axial elongation, lacquer cracks, chorioretinal atrophy, and myopic CNV.
    - **Interventions**:
      - Intravitreal anti-VEGF for myopic choroidal neovascularization.
      - Protective eyewear during physical activities to prevent retinal tears.
    - **Next Steps**:
      - Annual wide-field fundus imaging and macular OCT.
"""

normal = """**For Normal Retina**:
- **Recommendation**:
    - **Preventive Care**:
      - Routine eye examinations every 1 to 2 years.
      - Maintain a balanced diet rich in leafy greens, lutein, and omega-3 fatty acids.
      - Wear UV-blocking sunglasses in bright outdoor environments.
    - **Next Steps**:
      - Re-screen according to routine age-appropriate clinical guidelines.
"""

retinal_detachment = """**For Retinal Detachment**:
- **Recommendation**:
    - **EMERGENCY MEDICAL DIRECTIVE**:
      - Seek immediate emergency vitreoretinal surgical intervention to prevent permanent blindness.
    - **Surgical Modalities**:
      - **Pneumatic Retinopexy**: For superior uncomplicated tears.
      - **Scleral Buckling**: For inferior or young patient detachments.
      - **Pars Plana Vitrectomy**: For complex or tractional detachments.
    - **Next Steps**:
      - Proceed to eye emergency clinic immediately.
"""

retinitis_pigmentosa = """**For Retinitis Pigmentosa (RP)**:
- **Recommendation**:
    - **Supportive Care & Counseling**:
      - Genetic testing and inherited retinal disease (IRD) expert consultation.
      - Low vision aids and orientation/mobility training.
    - **Medical Management**:
      - Vitamin A palmitate supplementation under strict medical supervision.
      - Gene therapy evaluation (e.g., Luxturna for confirmed bi-allelic RPE65 mutation).
    - **Next Steps**:
      - Referral to Inherited Retinal Disease (IRD) specialist center.
"""

retinoschisis = """**For Retinoschisis**:
- **Recommendation**:
    - **Classification & Monitoring**:
      - Distinguish degenerative senile retinoschisis from X-linked juvenile retinoschisis.
      - Regular peripheral retinal examination to monitor for outer-wall breaks.
    - **Management**:
      - Asymptomatic schisis is typically observed without surgical intervention.
      - Laser photocoagulation or surgery reserved for schisis-detachment progression.
    - **Next Steps**:
      - Retinal periphery check with scleral depression every 6-12 months.
"""

rvo = """**For Retinal Vein Occlusion (RVO)**:
- **Recommendation**:
    - **Systemic Workup**:
      - Cardiovascular assessment: Hypertension, diabetes mellitus, hyperlipidemia, hypercoagulability panel.
    - **Ophthalmic Therapy**:
      - Intravitreal anti-VEGF or dexamethasone implant for macular edema.
      - Sectoral laser photocoagulation for retinal neovascularization.
    - **Next Steps**:
      - Coordinated workup with primary care physician and retina specialist.
"""

vmt = """**For Vitreomacular Traction (VMT)**:
- **Recommendation**:
    - **Observation**:
      - 10-30% of cases resolve spontaneously upon complete posterior vitreous detachment.
    - **Intervention**:
      - Vitrectomy surgery or pharmacologic vitreolysis (ocriplasmin) for persistent symptomatic traction with visual decline.
    - **Next Steps**:
      - OCT monitoring every 2-3 months to track foveal contour.
"""

optic_neuritis = """**For Optic Neuritis**:
- **Recommendation**:
    - **Urgent Evaluation**: See an ophthalmologist or neuro-ophthalmologist within 24–48 hours.
    - **Investigations**: MRI brain and orbits with contrast (to assess demyelination / multiple sclerosis risk), visual fields, colour vision testing, and blood tests (AQP4 / MOG antibodies where indicated).
    - **Treatment Options**:
      - **High-dose IV Corticosteroids** (e.g., methylprednisolone) may speed recovery in selected cases, as decided by the specialist.
    - **Next Steps**:
      - Neurology referral if MRI shows demyelinating lesions; follow-up visual acuity and fields in 4–6 weeks.
"""

papilledema = """**For Papilledema**:
- **Recommendation**:
    - **Emergency Referral**: Optic disc swelling from raised intracranial pressure needs same-day medical assessment.
    - **Investigations**: Blood pressure check, urgent MRI/MRV of the brain, and lumbar puncture with opening pressure if imaging is normal.
    - **Treatment Options**:
      - Treat the underlying cause (tumour, venous sinus thrombosis, hypertension).
      - For Idiopathic Intracranial Hypertension: weight loss and acetazolamide under specialist care.
    - **Next Steps**:
      - Regular visual field monitoring to protect against permanent vision loss.
"""

hypertensive_retinopathy = """**For Hypertensive Retinopathy**:
- **Recommendation**:
    - **Blood Pressure Control**: Measure blood pressure promptly; very high readings with retinal hemorrhages or disc swelling are a medical emergency.
    - **Lifestyle**: Reduce salt intake, exercise regularly, limit alcohol, stop smoking, and take prescribed antihypertensive medication.
    - **Systemic Check-up**: Screen kidney function, heart, and blood sugar, as retinal changes reflect damage elsewhere.
    - **Next Steps**:
      - Repeat fundus examination after blood pressure is controlled (typically in 3–6 months).
"""

ocular_toxoplasmosis = """**For Ocular Toxoplasmosis**:
- **Recommendation**:
    - **Specialist Review**: Uveitis or retina specialist assessment to decide whether the lesion is active or an inactive scar.
    - **Treatment Options**:
      - **Active lesions** near the macula or optic disc: antiparasitic therapy (e.g., trimethoprim-sulfamethoxazole, or pyrimethamine-based regimens) with corticosteroids as prescribed.
      - **Inactive scars**: usually observation only.
    - **Prevention**: Avoid undercooked meat and contact with cat litter; important during pregnancy.
    - **Next Steps**:
      - Return urgently for new floaters, redness, or blurred vision (recurrence).
"""

choroidal_melanoma = """**For Choroidal Melanoma**:
- **Recommendation**:
    - **Urgent Ocular Oncology Referral**: Pigmented choroidal masses need prompt specialist evaluation.
    - **Investigations**: B-scan ultrasound, OCT, fluorescein angiography, and systemic staging (liver imaging).
    - **Treatment Options**:
      - Plaque brachytherapy, proton beam radiotherapy, or enucleation depending on tumour size and location.
    - **Next Steps**:
      - Lifelong surveillance for metastasis as advised by the oncology team.
"""

macular_telangiectasia = """**For Macular Telangiectasia (MacTel)**:
- **Recommendation**:
    - **Retina Specialist Review**: Confirm with OCT, OCT-angiography and fundus autofluorescence.
    - **Treatment Options**:
      - Type 2 MacTel has no cure; monitoring is standard. Anti-VEGF injections are used if secondary neovascularization develops.
    - **Self-Monitoring**: Use an Amsler grid regularly to detect new distortion.
    - **Next Steps**:
      - Screen for diabetes; follow-up OCT every 6–12 months.
"""

optic_disc_drusen = """**For Optic Disc Drusen**:
- **Recommendation**:
    - **Confirm the Diagnosis**: B-scan ultrasound, fundus autofluorescence or OCT to distinguish drusen from true papilledema.
    - **Monitoring**: Visual field testing every 6–12 months, as drusen can slowly cause peripheral field loss.
    - **Treatment Options**:
      - No direct treatment; manage eye pressure if fields worsen.
    - **Next Steps**:
      - Seek urgent care for sudden vision loss (rare vascular complications).
"""

acute_retinal_necrosis = """**For Acute Retinal Necrosis (ARN)**:
- **Recommendation**:
    - **Emergency Referral**: ARN is sight-threatening and needs same-day retina / uveitis specialist care.
    - **Investigations**: Aqueous or vitreous tap for PCR testing (HSV, VZV, CMV).
    - **Treatment Options**:
      - Immediate high-dose antiviral therapy (IV acyclovir or oral valacyclovir), possibly with intravitreal antivirals.
      - Prophylactic laser to reduce retinal detachment risk, as decided by the specialist.
    - **Next Steps**:
      - Close follow-up; the other eye should also be monitored.
"""

RECOMMENDATIONS = {
    'OPTIC_NEURITIS': optic_neuritis,
    'PAPILLEDEMA': papilledema,
    'HYPERTENSIVE_RETINOPATHY': hypertensive_retinopathy,
    'OCULAR_TOXOPLASMOSIS': ocular_toxoplasmosis,
    'CHOROIDAL_MELANOMA': choroidal_melanoma,
    'MACULAR_TELANGIECTASIA': macular_telangiectasia,
    'OPTIC_DISC_DRUSEN': optic_disc_drusen,
    'ACUTE_RETINAL_NECROSIS': acute_retinal_necrosis,
    'AMD': amd,
    'CNV': cnv,
    'CSC': csc,
    'DME': dme,
    'DR': dr,
    'ERM': erm,
    'GLAUCOMA': glaucoma,
    'MACULAR_EDEMA': macular_edema,
    'MACULAR_HOLE': macular_hole,
    'MYOPIC_MACULAR_DEGENERATION': myopic_macular_degeneration,
    'NORMAL': normal,
    'RETINAL_DETACHMENT': retinal_detachment,
    'RETINITIS_PIGMENTOSA': retinitis_pigmentosa,
    'RETINOSCHISIS': retinoschisis,
    'RVO': rvo,
    'VMT': vmt
}