# Transpo — IIIT Kottayam Campus Transit

Transpo is a comprehensive, responsive web application designed for students and staff of IIIT Kottayam to track bus timings, connect with local cab and auto drivers, and manage community carpools.

## Features
- **Live Bus Dashboard:** Real-time departures and estimated arrival times calculated dynamically from backend data.
- **Route Search:** Search any route (e.g., Pala to Nechiphuzhoor) with twin-city support and predictive timings.
- **Community Pools:** Peer-to-peer carpooling network for students.
- **Contact Directory:** Quick access to verified Auto and Cab drivers.
- **Weather & Alerts:** Live integration with Open-Meteo for localized weather and flood warnings.
- **Authentication:** Google OAuth login (optimized for `@iiitkottayam.ac.in`) with email fallback OTP verification.
- **UI/UX:** Fully custom UI with fluid animations, custom dropdowns, dark mode, and responsive layout.

## Tech Stack
- **Frontend:** React (Vite), native CSS, DotLottie for animations.
- **Backend:** FastAPI (Python), SQLite.

## Deployment
- Run `npm run dev` to start the frontend.
- Run `npm run build` to compile for production.
- Ensure the backend API is running and `VITE_API_BASE` is configured correctly.
