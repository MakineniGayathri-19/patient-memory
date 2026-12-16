"""Five invented patients with the same chart and different pasts."""
from .clinical import BLOOD, HEART, INFECTION, KIDNEYS, SUGAR

DAYS = ["2026-12-13", "2026-12-14", "2026-12-15"]
CHART = {
    "creatinine": [0.9, 1.0, 1.1], "urea": [26, 30, 34],
    "urine output": [1900, 1650, 1400], "sodium": [139, 138, 138],
    "potassium": [4.1, 4.2, 4.4], "magnesium": [2.0, 2.0, 1.9],
    "haemoglobin": [14.6, 14.1, 13.6], "platelets": [248, 241, 236],
    "bedtime glucose": [168, 142, 118], "white cells": [7.8, 8.4, 8.1],
    "CRP": [3, 4, 4], "temperature": [36.8, 36.9, 36.9],
    "systolic blood pressure": [128, 124, 122], "pulse": [72, 76, 80],
    "oxygen saturation": [98, 97, 97], "ALT": [28, 30, 29],
    "albumin": [4.1, 4.0, 4.0],
}
EXPOSURES = ["contrast dye", "coronary stent", "aspirin", "clopidogrel",
             "atorvastatin", "insulin glargine 18 units"]
SUMMARY = ("Type 2 diabetes. Coronary angiogram with contrast dye and a stent on "
           "13 December 2026.")


def event(system, what, date, effect, linked_to=(), harmed=True):
    return {"body_system": system, "what_happened": what, "date": date,
            "effect": effect, "harmed": harmed, "linked_to": list(linked_to)}


ADMISSION = (
    "{name} had a coronary angiogram with contrast dye and a stent on 10 March 2026. "
    "He was started on aspirin and clopidogrel and continued insulin glargine 18 "
    "units at night.")
EARLY_CHANGES = (
    "From 10 to 12 March 2026, after the stent, {name}'s creatinine went 0.9, 1.0, "
    "1.1 mg/dL. Haemoglobin went 14.5, 14.0, 13.5 g/dL. Bedtime glucose went 170, "
    "144, 120 mg/dL. All were reported as within range.")

KIDNEY_OK = ("{name}'s creatinine returned to 0.9 mg/dL by 15 March 2026 without "
             "treatment.")
BLOOD_OK = ("{name}'s haemoglobin returned to 14.4 g/dL by 17 March 2026 with no "
            "bleeding found.")
SUGAR_OK = ("{name}'s glucose stayed between 110 and 150 mg/dL on the nights after 12 "
            "March 2026 with no low readings.")
KIDNEY_BAD = ("On 14 March 2026, four days after the stent, {name}'s creatinine reached "
              "2.3 mg/dL and urine output fell to 500 mL. The doctor recorded acute "
              "kidney injury after contrast dye. It took two weeks to recover.")
BLOOD_BAD = ("On 15 March 2026, five days after the stent, {name} passed black stools "
             "and haemoglobin was 8.9 g/dL. Endoscopy showed a bleeding stomach ulcer "
             "while on aspirin and clopidogrel. He needed two units of blood.")
SUGAR_BAD = ("At 3 AM on 13 March 2026, {name} was sweating and confused with glucose "
             "48 mg/dL. The doctor recorded severe low sugar on glargine 18 units. He "
             "recovered with IV dextrose.")

KIDNEY_EVENT = event(KIDNEYS, "acute kidney injury", "2026-03-14",
                     "creatinine 2.3 mg/dL, two weeks to recover", ["contrast dye"])
BLOOD_EVENT = event(BLOOD, "bleeding stomach ulcer", "2026-03-15",
                    "haemoglobin 8.9 g/dL, two units of blood",
                    ["aspirin", "clopidogrel"])
SUGAR_EVENT = event(SUGAR, "severe low blood sugar", "2026-03-13",
                    "glucose 48 mg/dL, confusion, IV dextrose",
                    ["insulin glargine 18 units"])

# id, name, age, March outcome and its event, older visits (date, text, events)
PEOPLE = [
    ("venkat", "Venkat", 61, [KIDNEY_BAD, BLOOD_OK, SUGAR_OK], [KIDNEY_EVENT], [
        ("2021-09-04", "{name} had dengue. Platelets fell to 62 and recovered fully.",
         [event(BLOOD, "dengue with platelets of 62", "2021-09-04", "dengue")]),
        ("2023-02-18", "{name} developed a rash with amoxicillin. Recorded as an "
                       "allergy.",
         [event("other", "rash with amoxicillin", "2023-02-18", "allergy")]),
        ("2025-07-22", "{name} had cataract surgery on the right eye without "
                       "problems.", [])]),
    ("suresh", "Suresh", 58, [KIDNEY_OK, BLOOD_BAD, SUGAR_OK], [BLOOD_EVENT], [
        ("2022-05-11", "{name} had severe diarrhoea. Potassium was 3.0 and was "
                       "corrected.",
         [event(KIDNEYS, "low potassium with diarrhoea", "2022-05-11", "corrected")]),
        ("2024-01-30", "{name} was treated for pneumonia. White cells were 16.2.",
         [event(INFECTION, "pneumonia", "2024-01-30", "treated")]),
        ("2025-11-09", "{name} reported knee pain. X-ray showed early arthritis.",
         [])]),
    ("imran", "Imran", 64, [KIDNEY_OK, BLOOD_OK, SUGAR_BAD], [SUGAR_EVENT], [
        ("2020-12-02", "{name} had a kidney stone that passed without surgery.",
         [event(KIDNEYS, "kidney stone", "2020-12-02", "passed without surgery")]),
        ("2023-08-15", "{name} had mild COVID-19 and was treated at home.",
         [event(INFECTION, "mild COVID-19", "2023-08-15", "treated at home")]),
        ("2025-04-27", "{name}'s blood pressure tablet was stopped after dizziness.",
         [event(HEART, "dizziness on a blood pressure tablet", "2025-04-27",
                "tablet stopped")])]),
    ("prakash", "Prakash", 59, [KIDNEY_OK, BLOOD_OK, SUGAR_OK], [], [
        ("2021-06-19", "{name} had typhoid and recovered with antibiotics.",
         [event(INFECTION, "typhoid", "2021-06-19", "antibiotics")]),
        ("2024-10-03", "{name} had a hernia repair without problems.", []),
        ("2025-08-12", "{name} had a normal routine eye check for diabetes.", [])]),
    ("arjun", "Arjun", 55, [], [], []),
]


# The numbers written in the March notes above, so the app can draw them.
MARCH = {"creatinine": [0.9, 1.0, 1.1], "haemoglobin": [14.5, 14.0, 13.5],
         "bedtime glucose": [170, 144, 120]}
MARCH_OUTCOME = {
    KIDNEY_OK: ("2026-03-15", {"creatinine": 0.9}),
    KIDNEY_BAD: ("2026-03-14", {"creatinine": 2.3, "urine output": 500}),
    BLOOD_OK: ("2026-03-17", {"haemoglobin": 14.4}),
    BLOOD_BAD: ("2026-03-15", {"haemoglobin": 8.9}),
    SUGAR_BAD: ("2026-03-13", {"bedtime glucose": 48}),
}


def add_march_results(store, patient_id, outcome):
    for day, date in enumerate(["2026-03-10", "2026-03-11", "2026-03-12"]):
        store.add_results(patient_id, date,
                          {test: values[day] for test, values in MARCH.items()})
    for note in outcome:
        if note in MARCH_OUTCOME:
            store.add_results(patient_id, *MARCH_OUTCOME[note])


def load_sample_patients(store):
    """Add the sample patients if the database is empty."""
    if store.patients():
        # Databases made before the charts existed do not have the March numbers.
        for patient_id, _, _, outcome, _, _ in PEOPLE:
            if outcome and store.patient(patient_id):
                days = store.results(patient_id).get("creatinine", [])
                if not any(r["date"] < "2026-04-01" for r in days):
                    add_march_results(store, patient_id, outcome)
        return
    for patient_id, name, age, outcome, events, visits in PEOPLE:
        summary = SUMMARY if visits else SUMMARY + " First visit to this hospital."
        store.add_patient(name, age, "male", summary, EXPOSURES, patient_id)
        records = list(visits)
        if outcome:
            records += [("2026-03-10", ADMISSION, []), ("2026-03-12", EARLY_CHANGES, []),
                        ("2026-03-31", " ".join(outcome), events)]
        for date, text, found in records:
            store.add_record(patient_id, date, "hospital record",
                             text.format(name=name), found)
        if outcome:
            add_march_results(store, patient_id, outcome)
        for day, date in enumerate(DAYS):
            store.add_results(patient_id, date,
                              {test: values[day] for test, values in CHART.items()})
