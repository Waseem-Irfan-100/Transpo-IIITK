import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_presentation():
    prs = Presentation()
    # 16:9 Widescreen dimensions
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # Blank slide layout
    blank_layout = prs.slide_layouts[6]
    
    # Colors (Minimalist, modern palette)
    c_dark = RGBColor(15, 23, 42)       # Slate 900
    c_light = RGBColor(248, 250, 252)   # Slate 50
    c_white = RGBColor(255, 255, 255)
    c_text_dark = RGBColor(30, 41, 59)  # Slate 800
    c_text_muted = RGBColor(100, 116, 139) # Slate 500
    c_crimson = RGBColor(185, 28, 28)   # Brand Red / Crimson
    c_accent_bg = RGBColor(241, 245, 249) # Slate 100
    
    # Artifact directory containing crisp UI screenshots
    artifact_dir = r"C:\Users\wasee\.gemini\antigravity-ide\brain\d1fb7d45-5a0a-49ca-a5bb-eba2bad4071c"
    web_public = r"d:\Projects\transpo\web\public"
    
    def set_slide_background(slide, color):
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = color

    def add_header(slide, title_text, category="IIIT KOTTAYAM TRANSPO PORTAL", dark_theme=False):
        # Category / Kicker label
        kicker_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.6), Inches(10), Inches(0.4))
        tf_k = kicker_box.text_frame
        tf_k.word_wrap = True
        p_k = tf_k.paragraphs[0]
        p_k.text = category.upper()
        p_k.font.size = Pt(11)
        p_k.font.bold = True
        p_k.font.color.rgb = c_crimson if not dark_theme else RGBColor(248, 113, 113)
        p_k.font.name = 'Segoe UI'
        
        # Main Slide Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.9), Inches(11), Inches(0.8))
        tf_t = title_box.text_frame
        tf_t.word_wrap = True
        p_t = tf_t.paragraphs[0]
        p_t.text = title_text
        p_t.font.size = Pt(32)
        p_t.font.bold = True
        p_t.font.color.rgb = c_text_dark if not dark_theme else c_white
        p_t.font.name = 'Segoe UI'

    def add_bullet_point(text_frame, bold_prefix, regular_text, font_size=15, dark_theme=False):
        p = text_frame.add_paragraph()
        p.space_after = Pt(16)
        p.space_before = Pt(4)
        
        run_bold = p.add_run()
        run_bold.text = bold_prefix + " "
        run_bold.font.bold = True
        run_bold.font.size = Pt(font_size)
        run_bold.font.color.rgb = c_text_dark if not dark_theme else c_white
        run_bold.font.name = 'Segoe UI'
        
        run_reg = p.add_run()
        run_reg.text = regular_text
        run_reg.font.bold = False
        run_reg.font.size = Pt(font_size)
        run_reg.font.color.rgb = c_text_muted if not dark_theme else RGBColor(203, 213, 225)
        run_reg.font.name = 'Segoe UI'

    def place_screenshot(slide, filename, left_in=6.0, top_in=1.8, max_width_in=6.5, max_height_in=5.0):
        filepath = os.path.join(artifact_dir, filename)
        if not os.path.exists(filepath):
            filepath = os.path.join(web_public, filename)
        if os.path.exists(filepath):
            try:
                # Add shadow/border card effect underneath the image
                card = slide.shapes.add_shape(
                    MSO_SHAPE.ROUNDED_RECTANGLE, 
                    Inches(left_in - 0.08), Inches(top_in - 0.08), 
                    Inches(max_width_in + 0.16), Inches(max_height_in + 0.16)
                )
                card.fill.solid()
                card.fill.fore_color.rgb = RGBColor(226, 232, 240)
                card.line.color.rgb = RGBColor(203, 213, 225)
                card.line.width = Pt(1)
                
                # Place actual picture
                slide.shapes.add_picture(filepath, Inches(left_in), Inches(top_in), width=Inches(max_width_in))
            except Exception as e:
                print(f"Could not load image {filepath}: {e}")

    # ==========================================
    # SLIDE 1: HERO TITLE SLIDE (Dark Slate Theme)
    # ==========================================
    slide1 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide1, c_dark)
    
    # Title Box
    title_box = slide1.shapes.add_textbox(Inches(1.2), Inches(2.2), Inches(11), Inches(2.5))
    tf1 = title_box.text_frame
    
    p0 = tf1.paragraphs[0]
    p0.text = "STUDENT WELFARE & TRENDLES CLUB INITIATIVE"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = RGBColor(248, 113, 113) # Coral red
    p0.font.name = 'Segoe UI'
    p0.space_after = Pt(10)
    
    p1 = tf1.add_paragraph()
    p1.text = "Transpo"
    p1.font.size = Pt(54)
    p1.font.bold = True
    p1.font.color.rgb = c_white
    p1.font.name = 'Segoe UI'
    
    p2 = tf1.add_paragraph()
    p2.text = "Smart Campus Transit, Timings & Ride Navigation for IIIT Kottayam."
    p2.font.size = Pt(22)
    p2.font.color.rgb = RGBColor(203, 213, 225)
    p2.font.name = 'Segoe UI'
    p2.space_before = Pt(8)
    
    # Try adding logos at bottom left
    logo_transpo = os.path.join(web_public, "transpo-logo.png")
    logo_iiitk = os.path.join(web_public, "trendles_logo.png")
    if os.path.exists(logo_transpo):
        slide1.shapes.add_picture(logo_transpo, Inches(1.2), Inches(5.2), height=Inches(0.9))
    if os.path.exists(logo_iiitk):
        slide1.shapes.add_picture(logo_iiitk, Inches(2.5), Inches(5.2), height=Inches(0.9))
        
    # ==========================================
    # SLIDE 2: THE PROBLEM WE SOLVED (Minimalist Layout)
    # ==========================================
    slide2 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide2, c_white)
    add_header(slide2, "Valavoor is remote. Getting around shouldn't be.", "THE CAMPUS TRANSIT CHALLENGE")
    
    # Left text column
    col_box2 = slide2.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(5.2), Inches(4.5))
    tf2 = col_box2.text_frame
    tf2.word_wrap = True
    
    p2_intro = tf2.paragraphs[0]
    p2_intro.text = "For students residing at our Valavoor campus, daily mobility presents consistent friction:"
    p2_intro.font.size = Pt(16)
    p2_intro.font.color.rgb = c_text_dark
    p2_intro.font.name = 'Segoe UI'
    p2_intro.space_after = Pt(24)
    
    add_bullet_point(tf2, "Unpredictable Timetables:", "KSRTC and private bus schedules frequently fluctuate without formal notice, leaving students stranded at campus gates or Kottaramattam.")
    add_bullet_point(tf2, "Complex Connecting Routes:", "Navigating multi-leg trips to transport hubs (Ernakulam, Vyttila, Kozhikode) relied on hearsay or scattered WhatsApp groups.")
    add_bullet_point(tf2, "Fragmented Cab Network:", "Late-night station runs lacked centralized driver contact numbers and clear fare estimates.")

    # Place a clean dashboard overview on the right
    place_screenshot(slide2, "dashboard_with_route_btn_1785213781076.png", left_in=6.4, top_in=1.8, max_width_in=6.2, max_height_in=4.8)

    # ==========================================
    # SLIDE 3: CORE DASHBOARD & TIMERS
    # ==========================================
    slide3 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide3, c_light)
    add_header(slide3, "Real-Time Timings, Zero Clutter.", "DASHBOARD EXPERIENCE")
    
    col_box3 = slide3.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(5.0), Inches(4.5))
    tf3 = col_box3.text_frame
    tf3.word_wrap = True
    
    add_bullet_point(tf3, "Unambiguous Live Timers:", "Displays crisp countdowns (e.g. 'Departs in 15m') alongside actual 24-hour schedules, eliminating guessing when heading to the gate.")
    add_bullet_point(tf3, "Status Awareness & Departed Buses:", "Automatically handles passed routes and keeps scheduled departures visible with instructions to check with local depot desks.")
    add_bullet_point(tf3, "Weekend Irregularity Notices:", "Intelligently attaches disclaimer banners on Sundays, reminding students that weekend runs operate on informal timetables.")

    place_screenshot(slide3, "unambiguous_timer_display_1785216932334.png", left_in=6.2, top_in=1.8, max_width_in=6.3, max_height_in=5.0)

    # ==========================================
    # SLIDE 4: SMART ROUTING & TWIN CITIES
    # ==========================================
    slide4 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide4, c_white)
    add_header(slide4, "Built for Real Kerala Transit Geography.", "INTEGRATED ROUTING ENGINE")
    
    col_box4 = slide4.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(5.0), Inches(4.5))
    tf4 = col_box4.text_frame
    tf4.word_wrap = True
    
    add_bullet_point(tf4, "Twin City Pairing (Ernakulam ↔ Vyttila):", "Searching for Ernakulam automatically bridges available departures to Vyttila Hub with clear 'Near by' badges, maximizing student travel options.")
    add_bullet_point(tf4, "Express Gate & Depot Feeder:", "Features direct campus departures like the 8:50 AM KSRTC express from Pala Depot to IIITK Gate.")
    add_bullet_point(tf4, "Airport & Long-Distance Reach:", "Includes vital connecting stop data for early morning Angamaly (Airport) departures and Kozhikode buses.")

    place_screenshot(slide4, "twin_cities_results_1785209789569.png", left_in=6.2, top_in=1.8, max_width_in=6.4, max_height_in=5.0)

    # ==========================================
    # SLIDE 5: CAB & AUTO CONTRIBUTOR NETWORK
    # ==========================================
    slide5 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide5, c_light)
    add_header(slide5, "Direct Driver Dialing & Transparent Rates.", "CAMPUS MOBILITY NETWORK")
    
    col_box5 = slide5.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(5.2), Inches(4.5))
    tf5 = col_box5.text_frame
    tf5.word_wrap = True
    
    add_bullet_point(tf5, "Verified Driver Directory:", "Categorized listings of local auto-rickshaws and cabs with accurate seating capacity, vehicle types, and base stand locations.")
    add_bullet_point(tf5, "Transparent Fare Estimates:", "Standardized guidelines for travel to Kottaramattam, Pala town, and railway stations to ensure fair student pricing.")
    add_bullet_point(tf5, "One-Click Dial & Suggestion Loop:", "Instant phone dialing from mobile screens, plus an intuitive 'Suggest Cab / Timing' modal for students to submit corrections.")

    place_screenshot(slide5, "auto_contacts_view_1785187260836.png", left_in=6.3, top_in=1.8, max_width_in=6.3, max_height_in=5.0)

    # ==========================================
    # SLIDE 6: SECURITY & 2-STEP PHONE OTP
    # ==========================================
    slide6 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide6, c_white)
    add_header(slide6, "Secured by Student Roll ID & Phone OTP.", "TRUSTED ONBOARDING")
    
    col_box6 = slide6.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(5.2), Inches(4.5))
    tf6 = col_box6.text_frame
    tf6.word_wrap = True
    
    add_bullet_point(tf6, "Institutional Roll Verification:", "Onboarding requires genuine student credentials (e.g. 20xxBxx0xxx) and authentic @iiitkottayam.ac.in emails.")
    add_bullet_point(tf6, "2-Step Phone OTP Validation:", "Protects the transit data from spam edits by requiring mobile phone verification during signup.")
    add_bullet_point(tf6, "Interactive SMS Sandbox:", "Features a seamless simulated SMS notifications box directly on screen during testing, eliminating paid gateway roadblocks.")

    place_screenshot(slide6, "signup_pro_1785213764096.png", left_in=6.3, top_in=1.8, max_width_in=6.3, max_height_in=5.0)

    # ==========================================
    # SLIDE 7: MOBILE OPTIMIZED & RESPONSIVE
    # ==========================================
    slide7 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide7, c_light)
    add_header(slide7, "Fast, Lightweight & Mobile-First.", "ANYWHERE ON CAMPUS")
    
    col_box7 = slide7.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(5.4), Inches(4.5))
    tf7 = col_box7.text_frame
    tf7.word_wrap = True
    
    add_bullet_point(tf7, "Built for Phones on the Go:", "Over 80% of transit inquiries occur while walking across campus. Transpo is tailored for mobile viewports from day one.")
    add_bullet_point(tf7, "Fluid Ergonomics:", "Features right-aligned navigation headers, clean thumb-friendly route filter tabs, and uncluttered native dropdowns.")
    add_bullet_point(tf7, "Low Data Footprint:", "Engineered with vanilla CSS and lightweight components for instantaneous load times even on modest cellular connections.")

    place_screenshot(slide7, "mobile_header_right_aligned_1785217548894.png", left_in=6.5, top_in=1.8, max_width_in=6.0, max_height_in=5.0)

    # ==========================================
    # SLIDE 8: CONCLUSION & VISION (Dark Theme)
    # ==========================================
    slide8 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide8, c_dark)
    
    add_header(slide8, "Empowering Daily Campus Transit.", "SUMMARY & FUTURE ROADMAP", dark_theme=True)
    
    box8 = slide8.shapes.add_textbox(Inches(1.2), Inches(2.2), Inches(10), Inches(4.0))
    tf8 = box8.text_frame
    tf8.word_wrap = True
    
    add_bullet_point(tf8, "Student-Centered Governance:", "Maintained collaboratively under Trendles Club and Institute Student Welfare.", dark_theme=True, font_size=18)
    add_bullet_point(tf8, "Admin Verification Queue:", "All community submissions go through a dedicated verification pipeline before going live.", dark_theme=True, font_size=18)
    add_bullet_point(tf8, "Future Horizon:", "Expanding driver coverage, GPS IoT shuttle tracking integration, and WhatsApp notification alerts.", dark_theme=True, font_size=18)

    # Footer note
    footer_box = slide8.shapes.add_textbox(Inches(1.2), Inches(5.8), Inches(10), Inches(0.8))
    tf_f = footer_box.text_frame
    pf = tf_f.paragraphs[0]
    pf.text = "Thank You! • Open for Live Portal Demonstration & Questions."
    pf.font.size = Pt(20)
    pf.font.bold = True
    pf.font.color.rgb = RGBColor(248, 113, 113)
    pf.font.name = 'Segoe UI'

    output_path = r"d:\Projects\transpo\Transpo_IIITK_Presentation.pptx"
    prs.save(output_path)
    print(f"Presentation saved successfully to: {output_path}")

if __name__ == "__main__":
    create_presentation()
