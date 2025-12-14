import streamlit as st
from sentence_transformers import SentenceTransformer, util
import pdfplumber
import docx
import re
from collections import Counter
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from dateutil import parser
import datetime
import pandas as pd
import altair as alt

# Set page config
st.set_page_config(
    page_title="Smart Resume Analyzer",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Global CSS
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    :root {
        --primary: #4361ee;
        --primary-dark: #3a56d4;
        --secondary: #4cc9f0;
        --bg-dark: #0f1114;
        --bg-card: #1e2025;
        --bg-card-light: #25282e;
        --text-main: #f8fafc;
        --text-secondary: #94a3b8;
        --border: #334155;
        --success: #10b981;
        --warning: #f59e0b;
        --error: #ef4444;
    }
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        color: var(--text-main);
    }
    
    /* Main container */
    .main {
        background-color: var(--bg-dark);
        padding: 0 2rem;
    }
    
    /* Header styling */
    .header {
        padding: 2rem 0 1rem 0;
        margin-bottom: 2rem;
    }
    
    .header-title {
        font-weight: 700;
        font-size: 2.2rem;
        background: linear-gradient(90deg, var(--primary), var(--secondary));
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        margin-bottom: 0.5rem;
        text-align: center;
    }
    
    .header-subtitle {
        font-weight: 400;
        color: var(--text-secondary);
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
        text-align: center;
    }
    
    /* Section styling */
    .section {
        background-color: var(--bg-card);
        border-radius: 12px;
        padding: 1.75rem;
        margin-bottom: 1.75rem;
        border: 1px solid var(--border);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
    }
    
    .section-title {
        font-weight: 600;
        color: var(--text-main);
        margin-bottom: 1.25rem;
        font-size: 1.25rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .section-title svg {
        width: 1.1rem;
        height: 1.1rem;
    }
    
    /* Button container */
    .button-container {
        display: flex;
        justify-content: center;
        margin: 1.5rem 0;
    }
    
    /* Cards */
    .res-match-card {
        background-color: var(--bg-card-light);
        border-radius: 10px;
        padding: 1.5rem;
        margin-bottom: 1.25rem;
        border-left: 4px solid var(--primary);
    }
    
    /* Progress rings */
    .metric-container {
        display: flex;
        justify-content: space-between;
        margin-top: 1.5rem;
    }
    
    .metric-item {
        text-align: center;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: var(--text-secondary);
        margin-top: 0.5rem;
        font-weight: 500;
    }
    
    /* Input fields */
    .stTextArea textarea {
        background-color: var(--bg-card-light) !important;
        color: var(--text-main) !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px !important;
        padding: 0.75rem !important;
        font-size: 0.95rem !important;
    }
    
    .stTextArea textarea:focus {
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 2px rgba(67, 97, 238, 0.2) !important;
    }
    
    /* Button styling */
    .stButton button {
        background-color: var(--primary);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s;
        font-size: 1rem;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        min-width: 200px;
    }
    
    .stButton button:hover {
        background-color: var(--primary-dark);
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
    }
    
    /* File uploader */
    .stFileUploader label {
        color: var(--text-main) !important;
        font-weight: 500 !important;
    }
    
    .stFileUploader .st-cb {
        background-color: var(--bg-card-light);
        border: 1px dashed var(--border);
        border-radius: 8px;
        padding: 1.5rem;
    }
    
    /* Expander styling */
    .stExpander .st-ae {
        background-color: var(--bg-card-light) !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px !important;
        margin-bottom: 1rem;
    }
    
    .stExpander .st-ae .st-af {
        color: var(--text-main) !important;
        font-weight: 600 !important;
        font-size: 1.05rem !important;
    }
    
    .stExpander .st-ag {
        padding: 1.25rem !important;
    }
    
    /* Resume result styling */
    .resume-result {
        font-size: 1rem !important;
    }
    
    .resume-score {
        font-size: 1.1rem;
        font-weight: 600;
        color: var(--primary);
    }
    
    .resume-metrics {
        display: flex;
        gap: 2rem;
        align-items: center;
        padding: 1rem 0;
    }
    
    .resume-summary {
        background-color: var(--bg-card);
        padding: 1.25rem;
        border-radius: 8px;
        margin-top: 0.5rem;
    }
    
    .resume-summary-item {
        margin-bottom: 0.75rem;
        font-size: 0.95rem;
    }
    
    /* Responsive adjustments */
    @media (max-width: 768px) {
        .main {
            padding: 0 1rem;
        }
        
        .header-title {
            font-size: 1.8rem;
        }
        
        .resume-metrics {
            flex-direction: column;
            gap: 1.5rem;
        }
    }
    </style>
""", unsafe_allow_html=True)

# Load model
@st.cache_resource
def load_model():
    return SentenceTransformer('all-MiniLM-L6-v2')

model = load_model()

# Company type configuration
COMPANY_TYPES = {
    "Product-Based": {
        "description": "Focuses on depth in technology and innovation",
        "hiring_focus": "Scalable projects, product thinking, ownership",
        "highlight": "Look for candidates with experience in building scalable systems and product development"
    },
    "Service-Based": {
        "description": "Values versatility and process adherence",
        "hiring_focus": "Diverse skills, client project delivery",
        "highlight": "Prioritize candidates with experience in client projects and diverse skill sets"
    },
    "Startups": {
        "description": "Seeks hustle and flexibility",
        "hiring_focus": "Side projects, fast learning, varied exposure",
        "highlight": "Favor candidates with side projects, quick learners, and varied experience"
    },
    "Consulting": {
        "description": "Emphasizes structure and client focus",
        "hiring_focus": "Analytics, stakeholder management, problem-solving",
        "highlight": "Look for strong analytical skills and client-facing experience"
    },
    "Captive Centers": {
        "description": "Focuses on domain expertise and quality",
        "hiring_focus": "In-depth roles, domain-specific work",
        "highlight": "Prioritize candidates with deep domain expertise"
    },
    "E-Commerce": {
        "description": "Values scale, data, and performance",
        "hiring_focus": "High-traffic systems, A/B testing, optimization",
        "highlight": "Look for experience with scalable systems and data-driven optimization"
    },
    "R&D/Core Tech": {
        "description": "Focuses on research and algorithms",
        "hiring_focus": "Papers, patents, algorithmic solutions",
        "highlight": "Prioritize candidates with research publications or patents"
    },
    "Dev Agencies": {
        "description": "Values speed and UI polish",
        "hiring_focus": "Short cycles, responsiveness, visual quality",
        "highlight": "Look for candidates with experience in fast-paced delivery and UI/UX skills"
    }
}

# Define skill complexity hierarchy (basic to advanced)
SKILL_COMPLEXITY = [
    "HTML", "CSS", "Excel", "PowerPoint", "Word",
    "JavaScript", "Python", "Java", "SQL", "Git",
    "React", "Node.js", "Django", "Flask", "Spring",
    "MySQL", "PostgreSQL", "MongoDB", "REST API",
    "Docker", "Kubernetes", "AWS", "Azure", "GCP",
    "Machine Learning", "TensorFlow", "PyTorch", 
    "Data Science", "Big Data", "Spark", "Hadoop",
    "Computer Vision", "NLP", "Deep Learning",
    "Blockchain", "Cybersecurity", "DevOps",
    "Microservices", "System Design", "Architecture"
]

# Extract text from files
def extract_text_from_pdf(file):
    with pdfplumber.open(file) as pdf:
        return ''.join(page.extract_text() or '' for page in pdf.pages)

def extract_text_from_docx(file):
    doc = docx.Document(file)
    return '\n'.join(p.text for p in doc.paragraphs)

def extract_text(file):
    if file.name.endswith('.pdf'):
        return extract_text_from_pdf(file)
    elif file.name.endswith('.docx'):
        return extract_text_from_docx(file)
    elif file.name.endswith('.txt'):
        return file.read().decode('utf-8')
    return ""

# Extract keywords
def extract_keywords(text):
    text = re.sub(r'[^a-zA-Z0-9\s]', '', text.lower())
    words = text.split()
    return Counter(word for word in words if word not in ENGLISH_STOP_WORDS and len(word) > 2)

def extract_experience_years(text, known_domains):
    max_direct_years = 0
    max_domain_years = 0

    text_lower = text.lower()

    # 1. Overall experience phrase (e.g., "5+ years of experience in ...")
    experience_phrases = re.findall(
        r'(\d+(?:\.\d+)?)(\+)?\s*(?:years|yrs)\s+(?:of\s+)?experience(?:\s+(?:in|with|on|specializing in)[^\n]*)?',
        text_lower
    )
    for years, plus in experience_phrases:
        y = float(years)
        if plus:
            y += 0.5
        max_direct_years = max(max_direct_years, y)

    # 2. Domain-specific experience phrases (e.g., "3 years in cloud computing")
    domain_exp_matches = re.findall(
        r'(\d+(?:\.\d+)?)(\+)?\s*(?:years|yrs)[^\n]{0,30}?\b(?:in|with|on|using|specializing in)\s+([\w\s/]+)',
        text_lower
    )

    for years, plus, context in domain_exp_matches:
        for domain in known_domains:
            if domain in context:
                y = float(years)
                if plus:
                    y += 0.5
                max_domain_years = max(max_domain_years, y)

    # 3. Fallback: Date range calculation (skip education-related lines)
    total_months = 0
    lines = text.splitlines()

    for line in lines:
        if "bachelor" in line.lower() or "master" in line.lower() or "university" in line.lower() or "school" in line.lower():
            continue  # Skip education lines

        dates = re.findall(
            r'((?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)?\.?\s*\d{4})\s*[-–to]{1,3}\s*(present|\d{4})',
            line, re.I
        )
        for start, end in dates:
            try:
                start_date = parser.parse(start, fuzzy=True)
                end_date = datetime.datetime.now() if 'present' in end.lower() else parser.parse(end, fuzzy=True)
                months = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)
                if months > 0:
                    total_months += months
            except:
                continue

    date_based_years = total_months / 12

    # 4. Decision: Max of all reliable options
    if max_direct_years or max_domain_years:
        return round(max(max_direct_years, max_domain_years), 1)
    elif date_based_years >= 0.5:
        return round(date_based_years, 1)
    else:
        return 0.0

def extract_domain_experience(text, known_domains):
    domain_experience = {}
    text_lower = text.lower()

    # Normalize domains for comparison
    domains = [d.lower() for d in known_domains]

    # 1. Search for variations like "5+ years ... in/on/with <domain>"
    matches = re.findall(
        r'(\d+(?:\.\d+)?)(\+)?\s*(?:years|yrs)[^\n]{0,50}?(?:in|on|with|using|specializing in|working in)\s+([\w\s/&\-]+)',
        text_lower
    )

    for years, plus, context in matches:
        y = float(years)
        if plus:
            y += 0.5
        context_clean = context.strip().lower()

        # Match domain names inside context
        for domain in domains:
            if domain in context_clean:
                domain_experience[domain] = max(domain_experience.get(domain, 0), y)

    # 2. Extra fallback: scan for "[domain] experience" if it's prefixed by number
    for domain in domains:
        pattern = r'(\d+(?:\.\d+)?)(\+)?\s*(?:years|yrs)[^\n]{0,20}?' + re.escape(domain)
        matches = re.findall(pattern, text_lower)
        for years, plus in matches:
            y = float(years)
            if plus:
                y += 0.5
            domain_experience[domain] = max(domain_experience.get(domain, 0), y)

    return domain_experience

def determine_seniority_level(job_desc_text):
    """
    Determine if the job description is for a senior or junior position.
    Returns 'senior', 'junior', or 'mid' (default).
    """
    text_lower = job_desc_text.lower()
    
    # Check for senior indicators
    senior_terms = [
        r'senior\s',
        r'lead\s',
        r'principal\s',
        r'architect',
        r'\d+\+?\s*years?\s*experience',
        r'extensive\s*experience',
        r'proven\s*experience',
        r'expert\s*in',
        r'mentor',
        r'strategic',
        r'vision'
    ]
    
    junior_terms = [
        r'junior\s',
        r'entry\s*level',
        r'fresher',
        r'graduate',
        r'intern',
        r'trainee',
        r'no\s*experience',
        r'learning\s*opportunity',
        r'no\s*prior\s*experience',
        r'minimal\s*experience'
    ]
    
    senior_matches = sum(1 for term in senior_terms if re.search(term, text_lower))
    junior_matches = sum(1 for term in junior_terms if re.search(term, text_lower))
    
    if senior_matches > junior_matches:
        return 'senior'
    elif junior_matches > senior_matches:
        return 'junior'
    return 'mid'

def job_requires_experience(job_desc_text):
    """
    Check if the job description explicitly requires experience
    Returns True if experience is required, False otherwise
    """
    text_lower = job_desc_text.lower()
    
    # Patterns indicating experience is required
    experience_required_patterns = [
        r'\d+\+?\s*years?\s*experience',
        r'experience\s*required',
        r'minimum\s*\d+\s*years',
        r'proven\s*experience',
        r'extensive\s*experience',
        r'senior\s',
        r'lead\s',
        r'principal\s'
    ]
    
    # Patterns indicating no experience needed
    no_experience_patterns = [
        r'no\s*experience',
        r'entry\s*level',
        r'fresher',
        r'graduate',
        r'intern',
        r'trainee',
        r'no\s*prior\s*experience',
        r'minimal\s*experience'
    ]
    
    # Check for positive matches
    requires_exp = any(re.search(pattern, text_lower) for pattern in experience_required_patterns)
    
    # Check for negative matches (override if found)
    no_exp = any(re.search(pattern, text_lower) for pattern in no_experience_patterns)
    
    # If both are found, negative patterns take precedence
    if no_exp:
        return False
    return requires_exp

@st.cache_data
def load_skills():
    try:
        df = pd.read_csv("skills_dictionary.csv")
        return set(df["Skill"].str.lower().str.strip().tolist())
    except:
        # Fallback skills list if CSV not found
        return {
            'python', 'java', 'javascript', 'c++', 'c#', 'php', 'html', 'css',
            'sql', 'mongodb', 'mysql', 'postgresql', 'aws', 'azure', 'gcp',
            'docker', 'kubernetes', 'linux', 'git', 'react', 'angular', 'vue',
            'node.js', 'django', 'flask', 'spring', 'machine learning',
            'deep learning', 'tensorflow', 'pytorch', 'data analysis',
            'tableau', 'power bi', 'excel', 'project management', 'agile',
            'scrum', 'devops', 'cybersecurity', 'networking', 'ui/ux'
        }

KNOWN_SKILLS = load_skills()

def extract_skills_from_text(text, known_skills):
    # Clean the text and tokenize
    text_clean = re.sub(r'[^a-zA-Z0-9+#. ]', ' ', text.lower())
    words = set(text_clean.split())

    matched_skills = {skill for skill in known_skills if skill in words}
    return list(matched_skills)

def extract_required_experience(text):
    match = re.search(r'(\d+)\+?\s*(?:years|yrs)\s+of\s+experience', text.lower())
    if match:
        return int(match.group(1))
    elif "senior" in text.lower():
        return 5
    elif "mid-level" in text.lower():
        return 3
    elif "junior" in text.lower():
        return 0
    return None

# Add more domains as needed
KNOWN_DOMAINS = [
    "data science", "machine learning", "deep learning", "frontend", "backend", "full stack",
    "cloud", "cybersecurity", "networking", "software engineering", "devops",
    "artificial intelligence", "database administration", "web development", "mobile development",
    "qa testing", "product management", "business analysis"
]

def extract_domain_skills(resume_text, known_domains, threshold=1):
    resume_text = resume_text.lower()
    domain_hits = []

    for domain in known_domains:
        pattern = r'\b' + re.escape(domain.lower()) + r'\b'
        matches = re.findall(pattern, resume_text)
        if len(matches) >= threshold:
            domain_hits.append((domain, len(matches)))

    # Sort and return top 3 domains
    sorted_domains = sorted(domain_hits, key=lambda x: x[1], reverse=True)
    return [d[0] for d in sorted_domains[:3]]

# -----------------------
# App Layout
# -----------------------
st.markdown("""
    <div class="header">
        <div class="header-title">Smart Resume Analyzer</div>
        <div class="header-subtitle">Match resumes to job descriptions using AI-powered semantic and keyword analysis</div>
    </div>
""", unsafe_allow_html=True)

# # Company type selector
# selected_company_type = st.selectbox(
#     "🏢 Select Company Type (Optional)",
#     options=[""] + list(COMPANY_TYPES.keys()),
#     index=0,
#     help="Select a company type to adjust the matching context"
# )

# if selected_company_type:
#     company_info = COMPANY_TYPES[selected_company_type]
#     st.info(f"**{selected_company_type}**: {company_info['description']}. Hiring focus: {company_info['hiring_focus']}")

# Two-column layout
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown("""
        <div class="section-title">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 13.255A23.931 23.931 0 0112 15c-3.183 0-6.22-.62-9-1.745M16 6V4a2 2 0 00-2-2h-4a2 2 0 00-2 2v2m4 6h.01M5 20h14a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
            </svg>
            Job Description
        </div>
    """, unsafe_allow_html=True)
    
    job_desc = st.text_area(
        "Paste the job description below",
        height=280,
        label_visibility="collapsed",
        placeholder="Enter the job description text here...",
        help="The job description you want to match resumes against"
    )

with col2:
    st.markdown("""
        <div class="section-title">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            Resume Matching
        </div>
    """, unsafe_allow_html=True)
    
    uploaded_files = st.file_uploader(
        "Upload resumes (PDF, DOCX, TXT)",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        help="Upload multiple resumes to compare against the job description"
    )
    
    with st.expander("⚙️ Matching Settings", expanded=False):
        semantic_weight = st.slider(
            "Semantic similarity weight", 
            0.0, 1.0, 0.7,
            help="How much weight to give to semantic meaning vs keyword matching"
        )
        keyword_weight = 1.0 - semantic_weight
        top_n = st.slider(
            "Number of top resumes to show", 
            1, 10, 3,
            help="How many top matching resumes to display"
        )
    with st.expander("🏢 Company Type Preference (Optional)", expanded=False):
        selected_company_type = st.selectbox(
            "Select Company Type",
            options=[""] + list(COMPANY_TYPES.keys()),
            index=0,
            help="Select a company type to adjust the resume matching context"
        )

        if selected_company_type:
            company_info = COMPANY_TYPES[selected_company_type]
            st.markdown(f"""
                <div style='background-color: var(--bg-card-light); padding: 1rem; border-radius: 8px; border: 1px solid var(--border); margin-top: 1rem;'>
                    <div style='font-size: 0.95rem; color: var(--text-main);'>
                        <strong>{selected_company_type}</strong>: {company_info['description']}<br/>
                        <em>Hiring Focus:</em> {company_info['hiring_focus']}
                    </div>
                </div>
            """, unsafe_allow_html=True)


# Centered button
st.markdown('<div class="button-container">', unsafe_allow_html=True)
match_button = st.button("✨ Match Resumes", type="primary")
st.markdown('</div>', unsafe_allow_html=True)

# Run matching
if match_button and uploaded_files and job_desc.strip():
    with st.spinner("Analyzing job description and resumes..."):
        jd_embedding = model.encode(job_desc, convert_to_tensor=True)
        jd_keywords = extract_keywords(job_desc)
        
        # Determine seniority level and experience requirements
        seniority = determine_seniority_level(job_desc)
        requires_experience = job_requires_experience(job_desc)
        
        st.info(f"🔍 Detected position level: {seniority.capitalize()}")
        if requires_experience:
            st.info("📅 Experience requirement detected in job description")
        else:
            st.info("🎓 No strong experience requirement detected (entry-level friendly)")
        
        results = []
        progress_bar = st.progress(0)

        for idx, resume_file in enumerate(uploaded_files):
            progress_bar.progress((idx + 1) / len(uploaded_files))
            text = extract_text(resume_file)
            if not text.strip():
                continue

            # Semantic Similarity
            resume_embedding = model.encode(text, convert_to_tensor=True)
            cosine_score = util.cos_sim(jd_embedding, resume_embedding).item()
            cosine_score = max(0.0, min(1.0, cosine_score)) * 100

            # Keyword Overlap
            resume_keywords = extract_keywords(text)
            shared_keywords = sum((jd_keywords & resume_keywords).values())
            total_keywords = sum(jd_keywords.values()) or 1
            keyword_score = (shared_keywords / total_keywords) * 100

            # Experience & Domain Matching
            resume_exp_years = extract_experience_years(text, KNOWN_DOMAINS)
            
            # Extract skills and domains
            resume_skills = extract_skills_from_text(text, KNOWN_SKILLS)
            jd_skills = extract_skills_from_text(job_desc, KNOWN_SKILLS)
            matched_skills = set(resume_skills) & set(jd_skills)
            skill_score = (len(matched_skills) / max(len(jd_skills), 1)) * 100
            
            domain_matches = extract_domain_skills(text, KNOWN_DOMAINS)
            domain_score = min(len(domain_matches), 3) * 33.33  # Max 100
            
            # Domain experience
            domain_exp = extract_domain_experience(text, KNOWN_DOMAINS)
            
            # Calculate final score based on seniority level
            if seniority == 'senior':
                # For senior roles, experience is crucial (60% weight)
                # Minimum 3 years experience to be considered
                if resume_exp_years < 3:
                    experience_score = 0
                else:
                    experience_score = min(resume_exp_years / 10, 1.0) * 100
                
                final_score = (
                    0.3 * ((semantic_weight * cosine_score) + (keyword_weight * keyword_score)) +
                    0.6 * experience_score +
                    0.1 * skill_score
                )
                
                # Must have at least some relevant skills (30% of required skills)
                if len(matched_skills) / max(len(jd_skills), 1) < 0.3:
                    final_score *= 0.7  # Penalize if lacking required skills
                
            elif seniority == 'junior':
                # For junior roles, skills are most important (70% weight)
                # Experience is secondary and capped at 2 years
                experience_score = min(resume_exp_years / 2, 1.0) * 100 if resume_exp_years > 0 else 0
                
                final_score = (
                    0.7 * ((semantic_weight * cosine_score) + (keyword_weight * keyword_score)) +
                    0.2 * skill_score +
                    0.1 * experience_score
                )
                
                # Bonus for candidates with some experience (but not too much)
                if 0.5 <= resume_exp_years <= 2:
                    final_score = min(final_score * 1.1, 100)
                
            else:  # mid-level
                # Balanced approach for mid-level positions
                experience_score = min(resume_exp_years / 5, 1.0) * 100
                
                final_score = (
                    0.5 * ((semantic_weight * cosine_score) + (keyword_weight * keyword_score)) +
                    0.3 * experience_score +
                    0.2 * skill_score
                )

            # Apply company type adjustments if selected
            if selected_company_type:
                company_type = COMPANY_TYPES[selected_company_type]
                
                # Check for keywords in resume that match company type focus
                focus_keywords = company_type["hiring_focus"].lower().split(", ")
                resume_lower = text.lower()
                focus_matches = sum(1 for kw in focus_keywords if kw in resume_lower)
                
                # Small bonus (up to 5%) for matching company type focus
                focus_bonus = min(focus_matches * 1.0, 5.0)
                final_score = min(final_score + focus_bonus, 100)

            results.append((
                resume_file.name, final_score, cosine_score, keyword_score,
                resume_exp_years, domain_score, domain_matches, matched_skills, domain_exp,
                len(matched_skills), skill_score, resume_skills
            ))

        # Sort results differently based on seniority
        if seniority == 'senior':
            results.sort(key=lambda x: (-x[1], -x[4], -x[9]))  # by score, experience, then skills
        elif seniority == 'junior':
            results.sort(key=lambda x: (-x[1], -x[9], x[4]))  # by score, skills, then experience (lower better)
        else:  # mid-level
            results.sort(key=lambda x: (-x[1], -x[4], -x[9]))  # balanced
            
    st.success("✅ Matching complete! View your top candidates below.")
    st.markdown("""
        <div class="section-title">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
            Top Matching Resumes
        </div>
    """, unsafe_allow_html=True)

    for i, (name, final, semantic, keyword, exp_years, dom_score, dom_matches, matched_skills, dom_exp, skill_count, skill_score, resume_skills) in enumerate(results[:top_n]):
        def ring_svg(percent, label, color="var(--primary)"):
            radius = 26
            circumference = 2 * 3.1415 * radius
            filled = (percent / 100) * circumference

            return f"""
                <div class='metric-item'>
                    <svg width='120' height='120' viewBox='0 0 60 60'>
                        <circle cx='30' cy='30' r='{radius}' fill='none' stroke='var(--border)' stroke-width='4'/>
                        <circle cx='30' cy='30' r='{radius}' fill='none' stroke='{color}' stroke-width='4'
                                stroke-dasharray='{filled:.2f} {circumference}' stroke-linecap='round' transform='rotate(-90 30 30)'/>
                        <text x='30' y='35' text-anchor='middle' font-size='16' fill='var(--text-main)' font-weight='700'>{int(percent)}%</text>
                    </svg>
                    <div class='metric-label'>{label}</div>
                </div>
            """

        # Format domain experience
        dom_exp_str = ', '.join(f"{d} ({y:.1f} yrs)" for d, y in dom_exp.items()) if dom_exp else "None"
        
        # Display top 8 matched skills
        displayed_skills = sorted(matched_skills)[:8]

        with st.expander(f"📄 {name} • Overall Score: {int(final)}%", expanded=i == 0):
            st.markdown(f"""
                <div style='font-size:1.25rem; font-weight:600; margin-bottom:0.5rem;'> {name}</div>
                <div class="resume-metrics">
            """, unsafe_allow_html=True)

            col1, col2 = st.columns([1.6, 1])

            with col1:
                st.markdown(
                    f"""
                    <div style='display: flex; flex-direction: row; gap: 2.5rem; align-items: center; justify-content: center;'>
                        {ring_svg(final, "Final Score")}
                        {ring_svg(semantic, "Semantic", "var(--secondary)")}
                        {ring_svg(keyword, "Keyword", "var(--success)")}
                    """,
                    unsafe_allow_html=True
                )

            with col2:
                st.markdown(f"""
                    <div style='display: flex; flex-direction: column; align-items: center; margin-bottom:0; margin-top: 0;'>
                        <div style='font-size:1.2rem; font-weight:600; margin-bottom:0.5rem; text-align:center;'>📊 Matched Summary</div>
                        <div style='display: flex; flex-direction: column; background-color: var(--bg-card-light); padding: 1rem; border-radius: 8px; width: 95%; max-width: 300px;'>
                            <div style='font-size:0.95rem; margin-bottom: 0.6rem;'>🛠️ <strong>Matched Skills:</strong> {skill_count} / {len(jd_skills)} ({skill_score:.1f}%)</div>
                            <div style='font-size:0.95rem; margin-bottom: 0.6rem;'>💡 <strong>Top Skills:</strong> {', '.join(displayed_skills) if displayed_skills else 'None'}</div>
                            <div style='font-size:0.95rem; margin-bottom: 0.6rem;'>🌐 <strong>Matched Domains:</strong> {', '.join(dom_matches) if dom_matches else 'None'}</div>
                            <div style='font-size:0.95rem; margin-bottom: 0.6rem;'>🧠 <strong>Total Experience:</strong> {exp_years} years</div>
                            <div style='font-size:0.95rem;'>📈 <strong>Domain Experience:</strong> {dom_exp_str}</div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)

    # Create Experience vs. Skill Visualization
    st.markdown("""
        <div class="section-title">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            Experience vs. Skill Distribution
        </div>
    """, unsafe_allow_html=True)

    # Prepare data for the visualization
    chart_data = []
    all_resume_skills = set()
    
    # First collect all skills from the top N resumes
    for name, _, _, _, exp_years, _, _, _, _, _, _, skills in results[:top_n]:
        all_resume_skills.update(skill.title() for skill in skills)
    
    # Separate into JD skills and extra skills
    jd_skills_ordered = [skill.title() for skill in jd_skills]  # Convert to title case to match
    extra_skills = sorted([skill for skill in all_resume_skills if skill not in jd_skills_ordered])
    
    # Create the complete skill order: JD skills first, then extra skills
    complete_skill_order = jd_skills_ordered + extra_skills
    
    # Now collect the chart data with the new skill ordering
    for name, _, _, _, exp_years, _, _, _, _, _, _, skills in results[:top_n]:
        for skill in skills:
            skill_normalized = skill.title()
            if skill_normalized in SKILL_COMPLEXITY:
                skill_rank = SKILL_COMPLEXITY.index(skill_normalized)
                chart_data.append({
                    "Resume": name,
                    "Skill": skill_normalized,
                    "Experience (years)": exp_years,
                    "Skill Complexity": skill_rank,
                    "Skill Level": "Basic" if skill_rank < len(SKILL_COMPLEXITY)//3 
                                    else "Intermediate" if skill_rank < 2*len(SKILL_COMPLEXITY)//3 
                                    else "Advanced"
                })

    if chart_data:
        df = pd.DataFrame(chart_data)
        
        # Create Altair chart with updated Y-axis ordering
        chart = alt.Chart(df).mark_circle(size=60).encode(
            x=alt.X('Experience (years):Q', 
                    scale=alt.Scale(domain=[0, max(df['Experience (years)']) + 2])),
            y=alt.Y('Skill:N', 
                    sort=complete_skill_order,  # Use our custom skill ordering
                    title='Skill (JD skills first)'),
            color=alt.Color('Skill Level:N', 
                            scale=alt.Scale(
                                domain=['Basic', 'Intermediate', 'Advanced'],
                                range=['#4CC9F0', '#4361EE', '#7209B7']
                            )),
            tooltip=['Resume:N', 'Skill:N', 'Experience (years):Q']
        ).properties(
            height=500,
            width=700
        ).interactive()

        st.altair_chart(chart, use_container_width=True)

    else:
        st.info("No skill data available for visualization")


elif not job_desc.strip() and st.session_state.get('button_clicked', False):
    st.warning("⚠️ Please enter a job description to proceed")
elif not uploaded_files and st.session_state.get('button_clicked', False):
    st.warning("⚠️ Please upload at least one resume to analyze")