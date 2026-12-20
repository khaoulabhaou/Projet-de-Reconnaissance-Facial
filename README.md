# FaceSecure AI

**An intelligent authentication system using facial recognition and password verification.**

FaceSecure AI is a web-based application designed to provide users with a secure and convenient way to authenticate themselves. It combines traditional email/password authentication with facial recognition technology.

The system allows users to create an account, register facial reference images using their camera, and use facial recognition as an authentication method.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Objectives](#objectives)
- [Main Features](#main-features)
- [How It Works](#how-it-works)
- [Technologies Used](#technologies-used)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [Security](#security)
- [Testing](#testing)
- [Future Improvements](#future-improvements)
- [Team](#team)
- [Supervisor](#supervisor)

---

## Project Overview

FaceSecure AI aims to improve the authentication process by integrating artificial intelligence into a web application.

Instead of relying only on passwords, the application provides an additional authentication method based on facial recognition.

Users can register with their personal information and capture three facial reference images. These images are used as reference data during the facial recognition process.

The application combines a React frontend, a Flask backend, a database, and computer vision technologies to manage authentication and facial data.

## Objectives

The main objectives of FaceSecure AI are:

- Develop a web-based authentication platform.
- Integrate facial recognition into the authentication process.
- Allow users to register their faces using a camera.
- Combine traditional password authentication with facial authentication.
- Store and manage user information securely.
- Provide a simple and user-friendly interface.
- Explore the use of artificial intelligence in identity verification.

## Main Features

### 1. User Registration

Users can create an account by providing their personal information, including:

- Name
- Email address
- Password

### 2. Facial Registration

Users can activate their camera and capture three facial reference images.

The application uses the browser Camera API to access the camera and Canvas to capture images.

These images are transmitted to the backend for processing and registration.

### 3. Password Authentication

Users can authenticate using their registered email address and password.

### 4. Facial Recognition

The application uses facial recognition technologies to analyze a captured face and compare it with registered facial data.

The system determines whether the detected face matches a registered user.

### 5. Interactive Web Interface

The platform includes several pages:

- **Home:** Introduces the FaceSecure AI platform.
- **About:** Explains the project and its purpose.
- **How It Works:** Describes the authentication process.
- **Signup:** Allows users to create accounts and register facial images.
- **Authentication:** Provides the password and facial authentication interface.

---

## How It Works

The application follows two main processes.

### A. Registration Process

1. The user opens the registration page.
2. The user enters their personal information.
3. The user activates the camera.
4. The application captures three facial reference images.
5. The images are sent to the Flask backend.
6. The backend processes the information and stores the necessary data.

### B. Authentication Process

1. The user opens the authentication interface.
2. The user chooses the available authentication method.
3. For password authentication, the user enters their credentials.
4. For facial authentication, the camera captures the user's face.
5. The backend processes the captured image.
6. The facial recognition system compares the face with registered facial data.
7. The application returns the authentication result.

---

## Technologies Used

### Frontend

| Technology | Purpose |
|---|---|
| React.js | Building the user interface |
| Vite | Frontend development and build tool |
| JavaScript (JSX) | Application logic and components |
| Tailwind CSS | Interface styling |
| React Router | Navigation between pages |
| Framer Motion | Animations and transitions |
| Lucide React | Interface icons |
| Camera API | Accessing the user's camera |
| Canvas API | Capturing facial images |

### Backend

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Creating the backend application |
| Flask-CORS | Managing cross-origin requests |

### Database

| Technology | Purpose |
|---|---|
| SQLite | Storing application data |

### Artificial Intelligence and Computer Vision

| Technology | Purpose |
|---|---|
| TensorFlow | Machine learning framework |
| Keras | Building and working with deep learning models |
| OpenCV | Image processing and face detection |
| NumPy | Numerical operations and image data processing |
| Pillow | Image manipulation and processing |
| Google Colab | Model experimentation and development |

### Security

| Technology | Purpose |
|---|---|
| PyJWT | JSON Web Token handling |
| Cryptography | Cryptographic operations |
| Fernet | Data encryption |
| Password Hashing | Protecting user passwords |

### Testing and Development Tools

- Pytest
- Git
- GitHub
- Apache

---

## System Architecture

FaceSecure AI follows a frontend-backend architecture.

### Frontend Layer

The React application provides the interface through which users interact with the platform.

It handles navigation, form inputs, camera access, image capture, and the display of authentication results.

### Backend Layer

The Flask application receives requests from the frontend and manages the application's backend operations.

It handles user-related operations, authentication requests, image processing, and communication with the database and facial recognition components.

### Database Layer

SQLite is used to store the application's structured data, including user information and the data required by the authentication process.

### Facial Recognition Layer

The facial recognition component processes facial images using computer vision and deep learning technologies.

Its purpose is to identify and compare facial information during authentication.

---

## Project Structure

The following is a suggested organization of the project:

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

*Note: This structure is illustrative. Update it to match the actual folders and files in the repository.*

---

## Installation

### Prerequisites

Before installing the project, make sure the following tools are available:

- Python
- Node.js and npm
- Git
- A modern web browser with camera access

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

Navigate to the project directory:

```bash
cd FaceSecure-AI
```

### 2. Install Frontend Dependencies

Navigate to the frontend directory:

```bash
cd frontend
```

Install the required packages:

```bash
npm install
```

### 3. Install Backend Dependencies

Open another terminal and navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

---

## Running the Application

The frontend and backend must be started separately.

### Start the Backend

From the backend directory, activate the virtual environment and run the Flask application using its configured entry point.

For example:

```bash
python app.py
```

### Start the Frontend

From the frontend directory:

```bash
npm run dev
```

Open the local URL displayed by Vite in your browser.

**Important:** The exact commands and entry-point filenames should match the configuration of the repository.

---

## Security

Security is an important part of FaceSecure AI because the application handles personal information and facial data.

The project uses or integrates the following security technologies:

- Password hashing to avoid storing passwords as plain text.
- JWT for token-based authentication.
- Fernet encryption for protecting supported sensitive data.
- Flask-CORS for controlling cross-origin communication.

Access to the camera requires the user's browser permission.

Facial images and authentication data should be handled carefully and should not be exposed publicly.

---

## Testing

Pytest is used for backend testing.

Testing can cover:

- User registration.
- Password authentication.
- Backend request handling.
- Facial recognition processing.
- Database operations.
- Authentication responses.

Run the available tests from the backend environment:

```bash
pytest
```

---

## Future Improvements

Possible improvements include:

- Improving facial recognition accuracy.
- Adding liveness detection to reduce the risk of photo-based spoofing.
- Improving recognition under different lighting conditions.
- Adding more detailed authentication logs.
- Improving error handling and user feedback.
- Strengthening privacy and data protection.
- Optimizing the application's performance.

---

## Team

This project was developed by:

1. Khaoula Bhaou
2. Khadija Echouiaar
3. Tanirt Lachgar
4. Noura Baihamou
5. Nadia Errafiyi
6. Nouhaila Bouallal

## Supervisor

**M. Louriga Zineedine**

---

**FaceSecure AI — Combining Artificial Intelligence and Web Technologies for Smarter Authentication.**
