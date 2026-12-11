"""Curated learning paths and prerequisite relationships."""


def course(hours, prerequisites, topics, project, resource):
    return {
        "hours": hours,
        "prerequisites": prerequisites,
        "topics": topics,
        "project": project,
        "resource": resource,
    }


LEARNING_CATALOG = {

    "Python": course(
        25, [],
        ["Variables", "Control flow", "Functions",
         "Collections", "OOP", "Exception handling"],
        "Build a command-line expense tracker.",
        "Official Python Tutorial",
    ),

    "SQL": course(
        18, [],
        ["SELECT", "Filtering", "Joins", "Aggregation",
         "Subqueries", "Window functions"],
        "Build and query a student database.",
        "SQLBolt",
    ),

    "Git": course(
        8, [],
        ["Repositories", "Commits", "Branches",
         "Merging", "Remote repositories"],
        "Maintain a version-controlled project.",
        "Pro Git Book",
    ),

    "GitHub": course(
        5, ["Git"],
        ["Repositories", "Pull requests",
         "Issues", "README documentation"],
        "Publish a documented project.",
        "GitHub Skills",
    ),

    "HTML": course(
        10, [],
        ["Semantic HTML", "Forms", "Accessibility"],
        "Build a personal portfolio page.",
        "MDN Learn Web Development",
    ),

    "CSS": course(
        15, ["HTML"],
        ["Selectors", "Box model", "Flexbox",
         "Grid", "Responsive design"],
        "Build a responsive dashboard.",
        "MDN CSS Learning Resources",
    ),

    "JavaScript": course(
        30, [],
        ["Variables", "Functions", "Arrays",
         "Objects", "DOM", "Promises", "Async/await"],
        "Build an interactive task manager.",
        "MDN JavaScript Guide",
    ),

    "TypeScript": course(
        15, ["JavaScript"],
        ["Types", "Interfaces", "Generics",
         "Type narrowing"],
        "Convert a JavaScript app to TypeScript.",
        "TypeScript Handbook",
    ),

    "React": course(
        25, ["JavaScript", "HTML", "CSS"],
        ["Components", "Props", "State", "Hooks",
         "Forms", "API integration"],
        "Build a career exploration dashboard.",
        "Official React Learn",
    ),

    "Tailwind CSS": course(
        10, ["CSS"],
        ["Utility classes", "Responsive layouts",
         "Themes", "Reusable components"],
        "Design a responsive application interface.",
        "Tailwind CSS Documentation",
    ),

    "REST API": course(
        10, [],
        ["HTTP methods", "Status codes", "JSON",
         "Authentication", "API design"],
        "Design a REST API for a task manager.",
        "MDN HTTP Documentation",
    ),

    "FastAPI": course(
        18, ["Python", "REST API"],
        ["Routing", "Pydantic", "Dependencies",
         "Authentication", "Error handling"],
        "Build a documented backend API.",
        "Official FastAPI Tutorial",
    ),

    "PostgreSQL": course(
        15, ["SQL"],
        ["Schemas", "Constraints", "Indexes",
         "Transactions", "Query optimization"],
        "Design a relational application database.",
        "PostgreSQL Tutorial",
    ),

    "SQLAlchemy": course(
        15, ["Python", "SQL"],
        ["ORM models", "Sessions", "Relationships",
         "Queries", "Transactions"],
        "Connect an application to PostgreSQL.",
        "SQLAlchemy Unified Tutorial",
    ),

    "Alembic": course(
        6, ["SQLAlchemy"],
        ["Revisions", "Migrations", "Upgrade",
         "Downgrade", "Schema synchronization"],
        "Implement database migration history.",
        "Alembic Documentation",
    ),

    "Linux": course(
        12, [],
        ["Filesystem", "Shell commands",
         "Permissions", "Processes"],
        "Set up a local development environment.",
        "Linux Journey",
    ),

    "Docker": course(
        15, ["Linux"],
        ["Images", "Containers", "Dockerfiles",
         "Volumes", "Networking", "Compose"],
        "Containerize a web application.",
        "Docker Get Started",
    ),

    "Kubernetes": course(
        25, ["Docker"],
        ["Pods", "Deployments", "Services",
         "Configuration", "Scaling"],
        "Deploy a sample containerized application.",
        "Kubernetes Basics",
    ),

    "NumPy": course(
        10, ["Python"],
        ["Arrays", "Indexing", "Broadcasting",
         "Vectorization", "Matrix operations"],
        "Implement numerical data transformations.",
        "NumPy User Guide",
    ),

    "Pandas": course(
        12, ["Python"],
        ["DataFrames", "Cleaning", "Grouping",
         "Merging", "Missing values"],
        "Analyze a public dataset.",
        "Pandas Getting Started",
    ),

    "Statistics": course(
        20, [],
        ["Descriptive statistics", "Probability",
         "Distributions", "Sampling",
         "Hypothesis testing"],
        "Create a statistical analysis report.",
        "Khan Academy Statistics and Probability",
    ),

    "Machine Learning": course(
        35, ["Python", "NumPy", "Statistics"],
        ["Regression", "Classification",
         "Feature engineering", "Evaluation",
         "Cross-validation", "Overfitting"],
        "Train and evaluate a classification model.",
        "Google Machine Learning Crash Course",
    ),

    "scikit-learn": course(
        15, ["Machine Learning"],
        ["Estimators", "Preprocessing", "Pipelines",
         "Model selection", "Metrics"],
        "Build a reproducible ML pipeline.",
        "Scikit-learn User Guide",
    ),

    "Deep Learning": course(
        30, ["Machine Learning"],
        ["Neural networks", "Backpropagation",
         "Activation functions", "Optimizers",
         "Regularization", "CNNs"],
        "Train a neural network classifier.",
        "Dive into Deep Learning",
    ),

    "PyTorch": course(
        25, ["Deep Learning"],
        ["Tensors", "Autograd", "Datasets",
         "DataLoaders", "Training loops",
         "Model evaluation"],
        "Build an image classification model.",
        "PyTorch Learn the Basics",
    ),

    "TensorFlow": course(
        25, ["Deep Learning"],
        ["Tensors", "Keras", "Model training",
         "Callbacks", "Evaluation"],
        "Implement a neural network with Keras.",
        "TensorFlow Tutorials",
    ),

    "Computer Vision": course(
        25, ["Deep Learning"],
        ["Image representation", "Convolution",
         "Classification", "Transfer learning",
         "Image augmentation"],
        "Build an image recognition application.",
        "OpenCV Tutorials",
    ),

    "NLP": course(
        25, ["Machine Learning"],
        ["Tokenization", "Text representation",
         "Embeddings", "Text classification",
         "Transformers"],
        "Build a text classification system.",
        "Hugging Face Learning Resources",
    ),

    "Data Structures": course(
        30, [],
        ["Arrays", "Linked lists", "Stacks",
         "Queues", "Trees", "Graphs", "Hash tables"],
        "Implement fundamental data structures.",
        "OpenDSA",
    ),

    "Algorithms": course(
        30, ["Data Structures"],
        ["Sorting", "Searching", "Recursion",
         "Complexity", "Dynamic programming"],
        "Create a collection of algorithm solutions.",
        "MIT OpenCourseWare Algorithms",
    ),

    "Testing": course(
        12, [],
        ["Unit testing", "Integration testing",
         "Assertions", "Mocking", "Test coverage"],
        "Create an automated application test suite.",
        "Software testing documentation",
    ),

    "CI/CD": course(
        12, ["Git", "Testing"],
        ["Build automation", "Test automation",
         "Pipelines", "Deployment workflows"],
        "Automate project validation on GitHub.",
        "GitHub Actions Documentation",
    ),
}