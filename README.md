# Passport Photo Webapp (Next.js + FastAPI)

## Run (Docker)
docker compose up --build

Frontend: http://localhost:3000  
Backend docs: http://localhost:8000/docs

## Flow
Upload -> Crop -> Background remove -> Resize -> Download (+ 4x6 print sheet)

## Free Hosting
Frontend:
- Deploy `frontend` to Vercel.
- Set `NEXT_PUBLIC_API_BASE` to your backend URL.

Backend:
- Deploy `backend` to Render.
- The repo includes `render.yaml` for a free Docker web service import.
- The backend now binds to Render's `PORT` automatically.
- By default, CORS allows `http://localhost:3000` and `https://*.vercel.app`.

Notes:
- Render free services can sleep after inactivity.
- Render free storage is ephemeral, so uploaded/generated files are temporary.
