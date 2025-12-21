# Deployment Guide for Agentathon Project

This guide covers how to deploy the ProcureAI application (Frontend + Backend) to the web.

## Prerequisites

1. **GitHub Account**: Ensure this project is pushed to a GitHub repository.
2. **Render Account**: For hosting the Backend and Database ([render.com](https://render.com)).
3. **Vercel Account**: For hosting the Frontend ([vercel.com](https://vercel.com)).
4. **Qdrant Cloud Account** (Optional but Recommended): For persistent Vector Database ([cloud.qdrant.io](https://cloud.qdrant.io)).

---

## Part 1: Backend Deployment (Render)

We will deploy the Python/FastAPI backend using Docker on Render.

1. **Create a New Web Service on Render**:
   - Go to Dashboard -> New + -> Web Service.
   - Connect your GitHub repository.
   - Select the `backend` directory if asked for "Root Directory" (or keep default if repo is root, but typically you need to specify `backend` as **Root Directory** in the settings below).

2. **Configure Settings**:
   - **Name**: `procure-ai-backend` (or similar).
   - **Runtime**: **Docker**.
   - **Root Directory**: `backend` (Important! This tells Render where the Dockerfile is).
   - **Instance Type**: Free (or Starter if available).

3. **Environment Variables**:
   Add the following environment variables in the "Environment" tab:
   - `GEMINI_API_KEY`: Your Google Gemini API Key.
   - `PYTHONUNBUFFERED`: `1`
   - `PORT`: `8000`
   
   **Database Setup**:
   - For a production-grade DB, create a **PostgreSQL** database on Render first:
     - Dashboard -> New + -> PostgreSQL.
     - Name: `procure-ai-db`.
     - Copy the **Internal Database URL** once created.
   - Go back to your Web Service -> Environment Variables and add:
     - `DATABASE_URL`: (Paste the Internal Database URL).

   **Vector Database (Qdrant)**:
   - By default, the app tries to save vectors locally. On Render (Free Tier), these files are lost when the app restarts.
   - **Recommended**: Sign up for Qdrant Cloud (Free Tier), get the Cluster URL and API Key.
   - Add Env Vars:
     - `QDRANT_HOST`: (Your Qdrant Cluster URL, e.g., `https://xyz.us-east.qdrant.io`)
     - `QDRANT_API_KEY`: (Your Qdrant API Key)

4. **Deploy**:
   - Click "Create Web Service".
   - Wait for the build to finish. It might take a few minutes as it installs Chromium.
   - Once live, copy the **Service URL** (e.g., `https://procure-ai-backend.onrender.com`).

---

## Part 2: Frontend Deployment (Vercel)

We will deploy the React/Vite frontend on Vercel.

1. **Import Project**:
   - Go to Vercel Dashboard -> Add New... -> Project.
   - Import your GitHub repository.

2. **Configure Project**:
   - **Framework Preset**: Vite.
   - **Root Directory**: Click "Edit" and select `frontend`.

3. **Build Settings**:
   - **Build Command**: `npm run build` (Default).
   - **Output Directory**: `dist` (Default).
   - **Install Command**: `npm install` (Default).

4. **Environment Variables**:
   - key: `VITE_API_URL`
   - value: (Your Backend Service URL from Part 1, e.g., `https://procure-ai-backend.onrender.com`).
   - **Important**: Do NOT add a trailing slash `/`. Correct: `...onrender.com`. Incorrect: `...onrender.com/`.

5. **Deploy**:
   - Click "Deploy".
   - Vercel will build and assign a domain (e.g., `procure-ai.vercel.app`).

---

## Part 3: Verification

1. Open your Vercel URL.
2. Check if the Dashboard loads (fetches stats from backend).
3. Try the Chatbot to verify API connectivity.
4. Try the "Scraping" tab (if enabled) to verify Selenium is working on the backend.

## Troubleshooting

- **Backend Logs**: Check Render "Logs" tab if the service fails to start.
- **Frontend Errors**: Open Browser Console (F12) to see if API requests are failing (CORS or 404).
- **CORS**: If you see CORS errors, you might need to update `BACKEND_CORS_ORIGINS` in `backend/app/core/config.py` (or `.env`) to include your Vercel domain.
  - In `backend/.env` (on Render), add: `CORS_ORIGINS=https://your-vercel-app.vercel.app` (comma separated if multiple).
