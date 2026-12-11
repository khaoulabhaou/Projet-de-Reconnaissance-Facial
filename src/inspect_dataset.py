
import os

DATASET_PATH = "E:/books/DATA SCIENCE/AI/Projet-de-Reconnaissance-Facial/data/row/lfw_funneled"

print("===== DATASET INSPECTION =====")

total_persons = 0
total_images = 0

for person in os.listdir(DATASET_PATH):

    person_path = os.path.join(DATASET_PATH, person)

    if os.path.isdir(person_path):

        total_persons += 1

        images = os.listdir(person_path)

        print(f"\nPersonne : {person}")
        print(f"Nombre de fichiers : {len(images)}")

        for image in images:
            print(" -", image)
            total_images += 1
print("\n===== SUMMARY =====")
print("Nombre de personnes :", total_persons)
print("Nombre total de fichiers :", total_images)
