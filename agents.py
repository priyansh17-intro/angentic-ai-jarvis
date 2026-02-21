import google.generativeai as genai
import json
import logging

# Set up logging for fallback mechanisms
logging.basicConfig(level=logging.INFO)

def configure_gemini(api_key: str):
    """Configure the Gemini API key."""
    genai.configure(api_key=api_key)

def get_model(model_name="gemini-1.5-flash"):
    """Initialize and return the generative model."""
    try:
        return genai.GenerativeModel(model_name)
    except Exception as e:
        logging.error(f"Failed to initialize model {model_name}: {e}")
        return None

def extract_role_skills_experience(text: str) -> dict:
    """Intelligent parsing to extract role, skills, and experience_level in JSON format."""
    fallback_data = {
        "role": "General Professional",
        "skills": ["Communication", "Problem Solving", "Adaptability"],
        "experience_level": "Mid-Level"
    }
    
    prompt = f"""
    Analyze the following resume text and extract the applicant's primary role, top skills, 
    and overall experience level. 
    
    Return ONLY a valid JSON object with EXACTLY the following keys:
    {{
        "role": "string (e.g., Software Engineer, Data Scientist)",
        "skills": ["string", "string"],
        "experience_level": "string (e.g., Entry-Level, Mid-Level, Senior)"
    }}
    
    Resume Text:
    {text}
    """
    
    try:
        model = get_model()
        if not model: return fallback_data
        
        response = model.generate_content(prompt)
        # Strip out potential markdown block quotes
        response_text = response.text.strip().removeprefix('```json').removesuffix('```').strip()
        
        return json.loads(response_text)
    except Exception as e:
        # Graceful degradation logic
        logging.warning(f"Gemini API limit or parsing error: {e}. Using fallback template.")
        return fallback_data

def generate_mock_opportunities(role: str, location: str) -> list:
    """Simulated Discovery: Generate 3 mock opportunities based on role and location."""
    fallback_opportunities = [
        {"company": "Tech Innovators Corp", "job_title": role, "location": location},
        {"company": "Global Solutions Ltd.", "job_title": f"Senior {role}", "location": location},
        {"company": "StartUp Dynamics", "job_title": f"Lead {role}", "location": location}
    ]
    
    prompt = f"""
    Generate 3 realistic, mock job opportunities for a '{role}' in '{location}'.
    Return ONLY a valid JSON array of objects with the exact keys:
    [
        {{
            "company": "string",
            "job_title": "string",
            "location": "string"
        }}
    ]
    """
    
    try:
        model = get_model()
        if not model: return fallback_opportunities
        
        response = model.generate_content(prompt)
        response_text = response.text.strip().removeprefix('```json').removesuffix('```').strip()
        data = json.loads(response_text)
        
        if isinstance(data, list) and len(data) > 0:
            # Ensure we return at most 3
            return data[:3]
        return fallback_opportunities
    except Exception as e:
        logging.warning(f"Gemini API error during job discovery: {e}. Using fallbacks.")
        return fallback_opportunities

def generate_cover_letter(skills: list, company_name: str, role: str) -> str:
    """Generate a hyper-personalized cover letter."""
    fallback_letter = f"""
Dear Hiring Manager at {company_name},

I am writing to express my interest in the {role} position. 
My background has equipped me with a strong set of skills, notably including: {', '.join(skills[:3])}.

I am passionate about contributing to your team's success and would welcome the opportunity 
to discuss how my experience aligns with the goals of {company_name}.

Sincerely,
An Aspiring Professional
    """
    
    prompt = f"""
    Write a concise, professional, and highly customized cover letter for a candidate applying for the '{role}' role at '{company_name}'. 
    The candidate has the following key skills: {', '.join(skills)}.
    Ensure the tone is enthusiastic, confident, and succinct (under 200 words).
    """
    
    try:
        model = get_model("gemini-1.5-pro") # Using Pro for better writing
        if not model: return fallback_letter
        
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        logging.warning(f"Gemini API error generating cover letter: {e}. Using fallback.")
        return fallback_letter

def generate_interview_questions(role: str) -> list:
    """Post-Process Value: Generate 10 tailored interview prep questions."""
    fallback_questions = [
        "Tell me about a time you overcame a significant challenge.",
        "Where do you see yourself in five years?",
        "What are your greatest strengths and weaknesses?",
        # Adding a few generic ones
        "Why do you want to work in this industry?",
        "How do you handle conflict in the workplace?"
    ] * 2 # Just to make it 10
    
    prompt = f"""
    Generate exactly 10 tailored interview preparation questions for a candidate 
    applying for a '{role}' position. Mix technical, behavioral, and situational questions.
    Return ONLY a JSON array of strings.
    """
    
    try:
        model = get_model()
        if not model: return fallback_questions
        
        response = model.generate_content(prompt)
        response_text = response.text.strip().removeprefix('```json').removesuffix('```').strip()
        data = json.loads(response_text)
        
        if isinstance(data, list) and len(data) == 10:
            return data
        return data[:10] if isinstance(data, list) else fallback_questions
    except Exception as e:
        logging.warning(f"Error generating interview questions: {e}. Using fallback.")
        return fallback_questions
