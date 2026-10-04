import re
import os

with open("web/src/components/Dashboard.jsx", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Insert TypewriterText & AnimatedWarningBanner before BusCard
components = """
function TypewriterText({ text, speed = 30 }) {
  const [displayed, setDisplayed] = useState("");
  useEffect(() => {
    let i = 0;
    setDisplayed("");
    if (!text) return;
    const timer = setInterval(() => {
      i++;
      setDisplayed(text.slice(0, i));
      if (i >= text.length) clearInterval(timer);
    }, speed);
    return () => clearInterval(timer);
  }, [text, speed]);
  return <>{displayed}</>;
}

function AnimatedWarningBanner({ icon, prefix, text, className, onClose, overrideStyle }) {
  const [stage, setStage] = useState("typing"); 
  
  useEffect(() => {
    const t1 = setTimeout(() => setStage("vanishing"), 20000);
    const t2 = setTimeout(() => setStage("gone"), 21000);
    return () => { clearTimeout(t1); clearTimeout(t2); };
  }, []);

  if (stage === "gone") return null;

  return (
    <div 
      className={className} 
      style={{
        ...overrideStyle,
        transition: "all 1s cubic-bezier(0.4, 0, 0.2, 1)",
        transform: stage === "vanishing" ? "translateY(-20px)" : "translateY(0)",
        opacity: stage === "vanishing" ? 0 : 1,
        maxHeight: stage === "vanishing" ? 0 : "200px",
        margin: stage === "vanishing" ? 0 : undefined,
        padding: stage === "vanishing" ? 0 : undefined,
        overflow: "hidden"
      }} 
      role="alert"
    >
      <div style={{ display: "flex", alignItems: "center", gap: "10px", width: "100%" }}>
         {icon}
         <span style={{ flex: 1 }}>
           {prefix && <strong>{prefix} </strong>}
           <TypewriterText text={text} speed={30} />
         </span>
         {onClose && <button onClick={onClose} style={{ background: "none", border: "none", color: "inherit", cursor: "pointer", fontSize: "16px", marginLeft: "auto" }}>?</button>}
      </div>
    </div>
  );
}
"""
content = re.sub(
    r'(// -- BusCard ------------------------------------------------------)',
    components + r'\n\1',
    content
)

# 2. Add nextBusFace state inside Dashboard()
dashboard_state = """  // Bus routing & view state
  const [nextBusFace, setNextBusFace] = useState(0);
  useEffect(() => {
    const isSunday = new Date().getDay() === 0;
    const faceCount = isSunday ? 3 : 2;
    const interval = setInterval(() => {
      setNextBusFace(prev => (prev + 1) % faceCount);
    }, 6000); // 6 seconds per face
    return () => clearInterval(interval);
  }, []);
"""
content = re.sub(
    r'  // Bus routing & view state',
    dashboard_state,
    content
)

# 3. Remove global Sunday disclaimer
content = re.sub(
    r'\{/\* -- Sunday Irregular Schedule Disclaimer Banner -- \*/\}(.|\n)*?\{/\* -- Weather / Flood Alert Banner -- \*/\}',
    r'{/* -- Weather / Flood Alert Banner -- */}',
    content,
    flags=re.MULTILINE
)

# 4. Replace Weather Banner
weather_banner_replacement = """{weatherBanner && !weatherDismissed && (
            <AnimatedWarningBanner
              className={`weather-banner weather-banner--${weatherBanner.level}`}
              icon={<AnimatedWeather icon={weatherBanner.icon || 'RAIN'} color={weatherBanner.level === 'red' ? (isDark ? '#fca5a5' : '#b91c1c') : weatherBanner.level === 'orange' ? (isDark ? '#fdba74' : '#c2410c') : (isDark ? '#93c5fd' : '#1d4ed8')} size={32} animate={true} />}
              prefix={weatherBanner.label + " ·"}
              text="Buses may be delayed. Plan ahead."
              onClose={() => setWeatherDismissed(true)}
            />
          )}"""
content = re.sub(
    r'\{weatherBanner && !weatherDismissed && \(\s*<div className=\{`weather-banner(.|\n)*?</div>\s*\)\}',
    weather_banner_replacement,
    content,
    flags=re.MULTILINE
)

# 5. Replace Next Bus Flipper
# We need to find the `dash__next-bar` block and replace it.
import textwrap

next_bus_replacement = """
                      <div className="dash__next-bar" style={{ position: "relative", minHeight: "80px", perspective: "1000px", background: "transparent", padding: 0, color: "white", borderRadius: "var(--radius-md)" }}>
                        {[
                          // Face 0: Slider
                          <div key={0} style={{ display: "flex", alignItems: "center", justifyContent: "space-between", background: "linear-gradient(135deg, var(--brand) 0%, var(--brand-dark) 100%)", borderBottom: "4px solid rgba(0,0,0,0.15)", padding: "16px", borderRadius: "var(--radius-md)", width: "100%", height: "100%", boxSizing: "border-box" }}>
                            <div style={{ display: "flex", flexDirection: "column", gap: "12px", flex: 1, minWidth: 0, paddingRight: "100px", height: "100%", justifyContent: "center" }}>
                              <div style={{ display: "flex", alignItems: "center", gap: "8px", flexWrap: "nowrap", overflowX: "auto", scrollbarWidth: "none", msOverflowStyle: "none" }}>
                                <span className="dash__next-label" style={{ whiteSpace: "nowrap", opacity: 0.9, textTransform: "uppercase", fontSize: "11px", letterSpacing: "1px" }}>NEXT BUS</span>
                                <span className="dash__next-op" style={{ fontSize: "16px", fontWeight: 700, whiteSpace: "nowrap", flexShrink: 0 }}>{nextBus.operator}</span>
                              </div>
                              {(!nextBus.isNextDay || nextMsLeft <= 30 * 60000) ? (
                                <div className="dash__next-slider" style={{ position: "relative", width: "100%", height: "24px" }}>
                                  <div style={{ position: "absolute", bottom: "4px", left: 0, right: 0, height: "0px", borderBottom: "3px dashed rgba(255,255,255,0.3)" }} />
                                  <div style={{ position: "absolute", bottom: "4px", left: 0, width: `${progress}%`, height: "0px", borderBottom: "3px dashed #ffffff", transition: "width 1s linear" }} />
                                  <span style={{ position: "absolute", left: "15%", bottom: "8px", fontSize: "20px", opacity: progress >= 15 ? 1 : 0.7, transition: "opacity 0.3s", zIndex: 5, transform: "translateX(-50%)" }}>??</span>
                                  <span style={{ position: "absolute", left: "45%", bottom: "8px", fontSize: "20px", opacity: progress >= 45 ? 1 : 0.7, transition: "opacity 0.3s", zIndex: 5, transform: "translateX(-50%)" }}>??</span>
                                  <span style={{ position: "absolute", left: "80%", bottom: "8px", fontSize: "20px", opacity: progress >= 80 ? 1 : 0.7, transition: "opacity 0.3s", zIndex: 5, transform: "translateX(-50%)" }}>??</span>
                                  {currentWeather.isRain && (
                                    <>
                                      <span style={{ position: "absolute", left: "25%", top: "-10px", width: "14px", height: "14px", animation: "fall 1s linear infinite", opacity: 0.5, zIndex: 6, color: "#93c5fd" }}><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M12 21a7 7 0 0 1-7-7c0-2.05 1.25-4.46 3.53-7.23A46.2 46.2 0 0 1 12 3a46.2 46.2 0 0 1 3.47 3.77C17.75 9.54 19 11.95 19 14a7 7 0 0 1-7 7Z" /></svg></span>
                                      <span style={{ position: "absolute", left: "55%", top: "-10px", width: "14px", height: "14px", animation: "fall 1.2s linear infinite 0.2s", opacity: 0.5, zIndex: 6, color: "#93c5fd" }}><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M12 21a7 7 0 0 1-7-7c0-2.05 1.25-4.46 3.53-7.23A46.2 46.2 0 0 1 12 3a46.2 46.2 0 0 1 3.47 3.77C17.75 9.54 19 11.95 19 14a7 7 0 0 1-7 7Z" /></svg></span>
                                      <span style={{ position: "absolute", left: "75%", top: "-10px", width: "14px", height: "14px", animation: "fall 1.1s linear infinite 0.5s", opacity: 0.5, zIndex: 6, color: "#93c5fd" }}><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor"><path d="M12 21a7 7 0 0 1-7-7c0-2.05 1.25-4.46 3.53-7.23A46.2 46.2 0 0 1 12 3a46.2 46.2 0 0 1 3.47 3.77C17.75 9.54 19 11.95 19 14a7 7 0 0 1-7 7Z" /></svg></span>
                                    </>
                                  )}
                                  <span style={{ position: "absolute", bottom: "0px", left: `calc(${progress}% - 12px)`, fontSize: "26px", filter: "drop-shadow(0 2px 2px rgba(0,0,0,0.3))", transition: "left 1s linear", zIndex: 10 }}>??</span>
                                </div>
                              ) : (
                                <div style={{ position: "relative", width: "100%", height: "24px", display: "flex", alignItems: "center", justifyContent: "flex-start" }}>
                                  <span style={{ fontSize: "13px", color: "rgba(255,255,255,0.8)", fontStyle: "italic", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>Schedules completed for today.</span>
                                </div>
                              )}
                            </div>
                            <div className="dash__next-bar-right" style={{ display: "flex", flexDirection: "column", alignItems: "flex-end", justifyContent: "center", position: "absolute", right: "16px", top: "50%", transform: "translateY(-50%)", zIndex: 2 }}>
                              <AnimatedWeather icon={weatherBanner?.icon || "PARTLY_CLOUDY_DAY"} color="rgba(255,255,255,0.9)" size={24} animate={true} />
                              <span className="dash__next-time" style={{ fontSize: "28px", fontWeight: 800, lineHeight: "1", marginTop: "4px" }}>{nextBus.time}</span>
                              <span className="dash__next-countdown" style={{ fontSize: "12px", opacity: 0.9, marginTop: "4px", display: "flex", alignItems: "center", gap: "4px", whiteSpace: "nowrap", color: "#fff" }}>
                                <Clock size={14} color="#fff" /> {formatCountdown(nextMsLeft)}
                              </span>
                            </div>
                          </div>,

                          // Face 1: Fare
                          <div key={1} style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: "16px", background: "linear-gradient(135deg, #ef4444 0%, #7f1d1d 100%)", borderBottom: "4px solid rgba(0,0,0,0.15)", padding: "16px", borderRadius: "var(--radius-md)", width: "100%", height: "100%", boxSizing: "border-box" }}>
                            <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: "8px", flex: 1, minWidth: 0 }}>
                              <span style={{ fontSize: "16px", fontWeight: 700, textTransform: "uppercase", letterSpacing: "1px" }}>{nextBus.type === "ksrtc" ? "KSRTC" : "Private"} Bus</span>
                              <div style={{ display: "flex", gap: "12px", flexWrap: "wrap", justifyContent: "center" }}>
                                <span style={{ background: "rgba(255,255,255,0.2)", padding: "4px 10px", borderRadius: "20px", fontSize: "14px", fontWeight: 600 }}>Fare: {ticketInfo.price}</span>
                                {ticketInfo.note && <span style={{ background: "rgba(255,255,255,0.2)", padding: "4px 10px", borderRadius: "20px", fontSize: "14px", fontWeight: 600 }}>{ticketInfo.note}</span>}
                              </div>
                            </div>
                          </div>,

                          // Face 2: Sunday Notice (Only if sunday)
                          (now.getDay() === 0) ? (
                            <div key={2} style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: "12px", background: "linear-gradient(135deg, #f59e0b 0%, #b45309 100%)", borderBottom: "4px solid rgba(0,0,0,0.15)", padding: "16px", borderRadius: "var(--radius-md)", width: "100%", height: "100%", boxSizing: "border-box" }}>
                                <span style={{ fontSize: "28px" }}>??</span>
                                <div style={{ display: "flex", flexDirection: "column", gap: "4px" }}>
                                  <span style={{ fontSize: "14px", fontWeight: 700 }}>Sunday Schedule Notice</span>
                                  <span style={{ fontSize: "12px", opacity: 0.9 }}>Sunday bus timings are uncertain. Verify with local enquiry.</span>
                                </div>
                            </div>
                          ) : null
                        ].filter(Boolean).map((faceContent, i) => (
                           <div key={i} style={{
                             position: "absolute",
                             top: 0, left: 0, width: "100%", height: "100%",
                             backfaceVisibility: "hidden",
                             transition: "transform 0.6s cubic-bezier(0.4, 0, 0.2, 1), opacity 0.6s",
                             transform: i === nextBusFace ? "rotateX(0deg)" : (i < nextBusFace ? "rotateX(-90deg)" : "rotateX(90deg)"),
                             opacity: i === nextBusFace ? 1 : 0,
                             pointerEvents: i === nextBusFace ? "auto" : "none"
                           }}>
                             {faceContent}
                           </div>
                        ))}
                      </div>
"""
# Replace the flip container
content = re.sub(
    r'<div className="dash__next-bar flip-container"(.|\n)*?</div>\s*</div>\s*</div>\s*</div>\s*</div>\s*\)\}\)\(\)\}',
    next_bus_replacement + '\n                  })()}',
    content
)

# 6. Twin Cities Banner
twincity_replacement = """{departures.some((d) => d.twinCityNotice) && (
                      <AnimatedWarningBanner
                        className="dash__twincity-banner"
                        icon={<span className="banner-icon">??</span>}
                        prefix="Twin Cities Routing Active:"
                        text="Ernakulam & Vyttila are twin city transit hubs. Buses marked Near by go to the neighbouring hub."
                      />
                    )}"""
content = re.sub(
    r'\{departures.some\(\(d\) => d\.twinCityNotice\)\) && \(\s*<div className="dash__twincity-banner"(.|\n)*?</div>\s*\)\}',
    twincity_replacement,
    content
)

# 7. Weekend Banner
weekend_replacement = """{departures.some((d) => d.isWeekendNoService) && [fromStop, toStop].includes("IIIT Kottayam Gate") && [fromStop, toStop].includes("Pala") && (
                      <AnimatedWarningBanner
                        overrideStyle={{ background: "#fef2f2", border: "1px solid #fecaca", color: "#991b1b", marginBottom: "12px", borderRadius: "8px" }}
                        icon={<span style={{ fontSize: "20px" }}>??</span>}
                        prefix="Weekend Notice:"
                        text="Direct KSRTC buses between IIITK Gate and Pala KSRTC Depot do not operate on weekends (Saturday & Sunday)."
                      />
                    )}"""
content = re.sub(
    r'\{departures.some\(\(d\) => d\.isWeekendNoService\)\) && \(\s*<div className="sunday-disclaimer-banner"(.|\n)*?</div>\s*\)\}',
    weekend_replacement,
    content
)

with open("web/src/components/Dashboard.jsx", "w", encoding="utf-8") as f:
    f.write(content)

print("Patching complete.")
