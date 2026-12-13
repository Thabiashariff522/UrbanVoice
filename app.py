import os, sqlite3, uuid
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, g, request, redirect, url_for, session, flash, render_template, send_from_directory, abort
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# On Render, mount a persistent disk at /var/data and set URBANVOICE_DATA_DIR=/var/data.
# Locally, keep the database and uploads in the project folder.
DATA_DIR = os.environ.get("URBANVOICE_DATA_DIR", BASE_DIR)
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "urbanvoice.db")
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = Flask(__name__)
@app.route('/googlee4699d4c6c964db6.html')
def google_verification():
    return send_from_directory(
        app.root_path,
        'googlee4699d4c6c964db6.html'
    )
_secret = os.environ.get("URBANVOICE_SECRET")
if not _secret and os.environ.get("RENDER"):
    raise RuntimeError("Set URBANVOICE_SECRET in the Render environment before starting UrbanVoice.")
app.config.update(
    SECRET_KEY=_secret or "local-development-only-change-before-deployment",
    MAX_CONTENT_LENGTH=5 * 1024 * 1024,
    UPLOAD_FOLDER=UPLOAD_DIR,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=bool(os.environ.get("RENDER")),
)


# App-wide English/Tamil interface labels. User-submitted text and official
# local-body names are intentionally preserved as entered.
TAMIL = {
    "Scores": "மதிப்பீடுகள்", "Hotspots": "புகார் அதிகமுள்ள பகுதிகள்",
    "Dashboard": "பணிப்பலகை", "My reports": "எனது புகார்கள்",
    "Report issue": "புகார் அளிக்க", "Suggestion": "பரிந்துரை",
    "Logout": "வெளியேறு", "Login": "உள்நுழை", "Join": "கணக்கு தொடங்கு",
    "English": "ஆங்கிலம்", "தமிழ்": "தமிழ்", "Reported": "புகாரளிக்கப்பட்டது", "Name": "பெயர்",
    "CITIZEN → COMMUNITY → CHANGE": "குடிமக்கள் → சமூகம் → மாற்றம்",
    "Your city.": "உங்கள் நகரம்.", "Your voice.": "உங்கள் குரல்.",
    "Report civic issues, follow their progress and help your local urban body build cleaner, safer neighbourhoods.": "உள்ளாட்சி பிரச்சினைகளைப் புகாரளித்து, அவற்றின் முன்னேற்றத்தைக் கண்காணித்து, தூய்மையான பாதுகாப்பான சுற்றுப்புறத்தை உருவாக்க உதவுங்கள்.",
    "Report a problem": "பிரச்சினையைப் புகாரளிக்க", "Explore community scores": "சமூக மதிப்பீடுகளைப் பார்க்க",
    "Reports submitted": "அளிக்கப்பட்ட புகார்கள்", "Marked resolved by staff": "தீர்க்கப்பட்டதாகப் பணியாளர்கள் குறித்தவை",
    "Districts in Tamil Nadu": "தமிழ்நாட்டின் மாவட்டங்கள்", "COMMUNITY FEED": "சமூகப் புகார்கள்",
    "Recent reports": "சமீபத்திய புகார்கள்", "Join UrbanVoice ↗": "UrbanVoice-இல் இணையுங்கள் ↗",
    "No reports yet. Be the first to raise a civic issue.": "இன்னும் புகார்கள் இல்லை. முதலில் உங்கள் பகுதி பிரச்சினையைப் புகாரளியுங்கள்.",
    "CITIZEN SPACE": "குடிமக்கள் பகுதி", "Track the civic issues you have reported.": "நீங்கள் அளித்த புகார்களின் நிலையைப் பாருங்கள்.",
    "＋ New report": "＋ புதிய புகார்", "You haven't submitted any reports yet.": "நீங்கள் இன்னும் புகார் எதையும் அளிக்கவில்லை.",
    "← Back": "← பின்னால்", "Possible similar recent reports:": "இதே போன்ற சமீபத்திய புகார்கள் இருக்கலாம்:",
    "Report details": "புகார் விவரங்கள்", "Reported by": "புகாரளித்தவர்",
    "View approximate report location ↗": "புகார் இடத்தை வரைபடத்தில் பார்க்க ↗",
    "Before repair": "பழுதுபார்ப்பதற்கு முன்", "After repair": "பழுதுபார்த்த பின்",
    "Resolution feedback": "தீர்வு குறித்த கருத்து", "Yes:": "ஆம்:", "Still not fixed:": "இன்னும் சரிசெய்யப்படவில்லை:",
    "Feedback does not automatically change the official status. You may still vote after staff marks it resolved.": "உங்கள் கருத்து அதிகாரப்பூர்வ நிலையைத் தானாக மாற்றாது. பணியாளர்கள் தீர்க்கப்பட்டதாகக் குறிப்பிட்ட பிறகும் நீங்கள் வாக்களிக்கலாம்.",
    "Issue is resolved": "பிரச்சினை தீர்க்கப்பட்டது", "Still not resolved": "இன்னும் தீர்க்கப்படவில்லை",
    "Log in to give feedback": "கருத்தளிக்க உள்நுழையுங்கள்", "Community comments": "சமூகக் கருத்துகள்",
    "No comments yet.": "கருத்துகள் எதுவும் இல்லை.", "Add a comment": "கருத்தைச் சேர்க்க", "Post comment": "கருத்தைப் பதிவிடு",
    "LOCATION INSIGHTS": "இடம் சார்ந்த தகவல்கள்", "Complaint hotspots": "அதிக புகார்கள் உள்ள பகுதிகள்",
    "Top ward clusters by report count. GPS coordinates are optional and may be unavailable.": "புகார்களின் எண்ணிக்கையை அடிப்படையாகக் கொண்ட வார்டுகள். GPS இருப்பிடம் விருப்பத்தேர்வு.",
    "Local body": "உள்ளாட்சி அமைப்பு", "Ward": "வார்டு", "Reports": "புகார்கள்", "Map": "வரைபடம்",
    "Open map ↗": "வரைபடத்தைத் திற ↗", "GPS not available": "GPS தகவல் இல்லை", "No hotspot data yet.": "அதிக புகார் பகுதிகளுக்கான தரவு இன்னும் இல்லை.",
    "REFERENCE DATA": "அடிப்படைத் தரவு", "Manage local bodies": "உள்ளாட்சி அமைப்புகளை நிர்வகிக்க",
    "Starter records are examples only. Verify official names and ward counts before use.": "தொடக்கப் பதிவுகள் எடுத்துக்காட்டுகள் மட்டுமே. பயன்படுத்துவதற்கு முன் அதிகாரப்பூர்வ பெயர்கள் மற்றும் வார்டு எண்ணிக்கையைச் சரிபார்க்கவும்.",
    "District": "மாவட்டம்", "Type": "வகை", "Official local-body name": "உள்ளாட்சி அமைப்பின் அதிகாரப்பூர்வ பெயர்",
    "Number of wards": "வார்டுகளின் எண்ணிக்கை", "Add local body": "உள்ளாட்சி அமைப்பைச் சேர்க்க",
    "Current records": "தற்போதைய பதிவுகள்", "Wards": "வார்டுகள்",
    "WELCOME BACK": "மீண்டும் வரவேற்கிறோம்", "Log in": "உள்நுழை", "Email": "மின்னஞ்சல்", "Password": "கடவுச்சொல்",
    "New to UrbanVoice?": "UrbanVoice-க்கு புதியவரா?", "Create an account": "கணக்கை உருவாக்க",
    "MAKE YOUR VOICE HEARD": "உங்கள் குரலைப் பதிவு செய்யுங்கள்", "Report a civic issue": "உள்ளாட்சி பிரச்சினையைப் புகாரளிக்க",
    "Share the location and details. Avoid including private or sensitive information.": "இடம் மற்றும் பிரச்சினை விவரங்களைப் பகிருங்கள். தனிப்பட்ட அல்லது ரகசியத் தகவல்களைச் சேர்க்க வேண்டாம்.",
    "Select a local body": "உள்ளாட்சி அமைப்பைத் தேர்ந்தெடுக்கவும்", "Ward number": "வார்டு எண்", "Enter ward number": "வார்டு எண்ணை உள்ளிடவும்",
    "Category": "பிரிவு", "Select category": "பிரிவைத் தேர்ந்தெடுக்கவும்", "Short title": "சுருக்கமான தலைப்பு",
    "e.g. Streetlight not working": "எ.கா. தெருவிளக்கு எரியவில்லை", "Description": "விளக்கம்",
    "Explain the issue and nearby landmark (do not include private details).": "பிரச்சினையையும் அருகிலுள்ள அடையாள இடத்தையும் விளக்கவும் (தனிப்பட்ட விவரங்களைச் சேர்க்க வேண்டாம்).",
    "Latitude": "அட்சரேகை", "Longitude": "தீர்க்கரேகை", "Optional GPS": "விருப்ப GPS",
    "Use my current location": "எனது தற்போதைய இருப்பிடத்தைப் பயன்படுத்து",
    "GPS is optional. Your browser will ask permission.": "GPS விருப்பத்தேர்வு. உங்கள் உலாவி அனுமதி கேட்கும்.",
    "Before-repair photo": "பழுதுபார்ப்பதற்கு முன் புகைப்படம்", "Optional · JPG/PNG/WEBP · max 5 MB": "விருப்பத்தேர்வு · JPG/PNG/WEBP · அதிகபட்சம் 5 MB",
    "Submit complaint": "புகாரைச் சமர்ப்பிக்க", "Submit suggestion": "பரிந்துரையைச் சமர்ப்பிக்க", "CREATE ACCOUNT": "கணக்கை உருவாக்குங்கள்", "Join your community": "உங்கள் சமூகத்துடன் இணையுங்கள்",
    "Full name": "முழுப் பெயர்", "At least 8 characters.": "குறைந்தது 8 எழுத்துகள்.", "Create account": "கணக்கை உருவாக்க",
    "Already registered?": "ஏற்கனவே கணக்கு உள்ளதா?", "IDEAS FOR YOUR AREA": "உங்கள் பகுதிக்கான யோசனைகள்",
    "Submit a suggestion": "பரிந்துரையைச் சமர்ப்பிக்க", "Suggestions are stored separately from complaints.": "பரிந்துரைகள் புகார்களிலிருந்து தனியாகச் சேமிக்கப்படும்.",
    "Select local body": "உள்ளாட்சி அமைப்பைத் தேர்ந்தெடுக்கவும்", "Subject": "தலைப்பு", "Suggestion": "பரிந்துரை",
    "MUNICIPAL WORKSPACE": "உள்ளாட்சி பணியாளர் பகுதி", "Complaint dashboard": "புகார் பணிப்பலகை",
    "Review reports and update progress.": "புகார்களைப் பார்த்து அவற்றின் முன்னேற்றத்தைப் புதுப்பிக்கவும்.",
    "Issue": "பிரச்சினை", "Location": "இடம்", "Submitted": "சமர்ப்பிக்கப்பட்டது", "Feedback": "கருத்துகள்", "Update": "புதுப்பிப்பு",
    "View details": "விவரங்களைப் பார்க்க", "Due": "கடைசி நாள்", "Save": "சேமிக்க", "Resolved": "தீர்க்கப்பட்டது",
    "No complaints yet.": "இன்னும் புகார்கள் இல்லை.", "Ward / local-body overview": "வார்டு / உள்ளாட்சி அமைப்பு கண்ணோட்டம்",
    "COMMUNITY INDICATORS": "சமூகக் குறியீடுகள்", "Local-body scores": "உள்ளாட்சி அமைப்புகளின் மதிப்பீடுகள்",
    "Project-generated indicators only — not official government ratings.": "இவை திட்டத்தால் கணக்கிடப்படும் குறியீடுகள் மட்டுமே; அரசு மதிப்பீடுகள் அல்ல.",
    "EcoScore": "சுற்றுச்சூழல் மதிப்பெண்", "GeoScore": "புவியியல் பங்கேற்பு மதிப்பெண்",
    "reports ·": "புகார்கள் ·", "resolved ·": "தீர்க்கப்பட்டவை ·", "feedback votes": "கருத்து வாக்குகள்",
    "Corporation count": "மாநகராட்சிகள்", "25 municipal corporations seeded from the reference list.": "குறிப்புப் பட்டியலின் அடிப்படையில் 25 மாநகராட்சிகள் சேர்க்கப்பட்டுள்ளன.",
    "The 25 corporations are preloaded. Other municipalities and town panchayats can be added after checking current official details.": "25 மாநகராட்சிகள் முன்கூட்டியே சேர்க்கப்பட்டுள்ளன. பிற நகராட்சிகள் மற்றும் பேரூராட்சிகளை அதிகாரப்பூர்வ விவரங்களைச் சரிபார்த்த பிறகு சேர்க்கலாம்.",
    "How scores improve": "மதிப்பெண்களை உயர்த்துவது எப்படி", "EcoScore rewards environmental issue resolution and citizen confirmation.": "சுற்றுச்சூழல் பிரச்சினைகளைத் தீர்ப்பதும் குடிமக்கள் உறுதிப்படுத்துவதும் சுற்றுச்சூழல் மதிப்பெண்ணை உயர்த்தும்.",
    "Citizens: report genuine issues in the correct ward and confirm whether repairs are complete.": "குடிமக்கள்: சரியான வார்டில் உண்மையான பிரச்சினைகளைப் புகாரளித்து, சரிசெய்தல் முடிந்ததா என்பதை உறுதிப்படுத்துங்கள்.",
    "Municipal staff: update progress promptly and resolve environmental issues with evidence.": "உள்ளாட்சி பணியாளர்கள்: முன்னேற்றத்தை உடனுக்குடன் புதுப்பித்து, ஆதாரத்துடன் சுற்றுச்சூழல் பிரச்சினைகளைத் தீர்க்கவும்.",
    "GeoScore rewards coverage across wards and staff action in reported wards. GPS is optional and never earns points.": "வார்டுகள் முழுவதும் புகார்கள் பதிவாகி, அந்த வார்டுகளில் நடவடிக்கை எடுக்கப்படுவது புவியியல் மதிப்பெண்ணை உயர்த்தும். GPS விருப்பத்தேர்வு; அதற்கு மதிப்பெண் இல்லை.",
    "No data yet": "தரவு இல்லை",
    "My suggestions": "எனது பரிந்துரைகள்", "Review suggestions": "பரிந்துரைகளைப் பரிசீலிக்க",
    "Suggestion dashboard": "பரிந்துரை பணிப்பலகை", "Citizen": "குடிமகன்", "Status": "நிலை",
    "Staff response": "பணியாளர் பதில்", "Update suggestion": "பரிந்துரையைப் புதுப்பிக்க",
    "Under Review": "பரிசீலனையில்", "Accepted": "ஏற்கப்பட்டது", "Implemented": "செயல்படுத்தப்பட்டது",
    "Rejected": "நிராகரிக்கப்பட்டது", "No suggestions yet.": "பரிந்துரைகள் எதுவும் இல்லை.",
    "Your current feedback:": "உங்கள் தற்போதைய கருத்து:", "You can change your feedback below.": "கீழே உங்கள் கருத்தை மாற்றலாம்.",
    "Was this issue actually fixed? Your feedback helps calculate the EcoScore.": "இந்தப் பிரச்சினை உண்மையில் சரிசெய்யப்பட்டதா? உங்கள் கருத்து EcoScore கணக்கிட உதவும்.",
    "Feedback opens after municipal staff marks this complaint as resolved.": "உள்ளாட்சி பணியாளர்கள் புகாரைத் தீர்க்கப்பட்டதாகக் குறித்த பிறகு கருத்தளிக்கலாம்.",
    "Your suggestions and municipal responses appear here.": "உங்கள் பரிந்துரைகளும் உள்ளாட்சி பதில்களும் இங்கே தோன்றும்.",
    "Feedback is available after municipal staff marks the complaint as resolved.": "உள்ளாட்சி பணியாளர்கள் புகாரைத் தீர்க்கப்பட்டதாகக் குறித்த பிறகு கருத்தளிக்கலாம்.",
    "Your feedback has been saved. You can change it any time.": "உங்கள் கருத்து சேமிக்கப்பட்டது. எப்போது வேண்டுமானாலும் மாற்றலாம்.",
    "Suggestions submitted": "சமர்ப்பித்த பரிந்துரைகள்", "View suggestions": "பரிந்துரைகளைப் பார்க்க",
    "Environmental categories counted in EcoScore: water supply, garbage, plastic waste, drainage, public toilets, parks & trees, tree cutting, air pollution and water wastage.": "சுற்றுச்சூழல் மதிப்பெண்ணில் கணக்கிடப்படும் பிரிவுகள்: குடிநீர், குப்பை, பிளாஸ்டிக் கழிவு, வடிகால், பொதுக் கழிப்பிடம், பூங்கா மற்றும் மரங்கள், மரம் வெட்டுதல், காற்று மாசுபாடு மற்றும் நீர் வீணாக்கம்.",
    "Road damage and street lights contribute to GeoScore but are not counted as environmental reports in EcoScore.": "சாலை சேதம் மற்றும் தெருவிளக்கு புகார்கள் புவியியல் மதிப்பெண்ணில் கணக்கிடப்படும்; சுற்றுச்சூழல் மதிப்பெண்ணில் சேர்க்கப்படாது.",
    "Plastic waste": "பிளாஸ்டிக் கழிவு", "Tree cutting": "மரம் வெட்டுதல்", "Air pollution": "காற்று மாசுபாடு", "Water wastage": "நீர் வீணாக்கம்", "EcoScore: 70% environmental issue resolution + 30% citizen confirmation (when feedback exists).": "சுற்றுச்சூழல் மதிப்பெண்: 70% சுற்றுச்சூழல் பிரச்சினைத் தீர்வு + 30% குடிமக்கள் உறுதிப்படுத்தல் (கருத்துகள் இருந்தால்).",
    "GeoScore: 50% ward coverage + 50% staff action across reported wards. Scores are prototype indicators, not official ratings.": "புவியியல் மதிப்பெண்: 50% வார்டு பரவல் + 50% புகார் உள்ள வார்டுகளில் பணியாளர் நடவடிக்கை. இவை முன்மாதிரி குறியீடுகள்; அரசு மதிப்பீடுகள் அல்ல.",
    "Corporation": "மாநகராட்சி", "Municipality": "நகராட்சி", "Town Panchayat": "பேரூராட்சி",
    "Road damage": "சாலை சேதம்", "Water supply": "குடிநீர் விநியோகம்", "Street lights": "தெருவிளக்குகள்",
    "Garbage": "குப்பை", "Drainage": "வடிகால்", "Public toilets": "பொது கழிப்பறைகள்", "Parks & trees": "பூங்காக்கள் மற்றும் மரங்கள்", "Other": "மற்றவை",
    "In Progress": "நடைபெற்று வருகிறது", "Resolved": "தீர்க்கப்பட்டது",
    "Ariyalur": "அரியலூர்", "Chengalpattu": "செங்கல்பட்டு", "Chennai": "சென்னை", "Coimbatore": "கோயம்புத்தூர்",
    "Cuddalore": "கடலூர்", "Dharmapuri": "தர்மபுரி", "Dindigul": "திண்டுக்கல்", "Erode": "ஈரோடு",
    "Kallakurichi": "கள்ளக்குறிச்சி", "Kancheepuram": "காஞ்சிபுரம்", "Kanniyakumari": "கன்னியாகுமரி", "Karur": "கரூர்",
    "Krishnagiri": "கிருஷ்ணகிரி", "Madurai": "மதுரை", "Mayiladuthurai": "மயிலாடுதுறை", "Nagapattinam": "நாகப்பட்டினம்",
    "Namakkal": "நாமக்கல்", "Perambalur": "பெரம்பலூர்", "Pudukkottai": "புதுக்கோட்டை", "Ramanathapuram": "ராமநாதபுரம்",
    "Ranipet": "ராணிப்பேட்டை", "Salem": "சேலம்", "Sivaganga": "சிவகங்கை", "Tenkasi": "தென்காசி",
    "Thanjavur": "தஞ்சாவூர்", "Theni": "தேனி", "Thoothukudi": "தூத்துக்குடி", "Tiruchirappalli": "திருச்சிராப்பள்ளி",
    "Tirunelveli": "திருநெல்வேலி", "Tirupathur": "திருப்பத்தூர்", "Tiruppur": "திருப்பூர்", "Tiruvallur": "திருவள்ளூர்",
    "Tiruvannamalai": "திருவண்ணாமலை", "Tiruvarur": "திருவாரூர்", "Vellore": "வேலூர்", "Viluppuram": "விழுப்புரம்", "Virudhunagar": "விருதுநகர்",
    "Please log in first.": "முதலில் உள்நுழையுங்கள்.", "Enter a valid name/email and a password with at least 8 characters.": "சரியான பெயர் மற்றும் மின்னஞ்சலை உள்ளிடவும்; கடவுச்சொல் குறைந்தது 8 எழுத்துகள் இருக்க வேண்டும்.",
    "That email is already registered.": "இந்த மின்னஞ்சல் ஏற்கனவே பதிவு செய்யப்பட்டுள்ளது.", "Incorrect email or password.": "மின்னஞ்சல் அல்லது கடவுச்சொல் தவறானது.",
    "Choose a valid local body and ward.": "சரியான உள்ளாட்சி அமைப்பையும் வார்டையும் தேர்ந்தெடுக்கவும்.", "Complete all fields. Description must be at least 10 characters.": "அனைத்து புலங்களையும் நிரப்பவும். விளக்கம் குறைந்தது 10 எழுத்துகள் இருக்க வேண்டும்.",
    "Only JPG, PNG or WEBP images are allowed.": "JPG, PNG அல்லது WEBP படங்களை மட்டுமே பதிவேற்றலாம்.",
    "Complaint submitted. Similar recent reports exist below; staff can review possible duplicates.": "புகார் சமர்ப்பிக்கப்பட்டது. கீழே இதே போன்ற புகார்கள் உள்ளன; பணியாளர்கள் அவற்றைச் சரிபார்க்கலாம்.",
    "Comment is too short.": "கருத்து மிகவும் சிறியது.",
    "Choose a local body and complete the suggestion.": "உள்ளாட்சி அமைப்பைத் தேர்ந்தெடுத்து பரிந்துரையை முழுமையாக நிரப்பவும்.",
    "Suggestion submitted separately from complaints.": "பரிந்துரை புகார்களிலிருந்து தனியாகச் சமர்ப்பிக்கப்பட்டது.",
    "Complaint status updated. Citizen votes do not automatically change this status.": "புகாரின் நிலை புதுப்பிக்கப்பட்டது. குடிமக்களின் வாக்குகள் இந்த நிலையைத் தானாக மாற்றாது.",
    "Check the local-body details.": "உள்ளாட்சி அமைப்பின் விவரங்களைச் சரிபார்க்கவும்.", "Could not add this record. Check fields and duplicates.": "இந்தப் பதிவைச் சேர்க்க முடியவில்லை. புலங்களையும் நகல் பதிவுகளையும் சரிபார்க்கவும்.",
    "Local body added.": "உள்ளாட்சி அமைப்பு சேர்க்கப்பட்டது.", "Image is too large. Maximum upload size is 5 MB.": "படம் மிகப் பெரியது. அதிகபட்ச பதிவேற்ற அளவு 5 MB.",
}

def translate(value):
    if value is None:
        return value
    return TAMIL.get(str(value), str(value)) if session.get("lang", "en") == "ta" else str(value)


DISTRICTS = [
    "Ariyalur","Chengalpattu","Chennai","Coimbatore","Cuddalore","Dharmapuri",
    "Dindigul","Erode","Kallakurichi","Kancheepuram","Kanniyakumari","Karur",
    "Krishnagiri","Madurai","Mayiladuthurai","Nagapattinam","Namakkal",
    "Perambalur","Pudukkottai","Ramanathapuram","Ranipet","Salem","Sivaganga",
    "Tenkasi","Thanjavur","Theni","Thoothukudi","Tiruchirappalli","Tirunelveli",
    "Tirupathur","Tiruppur","Tiruvallur","Tiruvannamalai","Tiruvarur",
    "Vellore","Viluppuram","Virudhunagar"
]
CATEGORIES = ["Road damage","Water supply","Street lights","Garbage","Plastic waste","Drainage","Public toilets","Parks & trees","Tree cutting","Air pollution","Water wastage","Other"]
# These issue types directly relate to environmental quality or resource conservation.
ENVIRONMENTAL_CATEGORIES = {"Water supply","Garbage","Plastic waste","Drainage","Public toilets","Parks & trees","Tree cutting","Air pollution","Water wastage"}
STATUSES = ["Submitted", "In Progress", "Resolved"]

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

@app.teardown_appcontext
def close_db(_=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    db = sqlite3.connect(DB_PATH)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users(
      id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
      password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'citizen',
      local_body_id INTEGER REFERENCES local_bodies(id), created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS local_bodies(
      id INTEGER PRIMARY KEY, district TEXT NOT NULL, body_type TEXT NOT NULL,
      name TEXT NOT NULL, ward_count INTEGER NOT NULL DEFAULT 1,
      UNIQUE(district, body_type, name)
    );
    CREATE TABLE IF NOT EXISTS complaints(
      id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
      local_body_id INTEGER NOT NULL REFERENCES local_bodies(id),
      ward INTEGER NOT NULL, category TEXT NOT NULL, title TEXT NOT NULL,
      description TEXT NOT NULL, latitude REAL, longitude REAL,
      before_photo TEXT, after_photo TEXT, status TEXT NOT NULL DEFAULT 'Submitted',
      created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
      due_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS comments(
      id INTEGER PRIMARY KEY, complaint_id INTEGER NOT NULL REFERENCES complaints(id) ON DELETE CASCADE,
      user_id INTEGER NOT NULL REFERENCES users(id), body TEXT NOT NULL, created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS votes(
      id INTEGER PRIMARY KEY, complaint_id INTEGER NOT NULL REFERENCES complaints(id) ON DELETE CASCADE,
      user_id INTEGER NOT NULL REFERENCES users(id), vote TEXT NOT NULL CHECK(vote IN ('yes','no')),
      created_at TEXT NOT NULL, UNIQUE(complaint_id,user_id)
    );
    CREATE TABLE IF NOT EXISTS suggestions(
      id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
      local_body_id INTEGER NOT NULL REFERENCES local_bodies(id),
      subject TEXT NOT NULL, body TEXT NOT NULL, created_at TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'Submitted', staff_response TEXT,
      updated_at TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_complaints_body ON complaints(local_body_id,status);
    """)
    # Migrate existing databases to support staff-to-local-body assignment.
    user_columns = {row[1] for row in db.execute("PRAGMA table_info(users)")}
    if "local_body_id" not in user_columns:
        db.execute("ALTER TABLE users ADD COLUMN local_body_id INTEGER REFERENCES local_bodies(id)")
    # Migrate databases created by earlier UrbanVoice versions without losing suggestions.
    suggestion_columns = {row[1] for row in db.execute("PRAGMA table_info(suggestions)")}
    if "status" not in suggestion_columns:
        db.execute("ALTER TABLE suggestions ADD COLUMN status TEXT NOT NULL DEFAULT 'Submitted'")
    if "staff_response" not in suggestion_columns:
        db.execute("ALTER TABLE suggestions ADD COLUMN staff_response TEXT")
    if "updated_at" not in suggestion_columns:
        db.execute("ALTER TABLE suggestions ADD COLUMN updated_at TEXT")
    # Small sample records for other ULB types, plus the 25 corporations
    # listed in the Tamil Nadu urban-local-bodies reference page (checked Dec 2026).
    starter = [
      ("Madurai","Municipality","Thirumangalam Municipality",27),
      ("Salem","Municipality","Attur Municipality",33),
      ("Madurai","Town Panchayat","Alanganallur Town Panchayat",15),
      ("Salem","Town Panchayat","Thedavur Town Panchayat",15),
    ]
    for record in starter:
        db.execute("INSERT OR IGNORE INTO local_bodies(district,body_type,name,ward_count) VALUES(?,?,?,?)", record)

    corporations = [
      ("Chennai", "Greater Chennai Corporation", 200),
      ("Madurai", "Madurai Municipal Corporation", 100),
      ("Coimbatore", "Coimbatore Municipal Corporation", 100),
      ("Tiruchirappalli", "Tiruchirappalli Municipal Corporation", 65),
      ("Salem", "Salem Municipal Corporation", 60),
      ("Tirunelveli", "Tirunelveli Municipal Corporation", 55),
      ("Vellore", "Vellore Municipal Corporation", 60),
      ("Tiruppur", "Tiruppur Municipal Corporation", 60),
      ("Erode", "Erode Municipal Corporation", 60),
      ("Thoothukudi", "Thoothukudi Municipal Corporation", 60),
      ("Dindigul", "Dindigul Municipal Corporation", 48),
      ("Thanjavur", "Thanjavur Municipal Corporation", 51),
      ("Kanniyakumari", "Nagercoil Municipal Corporation", 52),
      ("Krishnagiri", "Hosur Municipal Corporation", 45),
      ("Tiruvallur", "Avadi Municipal Corporation", 48),
      ("Thanjavur", "Kumbakonam Municipal Corporation", 48),
      ("Cuddalore", "Cuddalore Municipal Corporation", 45),
      ("Kancheepuram", "Kancheepuram Municipal Corporation", 51),
      ("Karur", "Karur Municipal Corporation", 48),
      ("Virudhunagar", "Sivakasi Municipal Corporation", 48),
      ("Chengalpattu", "Tambaram Municipal Corporation", 70),
      ("Sivaganga", "Karaikudi Municipal Corporation", 48),
      ("Namakkal", "Namakkal Municipal Corporation", 48),
      ("Pudukkottai", "Pudukkottai Municipal Corporation", 48),
      ("Tiruvannamalai", "Tiruvannamalai Municipal Corporation", 48),
    ]
    legacy_names = {
      "Madurai Municipal Corporation": ["Madurai City Municipal Corporation"],
      "Coimbatore Municipal Corporation": ["Coimbatore City Municipal Corporation"],
      "Salem Municipal Corporation": ["Salem City Municipal Corporation"],
    }
    for district, name, wards in corporations:
        candidates = [name] + legacy_names.get(name, [])
        marks = ",".join("?" for _ in candidates)
        existing = db.execute(
            f"SELECT id FROM local_bodies WHERE district=? AND body_type='Corporation' AND name IN ({marks}) LIMIT 1",
            (district, *candidates)
        ).fetchone()
        if existing:
            # Preserve existing complaint foreign keys while standardising the seeded record.
            db.execute("UPDATE local_bodies SET name=?, ward_count=? WHERE id=?", (name, wards, existing[0]))
        else:
            db.execute("INSERT OR IGNORE INTO local_bodies(district,body_type,name,ward_count) VALUES(?,?,?,?)", (district,"Corporation",name,wards))
    # Seed accounts use local demo credentials only outside Render.
    # In production, set ADMIN_PASSWORD and STAFF_PASSWORD to unique secrets
    # before first startup; known demo passwords are never seeded on Render.
    is_production = bool(os.environ.get("RENDER"))
    admin_email = os.environ.get("ADMIN_EMAIL", "admin@urbanvoice.local")
    staff_email = os.environ.get("STAFF_EMAIL", "staff@urbanvoice.local")
    admin_password = os.environ.get("ADMIN_PASSWORD") if is_production else "Admin@123"
    staff_password = os.environ.get("STAFF_PASSWORD") if is_production else "Staff@123"

    if admin_password:
        admin = db.execute("SELECT id FROM users WHERE email=?", (admin_email,)).fetchone()
        if not admin:
            db.execute("INSERT INTO users(name,email,password_hash,role,local_body_id,created_at) VALUES(?,?,?,?,?,?)",
              ("UrbanVoice Administrator", admin_email, generate_password_hash(admin_password), "admin", None, datetime.now().isoformat(timespec="seconds")))

    demo_body = db.execute("SELECT id FROM local_bodies WHERE district='Coimbatore' AND body_type='Corporation' LIMIT 1").fetchone()
    if staff_password:
        staff = db.execute("SELECT id FROM users WHERE email=?", (staff_email,)).fetchone()
        if not staff:
            db.execute("INSERT INTO users(name,email,password_hash,role,local_body_id,created_at) VALUES(?,?,?,?,?,?)",
              ("Municipal Staff", staff_email, generate_password_hash(staff_password), "staff", demo_body[0] if demo_body else None, datetime.now().isoformat(timespec="seconds")))
        elif demo_body:
            db.execute("UPDATE users SET local_body_id=? WHERE id=? AND local_body_id IS NULL", (demo_body[0], staff[0]))
    db.commit()
    db.close()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in first.")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            abort(403)
        return fn(*args, **kwargs)
    return wrapper

def staff_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if session.get("role") != "staff":
            abort(403)
        return fn(*args, **kwargs)
    return wrapper

def current_user():
    if session.get("user_id"):
        return get_db().execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
    return None

@app.context_processor
def inject_globals():
    return dict(current_user=current_user(), districts=DISTRICTS, categories=CATEGORIES, statuses=STATUSES,
                lang=session.get("lang","en"), t=translate)

@app.route("/language/<lang>")
def language(lang):
    if lang in ("en","ta"):
        session["lang"] = lang
    return redirect(request.referrer or url_for("index"))

def save_photo(field):
    f = request.files.get(field)
    if not f or not f.filename:
        return None
    ext = os.path.splitext(secure_filename(f.filename))[1].lower()
    if ext not in (".jpg",".jpeg",".png",".webp"):
        raise ValueError("Only JPG, PNG or WEBP images are allowed.")
    name = uuid.uuid4().hex + ext
    f.save(os.path.join(UPLOAD_DIR, name))
    return name

@app.route("/")
def index():
    db = get_db()
    latest = db.execute("""SELECT c.*, l.name AS body_name, l.district, l.body_type
      FROM complaints c JOIN local_bodies l ON l.id=c.local_body_id
      ORDER BY c.created_at DESC LIMIT 6""").fetchall()
    totals = db.execute("SELECT COUNT(*) n FROM complaints").fetchone()["n"]
    resolved = db.execute("SELECT COUNT(*) n FROM complaints WHERE status='Resolved'").fetchone()["n"]
    body_count = db.execute("SELECT COUNT(*) n FROM local_bodies").fetchone()["n"]
    return render_template("index.html", latest=latest, totals=totals, resolved=resolved, body_count=body_count)

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name, email, password = request.form.get("name","").strip(), request.form.get("email","").strip().lower(), request.form.get("password","")
        if len(name) < 2 or "@" not in email or len(password) < 8:
            flash("Enter a valid name/email and a password with at least 8 characters.")
        else:
            try:
                db=get_db()
                cur=db.execute("INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
                  (name,email,generate_password_hash(password),"citizen",datetime.now().isoformat(timespec="seconds")))
                db.commit()
                session.update(user_id=cur.lastrowid, role="citizen", name=name)
                return redirect(url_for("citizen_dashboard"))
            except sqlite3.IntegrityError:
                flash("That email is already registered.")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email=request.form.get("email","").strip().lower()
        user=get_db().execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], request.form.get("password","")):
            selected_lang = session.get("lang", "en")
            session.clear()
            session.update(user_id=user["id"], role=user["role"], name=user["name"], lang=selected_lang)
            return redirect(url_for("admin_dashboard" if user["role"]=="admin" else ("staff_dashboard" if user["role"]=="staff" else "citizen_dashboard")))
        flash("Incorrect email or password.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    selected_lang = session.get("lang", "en")
    session.clear()
    session["lang"] = selected_lang
    return redirect(url_for("index"))

@app.route("/citizen")
@login_required
def citizen_dashboard():
    if session.get("role") != "citizen": return redirect(url_for("admin_dashboard" if session.get("role")=="admin" else "staff_dashboard"))
    rows=get_db().execute("""SELECT c.*,l.name body_name FROM complaints c JOIN local_bodies l ON l.id=c.local_body_id
      WHERE c.user_id=? ORDER BY c.created_at DESC""",(session["user_id"],)).fetchall()
    return render_template("citizen.html", rows=rows)

@app.route("/complaint/new", methods=["GET","POST"])
@login_required
def new_complaint():
    if session.get("role") != "citizen": abort(403)
    db=get_db()
    bodies=db.execute("SELECT * FROM local_bodies ORDER BY district,name").fetchall()
    if request.method=="POST":
        try:
            district=request.form.get("district", "").strip()
            body_id=int(request.form.get("local_body_id","0")); ward=int(request.form.get("ward","0"))
            body=db.execute("SELECT * FROM local_bodies WHERE id=? AND district=?",(body_id,district)).fetchone()
            title=request.form.get("title","").strip(); desc=request.form.get("description","").strip()
            category=request.form.get("category","")
            if not body or not (1 <= ward <= body["ward_count"]): raise ValueError("Choose a valid local body and ward.")
            if category not in CATEGORIES or len(title)<4 or len(desc)<10: raise ValueError("Complete all fields. Description must be at least 10 characters.")
            lat=request.form.get("latitude") or None; lon=request.form.get("longitude") or None
            if lat: lat=float(lat)
            if lon: lon=float(lon)
            photo=save_photo("before_photo")
            # Duplicate warning: same ward/category and similar title in last 14 days.
            duplicates=db.execute("""SELECT id,title,status FROM complaints WHERE local_body_id=? AND ward=? AND category=?
              AND created_at >= ? ORDER BY created_at DESC LIMIT 5""",
              (body_id,ward,category,(datetime.now()-timedelta(days=14)).isoformat(timespec="seconds"))).fetchall()
            cur=db.execute("""INSERT INTO complaints(user_id,local_body_id,ward,category,title,description,latitude,longitude,before_photo,status,created_at,updated_at,due_at)
              VALUES(?,?,?,?,?,?,?,?,?,'Submitted',?,?,?)""",
              (session["user_id"],body_id,ward,category,title,desc,lat,lon,photo,datetime.now().isoformat(timespec="seconds"),
               datetime.now().isoformat(timespec="seconds"),(datetime.now()+timedelta(days=7)).isoformat(timespec="seconds")))
            db.commit()
            if duplicates:
                flash("Complaint submitted. Similar recent reports exist below; staff can review possible duplicates.")
                session["duplicate_ids"]=[r["id"] for r in duplicates]
            return redirect(url_for("complaint_detail", complaint_id=cur.lastrowid))
        except (ValueError,TypeError) as e:
            flash(str(e))
    return render_template("new_complaint.html", bodies=bodies)

@app.route("/complaint/<int:complaint_id>")
def complaint_detail(complaint_id):
    db=get_db()
    c=db.execute("""SELECT c.*,l.name body_name,l.district,l.body_type,u.name reporter FROM complaints c
      JOIN local_bodies l ON l.id=c.local_body_id JOIN users u ON u.id=c.user_id WHERE c.id=?""",(complaint_id,)).fetchone()
    if not c: abort(404)
    if session.get("role") == "staff":
        staff_user = db.execute("SELECT local_body_id FROM users WHERE id=?", (session.get("user_id"),)).fetchone()
        if not staff_user or staff_user["local_body_id"] != c["local_body_id"]: abort(403)
    comments=db.execute("""SELECT cm.*,u.name FROM comments cm JOIN users u ON u.id=cm.user_id
      WHERE cm.complaint_id=? ORDER BY cm.created_at""",(complaint_id,)).fetchall()
    votes=db.execute("SELECT SUM(vote='yes') yes,SUM(vote='no') no FROM votes WHERE complaint_id=?",(complaint_id,)).fetchone()
    my_vote = None
    if session.get("user_id"):
        own_vote = db.execute("SELECT vote FROM votes WHERE complaint_id=? AND user_id=?", (complaint_id, session["user_id"])).fetchone()
        my_vote = own_vote["vote"] if own_vote else None
    duplicates=[]
    ids=session.pop("duplicate_ids", [])
    if ids:
        marks=",".join("?"*len(ids))
        duplicates=db.execute(f"SELECT id,title,status FROM complaints WHERE id IN ({marks})",ids).fetchall()
    return render_template("detail.html", c=c, comments=comments, yes=votes["yes"] or 0, no=votes["no"] or 0, my_vote=my_vote, duplicates=duplicates)

@app.route("/complaint/<int:complaint_id>/comment",methods=["POST"])
@login_required
def add_comment(complaint_id):
    body=request.form.get("body","").strip()
    if len(body)<2: flash("Comment is too short.")
    else:
        get_db().execute("INSERT INTO comments(complaint_id,user_id,body,created_at) VALUES(?,?,?,?)",
          (complaint_id,session["user_id"],body,datetime.now().isoformat(timespec="seconds")))
        get_db().commit()
    return redirect(url_for("complaint_detail",complaint_id=complaint_id))

@app.route("/complaint/<int:complaint_id>/vote",methods=["POST"])
@login_required
def vote(complaint_id):
    value=request.form.get("vote")
    if value not in ("yes","no"): abort(400)
    db=get_db()
    complaint=db.execute("SELECT id,status FROM complaints WHERE id=?", (complaint_id,)).fetchone()
    if not complaint: abort(404)
    if complaint["status"] != "Resolved":
        flash("Feedback is available after municipal staff marks the complaint as resolved.")
        return redirect(url_for("complaint_detail",complaint_id=complaint_id))
    now=datetime.now().isoformat(timespec="seconds")
    db.execute("""INSERT INTO votes(complaint_id,user_id,vote,created_at) VALUES(?,?,?,?)
      ON CONFLICT(complaint_id,user_id) DO UPDATE SET vote=excluded.vote,created_at=excluded.created_at""",
      (complaint_id,session["user_id"],value,now))
    db.commit()
    flash("Your feedback has been saved. You can change it any time.")
    return redirect(url_for("complaint_detail",complaint_id=complaint_id))

@app.route("/suggestion",methods=["GET","POST"])
@login_required
def suggestion():
    bodies=get_db().execute("SELECT * FROM local_bodies ORDER BY district,name").fetchall()
    if request.method=="POST":
        try:
            bid=int(request.form.get("local_body_id","0")); subject=request.form.get("subject","").strip(); body=request.form.get("body","").strip()
            if not get_db().execute("SELECT id FROM local_bodies WHERE id=?",(bid,)).fetchone() or len(subject)<3 or len(body)<10:
                raise ValueError("Choose a local body and complete the suggestion.")
            get_db().execute("INSERT INTO suggestions(user_id,local_body_id,subject,body,created_at) VALUES(?,?,?,?,?)",
              (session["user_id"],bid,subject,body,datetime.now().isoformat(timespec="seconds")))
            get_db().commit(); flash("Suggestion submitted separately from complaints."); return redirect(url_for("citizen_dashboard"))
        except ValueError as e: flash(str(e))
    return render_template("suggestion.html",bodies=bodies)

@app.route("/my-suggestions")
@login_required
def my_suggestions():
    if session.get("role") != "citizen":
        return redirect(url_for("staff_suggestions"))
    rows = get_db().execute("""SELECT s.*,l.name body_name,l.district
      FROM suggestions s JOIN local_bodies l ON l.id=s.local_body_id
      WHERE s.user_id=? ORDER BY s.created_at DESC""", (session["user_id"],)).fetchall()
    return render_template("my_suggestions.html", rows=rows)

@app.route("/staff/suggestions")
@login_required
@staff_required
def staff_suggestions():
    staff_body = get_db().execute("SELECT local_body_id FROM users WHERE id=?", (session["user_id"],)).fetchone()
    if not staff_body or not staff_body["local_body_id"]: abort(403)
    rows = get_db().execute("""SELECT s.*,u.name citizen_name,l.name body_name,l.district
      FROM suggestions s JOIN users u ON u.id=s.user_id
      JOIN local_bodies l ON l.id=s.local_body_id
      WHERE s.local_body_id=?
      ORDER BY CASE s.status WHEN 'Submitted' THEN 0 WHEN 'Under Review' THEN 1
        WHEN 'Accepted' THEN 2 WHEN 'Implemented' THEN 3 ELSE 4 END, s.created_at DESC""",
      (staff_body["local_body_id"],)).fetchall()
    return render_template("staff_suggestions.html", rows=rows,
      suggestion_statuses=["Submitted", "Under Review", "Accepted", "Implemented", "Rejected"])

@app.route("/staff/suggestion/<int:suggestion_id>", methods=["POST"])
@login_required
@staff_required
def update_suggestion(suggestion_id):
    status = request.form.get("status", "")
    response = request.form.get("staff_response", "").strip()
    allowed = {"Submitted", "Under Review", "Accepted", "Implemented", "Rejected"}
    if status not in allowed or len(response) > 1000:
        abort(400)
    db = get_db()
    staff_body = db.execute("SELECT local_body_id FROM users WHERE id=?", (session["user_id"],)).fetchone()
    if not staff_body or not staff_body["local_body_id"]: abort(403)
    cur = db.execute("UPDATE suggestions SET status=?,staff_response=?,updated_at=? WHERE id=? AND local_body_id=?",
      (status, response or None, datetime.now().isoformat(timespec="seconds"), suggestion_id, staff_body["local_body_id"]))
    if cur.rowcount == 0:
        abort(404)
    db.commit()
    flash("Suggestion status and response updated.")
    return redirect(url_for("staff_suggestions"))

@app.route("/staff")
@login_required
@staff_required
def staff_dashboard():
    db=get_db()
    staff_body = db.execute("SELECT local_body_id FROM users WHERE id=?", (session["user_id"],)).fetchone()
    if not staff_body or not staff_body["local_body_id"]: abort(403)
    assigned_body_id = staff_body["local_body_id"]
    rows=db.execute("""SELECT c.*,l.name body_name,l.district,l.body_type,
      (SELECT COUNT(*) FROM votes v WHERE v.complaint_id=c.id AND v.vote='yes') yes_votes,
      (SELECT COUNT(*) FROM votes v WHERE v.complaint_id=c.id AND v.vote='no') no_votes
      FROM complaints c JOIN local_bodies l ON l.id=c.local_body_id WHERE c.local_body_id=? ORDER BY
      CASE c.status WHEN 'Submitted' THEN 0 WHEN 'In Progress' THEN 1 ELSE 2 END,c.created_at DESC""", (assigned_body_id,)).fetchall()
    stats=db.execute("""SELECT l.id,l.name,l.district,l.body_type,COUNT(c.id) total,
      SUM(c.status='Resolved') resolved FROM local_bodies l LEFT JOIN complaints c ON c.local_body_id=l.id
      WHERE l.id=? GROUP BY l.id ORDER BY l.district,l.name""", (assigned_body_id,)).fetchall()
    return render_template("staff.html",rows=rows,stats=stats)

@app.route("/staff/complaint/<int:complaint_id>",methods=["POST"])
@login_required
@staff_required
def update_complaint(complaint_id):
    db=get_db()
    status=request.form.get("status")
    if status not in STATUSES: abort(400)
    c=db.execute("SELECT * FROM complaints WHERE id=?",(complaint_id,)).fetchone()
    if not c: abort(404)
    staff_body = db.execute("SELECT local_body_id FROM users WHERE id=?", (session["user_id"],)).fetchone()
    if not staff_body or c["local_body_id"] != staff_body["local_body_id"]: abort(403)
    after=None
    try: after=save_photo("after_photo")
    except ValueError as e: flash(str(e))
    db.execute("UPDATE complaints SET status=?,after_photo=COALESCE(?,after_photo),updated_at=? WHERE id=?",
      (status,after,datetime.now().isoformat(timespec="seconds"),complaint_id))
    db.commit()
    flash("Complaint status updated. Citizen votes do not automatically change this status.")
    return redirect(url_for("staff_dashboard"))

@app.route("/staff/local-bodies",methods=["GET","POST"])
@login_required
@staff_required
def manage_bodies():
    db=get_db()
    if request.method=="POST":
        try:
            district=request.form["district"]; typ=request.form["body_type"]; name=request.form["name"].strip(); wards=int(request.form["ward_count"])
            if district not in DISTRICTS or typ not in ("Corporation","Municipality","Town Panchayat") or not name or wards<1:
                raise ValueError("Check the local-body details.")
            db.execute("INSERT INTO local_bodies(district,body_type,name,ward_count) VALUES(?,?,?,?)",(district,typ,name,wards))
            db.commit(); flash("Local body added.")
        except (ValueError,KeyError,sqlite3.IntegrityError): flash("Could not add this record. Check fields and duplicates.")
    rows=db.execute("SELECT * FROM local_bodies ORDER BY district,name").fetchall()
    return render_template("local_bodies.html",rows=rows)

@app.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    db = get_db()
    total_staff = db.execute("SELECT COUNT(*) n FROM users WHERE role='staff'").fetchone()["n"]
    assigned_staff = db.execute("SELECT COUNT(*) n FROM users WHERE role='staff' AND local_body_id IS NOT NULL").fetchone()["n"]
    unassigned_staff = total_staff - assigned_staff
    total_complaints = db.execute("SELECT COUNT(*) n FROM complaints").fetchone()["n"]
    staff_rows = db.execute("""SELECT u.id,u.name,u.email,u.local_body_id,l.district,l.name body_name
      FROM users u LEFT JOIN local_bodies l ON l.id=u.local_body_id
      WHERE u.role='staff' ORDER BY u.name COLLATE NOCASE""").fetchall()
    bodies = db.execute("SELECT * FROM local_bodies ORDER BY district,name").fetchall()
    districts = [r["district"] for r in db.execute("SELECT DISTINCT district FROM local_bodies ORDER BY district").fetchall()]
    return render_template("admin.html", total_staff=total_staff, assigned_staff=assigned_staff,
      unassigned_staff=unassigned_staff, total_complaints=total_complaints, staff_rows=staff_rows,
      bodies=bodies, districts=districts)

@app.route("/admin/staff/create", methods=["POST"])
@login_required
@admin_required
def admin_create_staff():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    district = request.form.get("district", "").strip()
    body_id = request.form.get("local_body_id", type=int)
    body = get_db().execute("SELECT id FROM local_bodies WHERE id=? AND district=?", (body_id, district)).fetchone() if body_id else None
    if len(name) < 2 or "@" not in email or len(password) < 8 or not body:
        flash("Enter a valid name, email, password (at least 8 characters), district and matching local body.")
    else:
        try:
            get_db().execute("INSERT INTO users(name,email,password_hash,role,local_body_id,created_at) VALUES(?,?,?,?,?,?)",
              (name,email,generate_password_hash(password),"staff",body["id"],datetime.now().isoformat(timespec="seconds")))
            get_db().commit()
            flash("Staff account created and assigned successfully.")
        except sqlite3.IntegrityError:
            flash("That email is already registered.")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/staff/<int:staff_id>/assignment", methods=["POST"])
@login_required
@admin_required
def admin_update_assignment(staff_id):
    district = request.form.get("district", "").strip()
    body_id = request.form.get("local_body_id", type=int)
    body = get_db().execute("SELECT id FROM local_bodies WHERE id=? AND district=?", (body_id, district)).fetchone() if body_id else None
    staff = get_db().execute("SELECT id FROM users WHERE id=? AND role='staff'", (staff_id,)).fetchone()
    if not staff or not body:
        flash("Choose a valid district and local body for an existing staff account.")
    else:
        get_db().execute("UPDATE users SET local_body_id=? WHERE id=?", (body["id"], staff_id))
        get_db().commit()
        flash("Staff assignment updated.")
    return redirect(url_for("admin_dashboard"))

@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    # Uploaded photos are served from the app's static upload directory.
    return send_from_directory(UPLOAD_DIR,filename)

@app.route("/scores")
def scores():
    db = get_db()
    rows = db.execute("SELECT * FROM local_bodies ORDER BY CASE body_type WHEN 'Corporation' THEN 0 WHEN 'Municipality' THEN 1 ELSE 2 END,name").fetchall()
    eco_categories = sorted(ENVIRONMENTAL_CATEGORIES)
    placeholders = ",".join("?" for _ in eco_categories)
    results = []
    for body in rows:
        eco_stats = db.execute(f"""SELECT COUNT(*) total,
          SUM(CASE WHEN status='Resolved' THEN 1 ELSE 0 END) resolved
          FROM complaints WHERE local_body_id=? AND category IN ({placeholders})""",
          [body['id'], *eco_categories]).fetchone()
        feedback = db.execute(f"""SELECT COUNT(*) votes,
          SUM(CASE WHEN v.vote='yes' THEN 1 ELSE 0 END) yes_votes
          FROM votes v JOIN complaints c ON c.id=v.complaint_id
          WHERE c.local_body_id=? AND c.category IN ({placeholders})""",
          [body['id'], *eco_categories]).fetchone()
        total = eco_stats['total'] or 0
        resolved = eco_stats['resolved'] or 0
        vote_count = feedback['votes'] or 0
        yes_count = feedback['yes_votes'] or 0
        if total:
            resolution_rate = 100 * resolved / total
            # With feedback: 70% verified resolution + 30% citizen confirmation.
            # Before feedback exists, show the resolution rate alone (no artificial zero penalty).
            eco = round(resolution_rate * 0.7 + (100 * yes_count / vote_count) * 0.3, 1) if vote_count else round(resolution_rate, 1)
        else:
            eco = None
        coverage = db.execute("""SELECT COUNT(DISTINCT ward) covered,
          COUNT(DISTINCT CASE WHEN status!='Submitted' THEN ward END) acted,
          COUNT(*) report_count FROM complaints WHERE local_body_id=?""", (body['id'],)).fetchone()
        ward_total = max(1, body['ward_count'] or 1)
        covered = coverage['covered'] or 0
        acted = coverage['acted'] or 0
        geo = round((covered / ward_total * 50) + (acted / max(1, covered) * 50 if covered else 0), 1) if coverage['report_count'] else None
        results.append(dict(row=body, eco=eco, geo=geo, eco_total=total,
          eco_resolved=resolved, votes=vote_count, yes_votes=yes_count,
          total=coverage['report_count'] or 0))
    return render_template("scores.html", results=results)

@app.route("/hotspots")
def hotspots():
    rows=get_db().execute("""SELECT l.name body_name,c.ward,COUNT(*) total,AVG(c.latitude) lat,AVG(c.longitude) lon
      FROM complaints c JOIN local_bodies l ON l.id=c.local_body_id GROUP BY l.id,c.ward ORDER BY total DESC LIMIT 30""").fetchall()
    return render_template("hotspots.html",rows=rows)

@app.errorhandler(413)
def too_large(_): return translate("Image is too large. Maximum upload size is 5 MB."),413

# Initialize/migrate the database when the WSGI server imports this module.
init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
