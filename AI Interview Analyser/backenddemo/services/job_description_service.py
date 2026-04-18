# job_description_service.py
"""
Job description analysis service - extracts required skills and provides recommendations
"""

import json
import re
from typing import Dict, List, Set
from config import SKILLS_FILE


def load_skills_database() -> Dict:
    """Load comprehensive skills database"""
    try:
        with open(SKILLS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


def extract_skills_from_text(text: str) -> List[str]:
    """
    Extract programming skills and technologies from job description text
    Enhanced with better matching and predefined skill list
    Avoids false positives with intelligent matching
    """
    # Comprehensive predefined skills list - extensive for better coverage
    # Prioritized by likelihood and specificity to avoid false positives
    predefined_skills = [
        # Languages - match whole words
        'Python', 'JavaScript', 'Java', 'C++', 'C#', 'Rust', 'TypeScript', 'PHP', 'Swift', 'Kotlin',
        'Ruby', 'Scala', 'MATLAB', 'VB.NET', 'Objective-C', 'Groovy', 'Clojure', 'Haskell', 'Elixir',
        # Frontend
        'React', 'Vue', 'Angular', 'Svelte', 'Ember', 'Backbone', 'jQuery', 'Bootstrap', 'Tailwind',
        'HTML', 'CSS', 'SASS', 'LESS', 'Material UI', 'Ant Design', 'Figma', 'Sketch',
        # Backend & Frameworks
        'Node.js', 'Express', 'Django', 'Flask', 'FastAPI', 'Spring', 'Spring Boot', 'Hibernate',
        'Rails', 'Sinatra', 'Laravel', 'Symfony', 'ASP.NET', 'ASP.NET Core', '.NET',
        'NestJS', 'Koa', 'Hapi', 'Meteor', 'Echo', 'Fiber', 'Rocket',
        # Databases
        'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Elasticsearch', 'Cassandra', 'HBase',
        'Oracle', 'SQL Server', 'Firebase', 'DynamoDB', 'CosmosDB', 'Neo4j', 'GraphQL',
        'MariaDB', 'SQLite', 'H2', 'Memcached', 'RabbitMQ', 'Apache Kafka',
        # Cloud & DevOps
        'Docker', 'Kubernetes', 'AWS', 'Azure', 'GCP', 'Google Cloud', 'Heroku',
        'CloudFormation', 'Terraform', 'Jenkins', 'GitLab CI', 'GitHub Actions',
        'ECS', 'Lambda', 'App Engine', 'Cloud Functions', 'Serverless', 'OpenStack',
        # Tools & Platforms
        'Git', 'GitHub', 'GitLab', 'Bitbucket', 'SVN', 'JIRA', 'Confluence',
        'AzureDevOps', 'Linux', 'Unix', 'Windows Server', 'MacOS', 'Bash', 'PowerShell',
        'NPM', 'Yarn', 'Maven', 'Gradle', 'SBT', 'Cargo',
        # Data Science & ML
        'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch', 'Keras',
        'Scikit-learn', 'XGBoost', 'LightGBM', 'CatBoost', 'Pandas', 'NumPy',
        'Matplotlib', 'Seaborn', 'Plotly', 'Tableau', 'Power BI', 'Jupyter',
        'OpenCV', 'NLTK', 'spaCy', 'Hugging Face', 'MLflow',
        # APIs & Architectures
        'REST API', 'RESTful', 'GraphQL', 'gRPC', 'SOAP', 'Microservices',
        'SOA', 'Event-driven', 'Monolithic', 'CQRS', 'Event Sourcing',
        # Testing & Quality
        'JUnit', 'Pytest', 'Jest', 'Mocha', 'Chai', 'Jasmine', 'RSpec', 'TestNG',
        'Selenium', 'Cypress', 'Playwright', 'Cucumber', 'SonarQube', 'Code Coverage',
        # Big Data & Analytics
        'Apache Spark', 'Hadoop', 'Hive', 'Pig', 'MapReduce', 'Presto', 'Flink',
        'Apache Storm', 'NiFi', 'Airflow', 'Dataflow',
        # Security
        'OAuth', 'JWT', 'SAML', 'SSL', 'TLS', 'HTTPS', 'Encryption', 'Hashing',
        # CI/CD & Agile
        'CI/CD', 'Continuous Integration', 'Continuous Deployment', 'Continuous Delivery',
        'Agile', 'Scrum', 'Kanban',
        # Other Technical
        'REST', 'SOAP', 'XML', 'JSON', 'Protocol Buffers', 'MessagePack',
        'Multithreading', 'Concurrency', 'Async', 'Parallel Processing',
        'Design Patterns', 'SOLID', 'ACID', 'CAP Theorem',
        # Specific Technologies
        'AWS Lambda', 'AWS EC2', 'AWS S3', 'AWS RDS', 'AWS DynamoDB',
        'Azure VM', 'Azure SQL', 'Azure Storage', 'Azure DevOps',
        'GCP Compute', 'GCP Storage', 'GCP BigQuery', 'Datastore',
        'Elasticsearch', 'Logstash', 'Kibana', 'ELK Stack',
    ]
    
    found_skills = set()
    text_lower = text.lower()
    
    # Sort skills by length (longest first) to avoid substring conflicts
    sorted_skills = sorted(predefined_skills, key=len, reverse=True)
    
    for skill in sorted_skills:
        skill_lower = skill.lower()
        # Use word boundary matching with spaces, punctuation, and common separators
        # Match as: " skill ", "\nskill ", "- skill", ", skill", "(skill", etc.
        import re
        pattern = r'(?:^|\s|,|\(|-|\.)\s*' + re.escape(skill_lower) + r'(?:\s|,|\)|$|\.|-|:)'
        if re.search(pattern, ' ' + text_lower + ' '):
            found_skills.add(skill)
        # Also match exact phrase matches
        elif f' {skill_lower} ' in ' ' + text_lower + ' ':
            found_skills.add(skill)
    
    return sorted(list(found_skills))


def get_recommended_skills(found_skills: List[str], job_role: str = "software_engineer") -> Dict:
    """
    Get skill recommendations based on found skills and job role
    """
    # Define skill paths by role
    role_skill_matrix = {
        "software_engineer": {
            "core": ["Python", "JavaScript", "Java", "C++"],
            "backend": ["Node.js", "Django", "Flask", "Spring"],
            "frontend": ["React", "Vue", "Angular", "CSS", "HTML"],
            "databases": ["PostgreSQL", "MongoDB", "Redis"],
            "devops": ["Docker", "Kubernetes", "AWS", "CI/CD"],
            "tools": ["Git", "JIRA", "REST API"]
        },
        "data_scientist": {
            "core": ["Python", "R", "SQL"],
            "ml": ["Machine Learning", "Deep Learning", "TensorFlow", "PyTorch"],
            "tools": ["Pandas", "NumPy", "Scikit-learn", "Jupyter"],
            "databases": ["SQL", "NoSQL", "Hadoop"],
            "viz": ["Matplotlib", "Seaborn", "Tableau"]
        },
        "frontend_developer": {
            "core": ["JavaScript", "TypeScript", "HTML", "CSS"],
            "frameworks": ["React", "Vue", "Angular"],
            "tools": ["Git", "WebPack", "Babel"],
            "testing": ["Jest", "React Testing Library"],
            "design": ["Figma", "UI/UX Principles"]
        },
        "backend_developer": {
            "core": ["Python", "Java", "JavaScript", "Go"],
            "frameworks": ["Django", "Spring", "Node.js", "FastAPI"],
            "databases": ["PostgreSQL", "MongoDB", "MySQL"],
            "architecture": ["Microservices", "REST API", "GraphQL"],
            "devops": ["Docker", "Kubernetes", "AWS"]
        }
    }
    
    role_skills = role_skill_matrix.get(job_role, role_skill_matrix["software_engineer"])
    found_set = set(s.lower() for s in found_skills)
    
    missing_skills = []
    learning_path = []
    
    # Find missing recommended skills
    for category, skills in role_skills.items():
        for skill in skills:
            skill_lower = skill.lower()
            if skill_lower not in found_set and skill not in found_set:
                missing_skills.append({
                    "skill": skill,
                    "category": category,
                    "priority": "high" if category in ["core", "essential"] else "medium"
                })
    
    # Create learning path
    priority_skills = [s for s in missing_skills if s["priority"] == "high"]
    learning_path = [s["skill"] for s in priority_skills[:5]]  # Top 5 priority skills
    
    return {
        "missing_skills": missing_skills,
        "learning_path": learning_path,
        "skill_gaps": len(missing_skills),
        "proficiency_estimate": f"{int((len(found_skills) / (len(found_skills) + len(missing_skills))) * 100)}%" if (len(found_skills) + len(missing_skills)) > 0 else "0%"
    }


def analyze_job_description(job_description: str, user_skills: List[str] = None, job_role: str = "software_engineer") -> Dict:
    """
    Comprehensive job description analysis
    
    Args:
        job_description: The job description text
        user_skills: List of user's current skills
        job_role: Target job role
    
    Returns:
        Analysis results with missing skills and recommendations
    """
    
    if not job_description or len(job_description.strip()) < 10:
        return {
            "error": "Please provide a valid job description (at least 10 characters)"
        }
    
    # Extract required skills from job description
    required_skills = extract_skills_from_text(job_description)
    
    # Normalize user skills
    user_skills = user_skills or []
    user_skills_set = set(s.lower() for s in user_skills)
    
    # Find missing skills
    missing_skills = []
    matched_skills = []
    
    for skill in required_skills:
        if skill.lower() in user_skills_set or skill in user_skills:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)
    
    # Get recommendations
    recommendations_data = get_recommended_skills(matched_skills, job_role)
    
    # Prepare matching score
    total_required = len(required_skills)
    if total_required > 0:
        match_percentage = int((len(matched_skills) / total_required) * 100)
    else:
        match_percentage = 0
    
    # Generate actionable recommendations
    recommendations = []
    
    if match_percentage >= 80:
        recommendations.append("Excellent match! You have most of the required skills.")
        recommendations.append("Focus on filling remaining skill gaps to be competitive.")
    elif match_percentage >= 60:
        recommendations.append("Good match with some skill gaps. Prioritize learning the most important missing skills.")
    elif match_percentage >= 40:
        recommendations.append("Fair match. You should dedicate time to learn priority skills.")
    else:
        recommendations.append("You need to significantly improve your technical skills for this role.")
    
    # Add specific recommendations
    priority_missing = missing_skills[:3]
    if priority_missing:
        recommendations.append(f"Priority learning: {', '.join(priority_missing)}")
    
    recommendations.append(f"Practice with real-world projects using the technologies listed below.")
    
    return {
        "match_score": match_percentage,
        "required_skills": required_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "skill_gap_count": len(missing_skills),
        "recommendations": recommendations,
        "learning_path": recommendations_data.get("learning_path", []),
        "skill_analysis": {
            "total_required": total_required,
            "user_has": len(matched_skills),
            "user_missing": len(missing_skills),
            "match_percentage": match_percentage
        },
        "next_steps": [
            f"Learn the top {min(3, len(missing_skills))} missing skills: {', '.join(missing_skills[:3] if missing_skills else ['No missing skills'])}",
            "Build projects using these technologies",
            "Practice interview questions for this role",
            "Get feedback on your technical knowledge"
        ]
    }
