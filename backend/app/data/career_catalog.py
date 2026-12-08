"""Curated technology career knowledge base.

Initial MVP catalogue.
Weights are manually curated, not live market statistics.
"""

CATALOG_VERSION = "1.0.0"


SKILL_CATEGORIES = {
    "Programming": [
        "Python",
        "Java",
        "JavaScript",
        "TypeScript",
        "C",
        "C++",
        "C#",
        "Go",
        "Kotlin",
        "Swift",
        "Dart",
        "Data Structures",
        "Algorithms",
        "Object-Oriented Programming",
    ],
    "Web Development": [
        "HTML",
        "CSS",
        "React",
        "Angular",
        "Node.js",
        "FastAPI",
        "Django",
        "Spring Boot",
        "REST APIs",
        "Responsive Design",
        "Web Accessibility",
    ],
    "Databases": [
        "SQL",
        "PostgreSQL",
        "MySQL",
        "MongoDB",
        "Redis",
        "Database Design",
    ],
    "Data Science and AI": [
        "Statistics",
        "Linear Algebra",
        "Probability",
        "Machine Learning",
        "Deep Learning",
        "Natural Language Processing",
        "Computer Vision",
        "Pandas",
        "NumPy",
        "Scikit-learn",
        "PyTorch",
        "TensorFlow",
        "Data Visualization",
        "Power BI",
        "Tableau",
        "Excel",
        "Feature Engineering",
        "Model Evaluation",
        "Large Language Models",
        "Prompt Engineering",
        "MLOps",
    ],
    "Cloud and Infrastructure": [
        "Linux",
        "Docker",
        "Kubernetes",
        "AWS",
        "Azure",
        "Google Cloud",
        "Terraform",
        "CI/CD",
        "Monitoring",
        "Networking",
        "Distributed Systems",
        "Apache Spark",
        "Apache Kafka",
        "ETL",
        "Data Warehousing",
        "System Design",
        "Bash",
    ],
    "Cybersecurity": [
        "Network Security",
        "Cryptography",
        "Security Monitoring",
        "Vulnerability Assessment",
        "Incident Response",
        "Identity and Access Management",
        "Security Compliance",
        "OWASP",
    ],
    "Design": [
        "Figma",
        "Wireframing",
        "Prototyping",
        "User Research",
        "Interaction Design",
        "Visual Design",
        "Usability Testing",
        "Design Systems",
    ],
    "Testing": [
        "Manual Testing",
        "Test Automation",
        "Selenium",
        "Playwright",
        "Pytest",
        "API Testing",
        "Unit Testing",
        "Integration Testing",
        "Performance Testing",
    ],
    "Mobile and Games": [
        "Flutter",
        "Android Development",
        "iOS Development",
        "Unity",
        "Godot",
        "Unreal Engine",
        "Game Design",
        "Game Physics",
    ],
    "Embedded Systems": [
        "Microcontrollers",
        "Embedded Linux",
        "RTOS",
        "Electronics",
        "Communication Protocols",
        "Hardware Debugging",
    ],
    "Professional Skills": [
        "Git",
        "Agile",
        "Problem Solving",
        "Communication",
        "Documentation",
        "Teamwork",
    ],
}


def career(slug, title, category, description, skills):
    """Build a standardized career record."""

    return {
        "slug": slug,
        "title": title,
        "category": category,
        "description": description,
        "skills": skills,
    }


CAREERS = [
    career(
        "frontend-developer",
        "Frontend Developer",
        "Software Engineering",
        "Builds responsive and accessible user interfaces "
        "for websites and web applications.",
        {
            "HTML": 5,
            "CSS": 5,
            "JavaScript": 5,
            "React": 4,
            "TypeScript": 4,
            "Responsive Design": 5,
            "Web Accessibility": 3,
            "REST APIs": 3,
            "Git": 4,
            "Unit Testing": 2,
        },
    ),
    career(
        "backend-developer",
        "Backend Developer",
        "Software Engineering",
        "Develops server-side applications, APIs, "
        "business logic and database integrations.",
        {
            "Python": 5,
            "SQL": 5,
            "REST APIs": 5,
            "Database Design": 4,
            "FastAPI": 3,
            "PostgreSQL": 4,
            "Git": 4,
            "Docker": 3,
            "System Design": 4,
            "Unit Testing": 4,
        },
    ),
    career(
        "full-stack-developer",
        "Full Stack Developer",
        "Software Engineering",
        "Builds complete applications spanning user "
        "interfaces, backend services and databases.",
        {
            "HTML": 4,
            "CSS": 4,
            "JavaScript": 5,
            "React": 4,
            "Node.js": 4,
            "REST APIs": 5,
            "SQL": 4,
            "TypeScript": 3,
            "Git": 4,
            "Docker": 3,
        },
    ),
    career(
        "mobile-app-developer",
        "Mobile App Developer",
        "Software Engineering",
        "Creates and maintains applications for "
        "mobile devices and platforms.",
        {
            "Object-Oriented Programming": 5,
            "Mobile App Development": 5,
            "REST APIs": 4,
            "Git": 4,
            "Unit Testing": 3,
            "UI/UX Design": 3,
            "Flutter": 2,
            "Android Development": 2,
            "iOS Development": 2,
        },
    ),
    career(
        "software-engineer",
        "Software Engineer",
        "Software Engineering",
        "Designs, implements and maintains reliable "
        "software systems and applications.",
        {
            "Data Structures": 5,
            "Algorithms": 5,
            "Object-Oriented Programming": 5,
            "Problem Solving": 5,
            "System Design": 4,
            "Git": 4,
            "Unit Testing": 4,
            "SQL": 3,
            "Documentation": 3,
            "Agile": 3,
        },
    ),
    career(
        "data-analyst",
        "Data Analyst",
        "Data & AI",
        "Analyzes datasets and communicates findings "
        "through reports, dashboards and visualizations.",
        {
            "SQL": 5,
            "Excel": 5,
            "Statistics": 4,
            "Data Visualization": 5,
            "Power BI": 3,
            "Tableau": 3,
            "Python": 4,
            "Pandas": 4,
            "Communication": 4,
        },
    ),
    career(
        "data-scientist",
        "Data Scientist",
        "Data & AI",
        "Uses statistical methods and machine learning "
        "to investigate data and develop predictive models.",
        {
            "Python": 5,
            "Statistics": 5,
            "Probability": 4,
            "Machine Learning": 5,
            "SQL": 4,
            "Pandas": 5,
            "NumPy": 4,
            "Scikit-learn": 4,
            "Model Evaluation": 5,
            "Data Visualization": 4,
        },
    ),
    career(
        "machine-learning-engineer",
        "Machine Learning Engineer",
        "Data & AI",
        "Builds, evaluates and deploys machine learning "
        "systems for practical applications.",
        {
            "Python": 5,
            "Machine Learning": 5,
            "Deep Learning": 4,
            "Linear Algebra": 4,
            "PyTorch": 4,
            "Scikit-learn": 4,
            "Feature Engineering": 4,
            "Model Evaluation": 5,
            "MLOps": 4,
            "Docker": 3,
        },
    ),
    career(
        "ai-engineer",
        "AI Engineer",
        "Data & AI",
        "Integrates artificial intelligence models "
        "and services into usable software products.",
        {
            "Python": 5,
            "Machine Learning": 5,
            "Deep Learning": 4,
            "Natural Language Processing": 4,
            "Large Language Models": 4,
            "Prompt Engineering": 3,
            "REST APIs": 4,
            "Model Evaluation": 5,
            "PyTorch": 3,
            "MLOps": 3,
        },
    ),
    career(
        "data-engineer",
        "Data Engineer",
        "Data & AI",
        "Develops data pipelines and infrastructure "
        "for collecting, transforming and storing data.",
        {
            "SQL": 5,
            "Python": 5,
            "ETL": 5,
            "Data Warehousing": 5,
            "Database Design": 4,
            "Apache Spark": 4,
            "Apache Kafka": 3,
            "PostgreSQL": 3,
            "Distributed Systems": 3,
            "Docker": 3,
        },
    ),
    career(
        "cloud-engineer",
        "Cloud Engineer",
        "Cloud & Infrastructure",
        "Designs, deploys and maintains cloud-based "
        "infrastructure and services.",
        {
            "Linux": 5,
            "Networking": 5,
            "Cloud Computing": 5,
            "Terraform": 4,
            "Docker": 4,
            "Kubernetes": 3,
            "Identity and Access Management": 4,
            "Monitoring": 4,
            "Bash": 3,
        },
    ),
    career(
        "devops-engineer",
        "DevOps Engineer",
        "Cloud & Infrastructure",
        "Automates software delivery and manages "
        "development and operational infrastructure.",
        {
            "Linux": 5,
            "Git": 5,
            "CI/CD": 5,
            "Docker": 5,
            "Kubernetes": 4,
            "Terraform": 4,
            "Cloud Computing": 4,
            "Monitoring": 4,
            "Bash": 4,
            "Python": 3,
        },
    ),
    career(
        "site-reliability-engineer",
        "Site Reliability Engineer",
        "Cloud & Infrastructure",
        "Improves the reliability, availability and "
        "performance of software systems.",
        {
            "Linux": 5,
            "Monitoring": 5,
            "Distributed Systems": 5,
            "Networking": 4,
            "Python": 4,
            "Kubernetes": 4,
            "Incident Response": 5,
            "System Design": 4,
            "CI/CD": 3,
        },
    ),
    career(
        "cybersecurity-analyst",
        "Cybersecurity Analyst",
        "Cybersecurity",
        "Monitors systems for security issues and "
        "helps organizations respond to incidents.",
        {
            "Networking": 5,
            "Network Security": 5,
            "Security Monitoring": 5,
            "Incident Response": 5,
            "Linux": 4,
            "Vulnerability Assessment": 4,
            "Security Compliance": 3,
            "Cryptography": 3,
            "Python": 3,
        },
    ),
    career(
        "security-engineer",
        "Security Engineer",
        "Cybersecurity",
        "Designs protective controls and improves "
        "the security of applications and infrastructure.",
        {
            "Network Security": 5,
            "Cryptography": 4,
            "Identity and Access Management": 5,
            "OWASP": 5,
            "Vulnerability Assessment": 4,
            "Linux": 4,
            "Python": 4,
            "Networking": 4,
            "Security Compliance": 3,
        },
    ),
    career(
        "ui-ux-designer",
        "UI/UX Designer",
        "Design",
        "Designs usable, accessible and visually "
        "consistent digital product experiences.",
        {
            "Figma": 5,
            "User Research": 5,
            "Wireframing": 5,
            "Prototyping": 5,
            "Interaction Design": 4,
            "Visual Design": 4,
            "Usability Testing": 4,
            "Design Systems": 4,
            "Web Accessibility": 3,
        },
    ),
    career(
        "qa-engineer",
        "QA Engineer",
        "Quality Engineering",
        "Evaluates software quality by designing "
        "and executing structured testing processes.",
        {
            "Manual Testing": 5,
            "API Testing": 4,
            "Integration Testing": 4,
            "SQL": 3,
            "Documentation": 4,
            "Problem Solving": 4,
            "Test Automation": 3,
            "Agile": 3,
        },
    ),
    career(
        "automation-test-engineer",
        "Automation Test Engineer",
        "Quality Engineering",
        "Develops automated tests that verify "
        "software behaviour and prevent regressions.",
        {
            "Test Automation": 5,
            "Python": 4,
            "Selenium": 3,
            "Playwright": 3,
            "Pytest": 4,
            "API Testing": 5,
            "Integration Testing": 4,
            "CI/CD": 4,
            "Git": 4,
        },
    ),
    career(
        "game-developer",
        "Game Developer",
        "Specialized Engineering",
        "Implements interactive gameplay, game "
        "systems and real-time experiences.",
        {
            "Object-Oriented Programming": 5,
            "Game Design": 4,
            "Game Physics": 4,
            "Game Engine Development": 5,
            "C++": 3,
            "C#": 3,
            "Unity": 2,
            "Godot": 2,
            "Unreal Engine": 2,
            "Git": 4,
            "Problem Solving": 5,
        },
    ),
    career(
        "embedded-systems-engineer",
        "Embedded Systems Engineer",
        "Specialized Engineering",
        "Develops software that operates within "
        "hardware devices and embedded systems.",
        {
            "C": 5,
            "C++": 4,
            "Microcontrollers": 5,
            "Electronics": 4,
            "RTOS": 4,
            "Embedded Linux": 4,
            "Communication Protocols": 4,
            "Hardware Debugging": 5,
            "Git": 3,
        },
    ),
]


# Platform-independent competencies prevent every
# alternative technology from becoming mandatory.
SKILL_CATEGORIES["Mobile and Games"].extend([
    "Mobile App Development",
    "Game Engine Development",
])

SKILL_CATEGORIES["Design"].append("UI/UX Design")
SKILL_CATEGORIES["Cloud and Infrastructure"].append(
    "Cloud Computing"
)


SKILLS = {
    name: category
    for category, names in SKILL_CATEGORIES.items()
    for name in names
}


def validate_catalog():
    """Validate the internal consistency of the dataset."""

    all_names = [
        name
        for names in SKILL_CATEGORIES.values()
        for name in names
    ]

    if len(all_names) != len(set(all_names)):
        raise ValueError("Duplicate skill names")

    slugs = [item["slug"] for item in CAREERS]

    if len(slugs) != len(set(slugs)):
        raise ValueError("Duplicate career slugs")

    for item in CAREERS:
        if not item["skills"]:
            raise ValueError("Career without skills")

        for name, weight in item["skills"].items():
            if name not in SKILLS:
                raise ValueError(f"Unknown skill: {name}")

            if type(weight) is not int or not 1 <= weight <= 5:
                raise ValueError(f"Invalid weight: {name}")
