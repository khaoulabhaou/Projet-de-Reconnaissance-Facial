
import os
import cv2
import pandas as pd

# DATASET_PATH = "../data/row/lfw_funneled"
DATASET_PATH = "E:/books/DATA SCIENCE/AI/Projet-de-Reconnaissance-Facial/data/row/lfw_funneled"

# Formats autorises
VALID_FORMATS = (".jpg", ".jpeg", ".png")
results = []
for person in os.listdir(DATASET_PATH):
    person_path = os.path.join(DATASET_PATH, person)
    if not os.path.isdir(person_path):
        continue
    for filename in os.listdir(person_path):
        image_path = os.path.join(person_path, filename)
        # Verifier le format
        extension = os.path.splitext(filename)[1].lower()
        if extension not in VALID_FORMATS:
            status = "Format invalide"
            width = None
            height = None

        else:
            # Lire l'image
            image = cv2.imread(image_path)

            if image is None:
                status = "Image corrompue"
                width = None
                height = None

            else:
                status = "Valide"
                height, width = image.shape[:2]

        results.append({
            "person_id": person,
            "filename": filename,
            "format": extension,
            "width": width,
            "height": height,
            "status": status
        })

# Creer DataFrame
df = pd.DataFrame(results)

# Enregistrer le rapport
os.makedirs("../reports", exist_ok=True)

df.to_csv(
    "../reports/dataset_report.csv",
    index=False
)

print("===== CLEANING REPORT =====")
print(df["status"].value_counts())

print("\nTotal images :", len(df))
print("Rapport sauvegarde dans reports/dataset_report.csv")
