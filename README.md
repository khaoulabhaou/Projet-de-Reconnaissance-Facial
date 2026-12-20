# FaceSecure AI

**Un système intelligent d'authentification basé sur la reconnaissance faciale et la vérification par mot de passe.**

FaceSecure AI est une application web conçue pour offrir aux utilisateurs une méthode d'authentification sécurisée et pratique. Elle combine l'authentification classique par adresse e-mail et mot de passe avec la technologie de reconnaissance faciale.

Le système permet aux utilisateurs de créer un compte, d'enregistrer des images de référence de leur visage à l'aide de leur caméra et d'utiliser la reconnaissance faciale comme méthode d'authentification.

---

## Table des matières

- [Présentation du projet](#présentation-du-projet)
- [Objectifs](#objectifs)
- [Fonctionnalités principales](#fonctionnalités-principales)
- [Fonctionnement du système](#fonctionnement-du-système)
- [Technologies utilisées](#technologies-utilisées)
- [Architecture du système](#architecture-du-système)
- [Structure du projet](#structure-du-projet)
- [Installation](#installation)
- [Exécution de l'application](#exécution-de-lapplication)
- [Sécurité](#sécurité)
- [Tests](#tests)
- [Améliorations futures](#améliorations-futures)
- [Équipe du projet](#équipe-du-projet)
- [Encadrant](#encadrant)

---

## Présentation du projet

FaceSecure AI a pour objectif d'améliorer le processus d'authentification en intégrant l'intelligence artificielle dans une application web.

Au lieu de se baser uniquement sur les mots de passe, l'application propose une méthode d'authentification supplémentaire basée sur la reconnaissance faciale.

L'utilisateur peut créer un compte en renseignant ses informations personnelles et en capturant trois images de référence de son visage. Ces images sont utilisées comme données de référence lors du processus de reconnaissance faciale.

L'application combine un frontend développé avec React, un backend développé avec Flask, une base de données et des technologies de vision par ordinateur pour gérer l'authentification et les données faciales.

## Objectifs

Les principaux objectifs de FaceSecure AI sont :

- Développer une plateforme d'authentification accessible via le web.
- Intégrer la reconnaissance faciale dans le processus d'authentification.
- Permettre aux utilisateurs d'enregistrer leur visage à l'aide d'une caméra.
- Combiner l'authentification classique par mot de passe avec l'authentification faciale.
- Stocker et gérer les informations des utilisateurs de manière sécurisée.
- Proposer une interface simple et facile à utiliser.
- Explorer l'utilisation de l'intelligence artificielle dans la vérification d'identité.

## Fonctionnalités principales

### 1. Inscription des utilisateurs

Les utilisateurs peuvent créer un compte en renseignant leurs informations personnelles, notamment :

- Nom
- Adresse e-mail
- Mot de passe

### 2. Enregistrement facial

L'utilisateur peut activer sa caméra et capturer trois images de référence de son visage.

L'application utilise la Camera API du navigateur pour accéder à la caméra et Canvas pour capturer les images.

Les images capturées sont ensuite transmises au backend pour être traitées et enregistrées.

### 3. Authentification par mot de passe

Les utilisateurs peuvent s'authentifier en utilisant leur adresse e-mail et leur mot de passe enregistrés.

### 4. Reconnaissance faciale

L'application utilise des technologies de reconnaissance faciale pour analyser un visage capturé et le comparer aux données faciales déjà enregistrées.

Le système détermine si le visage détecté correspond à celui d'un utilisateur enregistré.

### 5. Interface web interactive

La plateforme comprend plusieurs pages :

- **Home :** Présente la plateforme FaceSecure AI et son objectif.
- **About :** Fournit des informations sur le projet et son utilité.
- **How It Works :** Explique les différentes étapes du fonctionnement du système.
- **Signup :** Permet aux utilisateurs de créer un compte et d'enregistrer leurs images faciales.
- **Authentication :** Propose les interfaces d'authentification par mot de passe et par reconnaissance faciale.

---

## Fonctionnement du système

L'application repose sur deux processus principaux.

### A. Processus d'inscription

1. L'utilisateur accède à la page d'inscription.
2. Il renseigne ses informations personnelles.
3. Il active la caméra.
4. L'application capture trois images de référence de son visage.
5. Les images sont envoyées au backend Flask.
6. Le backend traite les informations et enregistre les données nécessaires.

### B. Processus d'authentification

1. L'utilisateur accède à l'interface d'authentification.
2. Il choisit la méthode d'authentification disponible.
3. Pour l'authentification par mot de passe, il saisit ses identifiants.
4. Pour l'authentification faciale, la caméra capture son visage.
5. Le backend traite l'image capturée.
6. Le système de reconnaissance faciale compare le visage avec les données faciales enregistrées.
7. L'application affiche le résultat de l'authentification.

---

## Technologies utilisées

### Frontend

| Technologie | Utilisation |
|---|---|
| React.js | Développement de l'interface utilisateur |
| Vite | Outil de développement et de compilation du frontend |
| JavaScript (JSX) | Logique de l'application et création des composants |
| Tailwind CSS | Mise en forme de l'interface |
| React Router | Navigation entre les différentes pages |
| Framer Motion | Animations et transitions |
| Lucide React | Icônes de l'interface |
| Camera API | Accès à la caméra de l'utilisateur |
| Canvas API | Capture des images faciales |

### Backend

| Technologie | Utilisation |
|---|---|
| Python | Langage de programmation du backend |
| Flask | Développement de l'application backend |
| Flask-CORS | Gestion des requêtes entre différentes origines |

### Base de données

| Technologie | Utilisation |
|---|---|
| SQLite | Stockage des données de l'application |

### Intelligence artificielle et vision par ordinateur

| Technologie | Utilisation |
|---|---|
| TensorFlow | Framework de machine learning |
| Keras | Création et utilisation de modèles de deep learning |
| OpenCV | Traitement d'images et détection de visages |
| NumPy | Opérations numériques et traitement des données d'images |
| Pillow | Manipulation et traitement des images |
| Google Colab | Expérimentation et développement du modèle |

### Sécurité

| Technologie | Utilisation |
|---|---|
| PyJWT | Gestion des JSON Web Tokens |
| Cryptography | Opérations cryptographiques |
| Fernet | Chiffrement des données |
| Hachage des mots de passe | Protection des mots de passe des utilisateurs |

### Tests et outils de développement

- Pytest
- Git
- GitHub
- Apache

---

## Architecture du système

FaceSecure AI adopte une architecture basée sur la séparation entre le frontend et le backend.

### Couche Frontend

L'application React fournit l'interface permettant aux utilisateurs d'interagir avec la plateforme.

Elle gère la navigation, les formulaires, l'accès à la caméra, la capture des images et l'affichage des résultats d'authentification.

### Couche Backend

L'application Flask reçoit les requêtes provenant du frontend et assure la gestion des opérations côté serveur.

Elle prend en charge les opérations liées aux utilisateurs, les demandes d'authentification, le traitement des images ainsi que la communication avec la base de données et les composants de reconnaissance faciale.

### Couche Base de données

SQLite est utilisée pour stocker les données structurées de l'application, notamment les informations des utilisateurs et les données nécessaires au processus d'authentification.

### Couche de reconnaissance faciale

Le composant de reconnaissance faciale traite les images à l'aide de technologies de vision par ordinateur et de deep learning.

Son rôle est d'identifier et de comparer les informations faciales lors du processus d'authentification.

---

## Structure du projet

Voici une structure indicative de l'organisation du projet :

```text
FaceSecure-AI/
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── assets/
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── backend/
│   ├── app.py
│   ├── database/
│   ├── models/
│   ├── recognition/
│   ├── routes/
│   └── requirements.txt
│
├── model/
│
├── tests/
│
├── .gitignore
└── README.md
```

*Remarque : Cette structure est proposée à titre indicatif. Elle doit être adaptée à l'organisation réelle des dossiers et des fichiers du projet.*

---

## Installation

### Prérequis

Avant d'installer le projet, assurez-vous de disposer des outils suivants :

- Python
- Node.js et npm
- Git
- Un navigateur web récent prenant en charge l'accès à la caméra.

### 1. Cloner le dépôt GitHub

```bash
git clone <URL_DE_VOTRE_DEPOT_GITHUB>
```

Accéder au dossier du projet :

```bash
cd FaceSecure-AI
```

### 2. Installer les dépendances du frontend

Accéder au dossier frontend :

```bash
cd frontend
```

Installer les dépendances :

```bash
npm install
```

### 3. Installer les dépendances du backend

Ouvrir un autre terminal et accéder au dossier backend :

```bash
cd backend
```

Créer un environnement virtuel :

```bash
python -m venv venv
```

Activer l'environnement virtuel sous Windows :

```bash
venv\Scripts\activate
```

Installer les dépendances Python :

```bash
pip install -r requirements.txt
```

---

## Exécution de l'application

Le frontend et le backend doivent être lancés séparément.

### Lancer le Backend

Depuis le dossier backend, activer l'environnement virtuel et exécuter l'application Flask à partir de son fichier principal.

Par exemple :

```bash
python app.py
```

### Lancer le Frontend

Depuis le dossier frontend :

```bash
npm run dev
```

Ouvrir ensuite dans le navigateur l'adresse locale affichée par Vite.

**Remarque :** Les commandes et les noms des fichiers d'exécution doivent correspondre à la configuration réelle du projet.

---

## Sécurité

La sécurité constitue un aspect important de FaceSecure AI, car l'application manipule des informations personnelles et des données faciales.

Le projet utilise ou intègre les technologies de sécurité suivantes :

- Le hachage des mots de passe afin d'éviter leur stockage en texte brut.
- JWT pour l'authentification basée sur des jetons.
- Le chiffrement Fernet pour protéger les données sensibles concernées.
- Flask-CORS pour gérer les communications entre différentes origines.

L'accès à la caméra nécessite l'autorisation de l'utilisateur depuis son navigateur.

Les images faciales et les données d'authentification doivent être manipulées avec précaution et ne doivent pas être exposées publiquement.

---

## Tests

Pytest est utilisé pour effectuer les tests du backend.

Les tests peuvent porter sur :

- L'inscription des utilisateurs.
- L'authentification par mot de passe.
- Le traitement des requêtes du backend.
- Le traitement lié à la reconnaissance faciale.
- Les opérations sur la base de données.
- Les réponses du système d'authentification.

Pour lancer les tests disponibles depuis l'environnement backend :

```bash
pytest
```

---

## Améliorations futures

Plusieurs améliorations peuvent être envisagées pour faire évoluer le projet :

- Améliorer la précision de la reconnaissance faciale.
- Ajouter un système de détection de présence réelle (*Liveness Detection*) afin de limiter les tentatives d'usurpation à l'aide de photographies.
- Améliorer la reconnaissance dans différentes conditions d'éclairage.
- Ajouter un système de journalisation des authentifications.
- Améliorer la gestion des erreurs et les messages destinés aux utilisateurs.
- Renforcer la confidentialité et la protection des données.
- Optimiser les performances de l'application.

---

## Équipe du projet

Ce projet a été réalisé par :

1. [Khaoula Bhaou](https://github.com/khaoulabhaou)
2. [Khadija Echouiaar](https://github.com/kechouiaar-ops)
3. [Tanirt Lachgar](https://github.com/tanirt-lachgar)
4. [Noura Baihamou](https://github.com/nawalban777-png)
5. [Nadia Errafiyi](https://github.com/nadiaerrafiy68)
6. [Nouhaila Bouallal](https://github.com/NouhailaBouallal)

## Encadrant

**M. Louriga Zineedine**

---

**FaceSecure AI — Combiner l'intelligence artificielle et les technologies web pour une authentification plus intelligente.**
