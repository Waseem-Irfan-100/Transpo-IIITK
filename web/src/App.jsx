import { useState } from "react";
import SplashScreen from "./components/SplashScreen";
import Dashboard from "./components/Dashboard";
import "./styles/global.css";

export default function App() {
  const [showSplash, setShowSplash] = useState(true);

  return (
    <>
      <Dashboard />
      {showSplash && (
        <div className="splash-stage">
          <SplashScreen onDone={() => setShowSplash(false)} />
        </div>
      )}
    </>
  );
}
