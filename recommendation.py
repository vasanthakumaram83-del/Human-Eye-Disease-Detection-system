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


# ---------------------------------------------------------------------------
# External eye (anterior segment / eyelid) conditions
# ---------------------------------------------------------------------------
blepharitis = """**For Blepharitis**:
- **Recommendation**:
    - **Lid Hygiene**: Warm compresses for 5-10 minutes twice daily, then gentle lid-margin cleaning with diluted baby shampoo or lid wipes.
    - **Avoid**: Eye make-up and contact lenses during flare-ups; do not rub the eyes.
    - **Treatment Options**:
      - Lubricating eye drops for associated dry eye.
      - Antibiotic ointment or oral antibiotics if prescribed by an eye doctor for persistent cases.
      - Treat associated conditions such as dandruff, rosacea or Demodex mites.
    - **Next Steps**:
      - Blepharitis is usually chronic; continue lid hygiene daily. See an ophthalmologist if vision changes or pain develops.
"""

cataract = """**For Cataract**:
- **Recommendation**:
    - **Eye Examination**: Full slit-lamp examination and vision assessment by an ophthalmologist.
    - **Early Stage**: Updated glasses, brighter reading light and anti-glare sunglasses can help.
    - **Treatment Options**:
      - **Cataract surgery** (phacoemulsification with intraocular lens implant) when vision affects daily activities. It is safe and very effective.
    - **Risk Reduction**: Control diabetes, stop smoking, and wear UV-protective sunglasses.
    - **Next Steps**:
      - Plan surgery with your eye doctor; regular follow-up until then.
"""

ectropion = """**For Ectropion** (outward-turned eyelid):
- **Recommendation**:
    - **Eye Protection**: Frequent lubricating eye drops by day and ointment at night to prevent dryness and exposure.
    - **Avoid**: Wiping the eye downward, which can worsen the lid sag.
    - **Treatment Options**:
      - Eyelid surgery (oculoplastic lid-tightening procedure) is the definitive treatment.
      - Temporary taping of the lid may be advised before surgery.
    - **Next Steps**:
      - See an oculoplastic / eye surgeon; seek urgent care if the eye becomes painful, very red or vision drops.
"""

pterygium = """**For Pterygium**:
- **Recommendation**:
    - **UV Protection**: Wear wrap-around sunglasses and a hat outdoors; avoid dust and wind exposure.
    - **Symptom Relief**: Lubricating eye drops; short courses of anti-inflammatory drops if prescribed.
    - **Treatment Options**:
      - Surgical excision with conjunctival autograft if it grows toward the pupil, affects vision or causes astigmatism.
    - **Next Steps**:
      - Regular check-ups to monitor growth over the cornea.
"""

ptosis = """**For Ptosis** (drooping upper eyelid):
- **Recommendation**:
    - **Medical Evaluation**: An ophthalmologist should find the cause (age-related, congenital, nerve or muscle problem).
    - **⚠️ Urgent**: Sudden ptosis with double vision, headache, a large pupil or weakness needs emergency care (possible nerve palsy or stroke).
    - **Treatment Options**:
      - Ptosis surgery (levator muscle repair or frontalis sling) when it blocks vision.
      - Treatment of any underlying condition (e.g., myasthenia gravis).
    - **Next Steps**:
      - Children with ptosis must be checked early to prevent lazy eye (amblyopia).
"""

stye = """**For Stye (Hordeolum)**:
- **Recommendation**:
    - **Warm Compresses**: Clean warm compress for 10-15 minutes, 3-4 times a day, to help it drain naturally.
    - **Hygiene**: Do not squeeze or pop the stye; avoid eye make-up and contact lenses until healed.
    - **Treatment Options**:
      - Antibiotic ointment if prescribed; oral antibiotics if the infection spreads to the eyelid.
      - Incision and drainage by a doctor if it does not settle in 1-2 weeks.
    - **Next Steps**:
      - See a doctor if swelling spreads, vision is affected or fever develops.
"""

heterochromia = """**For Heterochromia** (different iris colours):
- **Recommendation**:
    - **Usually Harmless**: Heterochromia present from birth and stable over time is usually a benign genetic trait.
    - **Medical Check**: New or changing heterochromia needs an eye examination to rule out inflammation (uveitis), glaucoma, injury, iris tumour or certain medications.
    - **Treatment Options**:
      - No treatment needed for benign heterochromia; coloured contact lenses are optional for cosmetic reasons.
      - Treat the underlying cause if one is found.
    - **Next Steps**:
      - Routine eye check-ups; report any change in eye colour or vision.
"""

iris_coloboma = """**For Iris Coloboma**:
- **Recommendation**:
    - **Full Eye Examination**: Dilated examination to check whether the coloboma also involves the retina, choroid or optic nerve.
    - **Light Sensitivity**: Sunglasses, tinted glasses or special cosmetic/pinhole contact lenses can reduce glare.
    - **Treatment Options**:
      - Glasses for any refractive error; patching if amblyopia (lazy eye) is present in children.
      - Surgical iris repair in selected cases.
    - **Next Steps**:
      - Regular follow-up; children may need genetic / paediatric evaluation for associated conditions.
"""

chalazion = """**For Chalazion**:
- **Recommendation**:
    - **Warm Compresses**: 10-15 minutes, 3-4 times daily, followed by gentle lid massage.
    - **Hygiene**: Keep eyelids clean; do not squeeze the lump.
    - **Treatment Options**:
      - Steroid injection or minor surgical incision and curettage if it persists beyond 4-6 weeks.
      - Treat underlying blepharitis to prevent recurrence.
    - **Next Steps**:
      - See an eye doctor if it recurs in the same place (a biopsy may be needed) or affects vision.
"""

arcus_senilis = """**For Arcus Senilis** (grey-white ring around the cornea):
- **Recommendation**:
    - **Usually Harmless**: Common and age-related in people over 50; it does not affect vision.
    - **Check Cholesterol**: If seen before age 50 (arcus juvenilis), get a blood lipid test, as it can indicate high cholesterol.
    - **Treatment Options**:
      - No eye treatment is needed.
      - Manage cholesterol, diet and heart health as advised by a physician.
    - **Next Steps**:
      - Routine eye and general health check-ups.
"""

leukocoria = """**For Leukocoria** (white pupil reflex):
- **⚠️ URGENT**: A white pupil needs prompt examination by an ophthalmologist.
- **Recommendation**:
    - **In Children**: Leukocoria can be a sign of retinoblastoma (eye cancer), congenital cataract or retinal disease. **Same-week paediatric ophthalmology referral is essential.**
    - **In Adults**: Usually due to a mature cataract, but retinal detachment or other causes must be ruled out.
    - **Treatment Options**:
      - Depends on the cause (cataract surgery, cancer treatment, retinal surgery).
    - **Next Steps**:
      - Dilated eye examination and imaging (ultrasound / OCT) as advised by the specialist.
"""

pinguecula = """**For Pinguecula**:
- **Recommendation**:
    - **UV and Dust Protection**: Wear sunglasses outdoors; avoid wind and dust exposure.
    - **Symptom Relief**: Lubricating eye drops for irritation or dryness.
    - **Treatment Options**:
      - Short course of anti-inflammatory drops if it becomes inflamed (pingueculitis).
      - Surgical removal is rarely needed (only if very irritating or cosmetically bothersome).
    - **Next Steps**:
      - Monitor for growth onto the cornea (which would make it a pterygium).
"""

subconjunctival_hemorrhage = """**For Subconjunctival Hemorrhage** (bleeding on the white of the eye):
- **Recommendation**:
    - **Usually Harmless**: It looks alarming but normally clears by itself in 1-3 weeks without affecting vision.
    - **Avoid**: Rubbing the eye; artificial tears can soothe mild irritation.
    - **Medical Check Needed If**:
      - It follows an eye injury, there is pain or reduced vision, or it keeps recurring.
      - You have high blood pressure or take blood thinners (check BP and clotting tests).
    - **Next Steps**:
      - See an eye doctor if it does not fade within 2-3 weeks.
"""

corneal_ulcer = """**For Corneal Ulcer**:
- **⚠️ URGENT**: A corneal ulcer is a sight-threatening emergency. See an ophthalmologist the same day.
- **Recommendation**:
    - **Stop**: Remove contact lenses immediately and do not wear them until cleared by the doctor.
    - **Investigations**: Corneal scraping for culture to identify bacteria, fungus or virus.
    - **Treatment Options**:
      - Intensive antibiotic, antifungal or antiviral eye drops as prescribed (often hourly at first).
      - Do NOT use steroid drops unless prescribed by the eye specialist.
    - **Next Steps**:
      - Daily follow-up until healing starts; scarring may later need corneal transplant in severe cases.
"""

entropion = """**For Entropion** (inward-turned eyelid):
- **Recommendation**:
    - **Protect the Cornea**: Lubricating drops and ointment; the eyelashes rubbing the eye can scratch the cornea.
    - **Temporary Relief**: Taping the lower lid outward or a bandage contact lens as advised by the doctor.
    - **Treatment Options**:
      - Eyelid surgery (oculoplastic correction) is the definitive treatment.
    - **Next Steps**:
      - Seek urgent care for eye pain, increasing redness or reduced vision (possible corneal ulcer).
"""

normal_eye = """**For a Normal (Healthy) Eye**:
- **Result**: No visible external eye disease was detected in this photo.
- **Recommendation**:
    - **Routine Check-ups**: A comprehensive eye examination every 1-2 years (yearly if diabetic or over 40).
    - **Eye Care Habits**: Follow the 20-20-20 rule for screens, wear UV-protective sunglasses outdoors, and keep hands clean before touching the eyes.
    - **Healthy Lifestyle**: Eat leafy greens and fish (omega-3), stay hydrated, sleep well, and do not smoke.
    - **Note**: A normal outside appearance does not rule out internal eye diseases such as glaucoma or retinal problems.
    - **Next Steps**:
      - See an eye doctor if you notice blurred vision, pain, redness, flashes or floaters.
"""

RECOMMENDATIONS = {
    'NORMAL_EYE': normal_eye,
    'BLEPHARITIS': blepharitis,
    'CATARACT': cataract,
    'ECTROPION': ectropion,
    'PTERYGIUM': pterygium,
    'PTOSIS': ptosis,
    'STYE': stye,
    'HETEROCHROMIA': heterochromia,
    'IRIS_COLOBOMA': iris_coloboma,
    'CHALAZION': chalazion,
    'ARCUS_SENILIS': arcus_senilis,
    'LEUKOCORIA': leukocoria,
    'PINGUECULA': pinguecula,
    'SUBCONJUNCTIVAL_HEMORRHAGE': subconjunctival_hemorrhage,
    'CORNEAL_ULCER': corneal_ulcer,
    'ENTROPION': entropion,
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