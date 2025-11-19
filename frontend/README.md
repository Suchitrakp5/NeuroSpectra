# 🌐 NeuroSpectra - Full Stack Project

NeuroSpectra is a **Full-Stack Application** built with:

- **Frontend**: React + Tailwind CSS + Lucide Icons  
- **Backend**: Spring Boot (Java 17) + Spring Security + JPA + PostgreSQL  
- **Authentication**: JWT (JSON Web Tokens)  

This README explains how to set up and run the project in **VS Code**.

---

## 🛠 Prerequisites

Before starting, make sure you have:

- [Java JDK 17 or 21](https://www.oracle.com/java/technologies/downloads/) installed  

````

* [PostgreSQL](https://www.postgresql.org/download/) installed and running

---

## 📦 VS Code Extensions

Open **VS Code Extensions (Ctrl+Shift+X)** and install:

### Frontend Extensions

* **Tailwind CSS IntelliSense** ⭐ (by Tailwind Labs)

### Backend Extensions

* **Extension Pack for Java** (by Microsoft)
  Includes: Language Support, Debugger, Test Runner, Maven, Project Manager
* **Spring Boot Extension Pack** (by VMware)
  Includes: Spring Boot Tools, Spring Initializr, Spring Boot Dashboard
* **Lombok Annotations Support** (optional, if using Lombok)
 check in the terminal if maven is installed:mvn -version

---

## ⚙️ Backend Setup (Spring Boot)

### 1. Create Project with Spring Initializr

In VS Code:

1. Press **Ctrl+Shift+P**
2. Type: `Spring Initializr: Create a Maven Project`
3. Choose:

   * Spring Boot version: **3.2.x (latest stable)**
   * Language: **Java**
   * Group Id: `com.neurospectra`
   * Artifact Id: `backend`
   * Packaging: `Jar`
   * Java version: `17`
   * Dependencies:

     * Spring Web
     * Spring Data JPA
     * PostgreSQL Driver
     * Spring Security
     * Validation
     * Lombok (optional)
     * Spring Boot DevTools

Save the project at:

```
C:\Users\suchitra\NeuroSpectra\backend
```

---

### 2. Configure Application Properties

Inside `backend/src/main/resources/application.properties` :

 change database name, username, password with yours

# Database Configuration
spring.datasource.url=jdbc:postgresql://localhost:5432/neurospectra(your database name)
spring.datasource.username="your username"
spring.datasource.password="your password"
spring.datasource.driver-class-name=org.postgresql.Driver

```
---

### 3. Environment Variables

Create a `.env` file inside **backend**:

```
JWT_SECRET=your_jwt_secret_key
JWT_EXPIRATION=86400000
```

#### 🔑 Generate JWT Secret Key:

Run this command in **PowerShell**:

```powershell
[Convert]::ToBase64String((1..32 | ForEach-Object {Get-Random -Maximum 256}))
```

Copy the output and replace `your_jwt_secret_key` in `.env`.

---

### 4. Run Backend

```bash
cd backend
mvn spring-boot:run
```

---

## 🎨 Frontend Setup (React + Tailwind)

### 1. Install Dependencies

```bash
cd frontend
npm install
npm install -D tailwindcss@3.4.1 postcss@latest autoprefixer@latest
npx tailwindcss init
npm install lucide-react
```

### 2. Configure Tailwind

Edit `tailwind.config.js`:

```js
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}"
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
```

Add Tailwind directives to `src/index.css`:

```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

---

### 3. Run Frontend

```bash
cd frontend
npm start
```

---

## 🖥 Running the Full Project

Open **two terminals**:

* **Terminal 1 (Backend):**

  ```bash
  cd backend
  mvn spring-boot:run
  ```

* **Terminal 2 (Frontend):**

  ```bash
  cd frontend
  npm start
  ```

Now visit:
👉 Frontend: `http://localhost:3000`
👉 Backend API: `http://localhost:8080`

---

## ✅ Project Structure

```
NeuroSpectra/
│── backend/         # Spring Boot Backend (Java 17, PostgreSQL, JWT)
│── frontend/        # React Frontend (Tailwind, Lucide Icons)
│── README.md        # Setup Guide
```

---

## 🚀 Features

* Multi-modal assessment system (EEG, Audio, Visual, Games)
* Age-based ASD detection categories
* Secure authentication with JWT
* PostgreSQL for persistent storage
* Beautiful UI with Tailwind CSS

---

## 🔮 Next Steps

* [ ] Connect frontend with backend APIs
* [ ] Implement authentication flow (Login/Register with JWT)
* [ ] Build results dashboard page
* [ ] Deploy with Docker or cloud hosting


💡 Developed with ❤️ by the **NeuroSpectra Team**

vinutha

command to run react frontend:
*navigate to your frontend directory and run--  npm sart
command to run backend:
*mvn spring-boot:run
command to run python aiml:
*(venv) PS D:\NeuroSpectra (2)\NeuroSpectra\NeuroSpectra\mlservice> uvicorn app:app --host 0.0.0.0 --port 5000 --reload

steps to create and activate virtual environment(inside mlservice folder)--
*python -m venv venv
*c

ml libraries installation---
pip install --upgrade pip
pip install numpy scipy pandas mne scikit-learn joblib fastapi uvicorn python-multipart psycopg2-binary
pip install edfio




