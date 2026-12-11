"""Curated technical interview and assessment questions."""


def question(
    id, skill, difficulty, prompt,
    options, correct_index, explanation
):
    return {
        "id": id,
        "skill": skill,
        "difficulty": difficulty,
        "prompt": prompt,
        "options": options,
        "correct_index": correct_index,
        "explanation": explanation,
    }


QUESTION_BANK = [

    # Python

    question(
        "py-01", "Python", "beginner",
        "Which Python collection is immutable?",
        ["List", "Dictionary", "Tuple", "Set"],
        2,
        "Tuples are immutable sequences.",
    ),

    question(
        "py-02", "Python", "beginner",
        "Which keyword defines a function?",
        ["func", "define", "def", "function"],
        2,
        "The def keyword defines a Python function.",
    ),

    question(
        "py-03", "Python", "intermediate",
        "What does a generator use to return successive values?",
        ["return only", "yield", "break", "pass"],
        1,
        "Yield produces a value and suspends generator execution.",
    ),

    question(
        "py-04", "Python", "advanced",
        "What is the main purpose of a context manager?",
        [
            "Increase CPU frequency",
            "Manage resource setup and cleanup",
            "Compile Python into Java",
            "Disable exceptions",
        ],
        1,
        "Context managers provide structured resource management.",
    ),

    # SQL

    question(
        "sql-01", "SQL", "beginner",
        "Which statement retrieves data?",
        ["INSERT", "DELETE", "SELECT", "UPDATE"],
        2,
        "SELECT retrieves rows from a database.",
    ),

    question(
        "sql-02", "SQL", "intermediate",
        "Which clause filters grouped results?",
        ["WHERE", "HAVING", "ORDER BY", "FROM"],
        1,
        "HAVING filters groups after aggregation.",
    ),

    question(
        "sql-03", "SQL", "intermediate",
        "Which join returns only matching rows?",
        [
            "LEFT JOIN",
            "FULL OUTER JOIN",
            "INNER JOIN",
            "CROSS JOIN",
        ],
        2,
        "INNER JOIN returns rows satisfying the join condition.",
    ),

    question(
        "sql-04", "SQL", "advanced",
        "What is the primary benefit of a suitable index?",
        [
            "Faster data retrieval",
            "Unlimited storage",
            "Automatic normalization",
            "Elimination of transactions",
        ],
        0,
        "Indexes can reduce the work required to locate rows.",
    ),

    # Git

    question(
        "git-01", "Git", "beginner",
        "Which command records staged changes?",
        ["git push", "git commit", "git clone", "git fetch"],
        1,
        "Git commit records the staged snapshot.",
    ),

    question(
        "git-02", "Git", "intermediate",
        "Which command creates a local copy of a repository?",
        ["git clone", "git merge", "git status", "git add"],
        0,
        "Git clone copies a repository and its history.",
    ),

    # FastAPI

    question(
        "api-01", "FastAPI", "beginner",
        "Which library validates request models in FastAPI?",
        ["Pandas", "NumPy", "Pydantic", "Matplotlib"],
        2,
        "FastAPI integrates Pydantic for data validation.",
    ),

    question(
        "api-02", "FastAPI", "intermediate",
        "What is Depends primarily used for?",
        [
            "Image rendering",
            "Dependency injection",
            "Database indexing",
            "CSS generation",
        ],
        1,
        "Depends declares reusable request dependencies.",
    ),

    # REST API

    question(
        "rest-01", "REST API", "beginner",
        "Which HTTP method is intended for retrieving data?",
        ["POST", "DELETE", "GET", "PATCH"],
        2,
        "GET retrieves a representation of a resource.",
    ),

    question(
        "rest-02", "REST API", "intermediate",
        "Which status code indicates successful resource creation?",
        ["200", "201", "404", "500"],
        1,
        "HTTP 201 Created indicates successful resource creation.",
    ),

    # React

    question(
        "react-01", "React", "beginner",
        "Which hook manages local component state?",
        ["useState", "useRef", "useEffect", "useMemo"],
        0,
        "useState manages state within a function component.",
    ),

    question(
        "react-02", "React", "intermediate",
        "What are props used for?",
        [
            "Passing inputs to components",
            "Creating database tables",
            "Compiling Python",
            "Managing DNS",
        ],
        0,
        "Props allow components to receive input values.",
    ),

    # Machine Learning

    question(
        "ml-01", "Machine Learning", "beginner",
        "Which learning type uses labelled training examples?",
        [
            "Unsupervised learning",
            "Supervised learning",
            "Clustering only",
            "Random sampling",
        ],
        1,
        "Supervised learning uses labelled examples.",
    ),

    question(
        "ml-02", "Machine Learning", "intermediate",
        "What is overfitting?",
        [
            "Learning training-specific patterns that generalize poorly",
            "Using too little disk space",
            "Increasing network bandwidth",
            "Removing all model parameters",
        ],
        0,
        "Overfitting occurs when a model generalizes poorly.",
    ),

    question(
        "ml-03", "Machine Learning", "advanced",
        "What is the purpose of cross-validation?",
        [
            "Encrypt training data",
            "Estimate performance across data partitions",
            "Remove every model parameter",
            "Guarantee perfect accuracy",
        ],
        1,
        "Cross-validation evaluates models across multiple splits.",
    ),

    # Deep Learning

    question(
        "dl-01", "Deep Learning", "beginner",
        "What introduces nonlinearity into a neural network?",
        [
            "Activation functions",
            "File extensions",
            "Database keys",
            "HTTP headers",
        ],
        0,
        "Nonlinear activation functions enable nonlinear mappings.",
    ),

    question(
        "dl-02", "Deep Learning", "intermediate",
        "What does backpropagation calculate?",
        [
            "Database indexes",
            "Gradients of the loss",
            "Screen resolution",
            "File permissions",
        ],
        1,
        "Backpropagation computes gradients using the chain rule.",
    ),

    # PyTorch

    question(
        "torch-01", "PyTorch", "beginner",
        "What is the fundamental array-like data structure?",
        ["Tensor", "Router", "DataFrame", "Repository"],
        0,
        "Tensors represent multidimensional numerical arrays.",
    ),

    question(
        "torch-02", "PyTorch", "intermediate",
        "What does loss.backward() compute?",
        [
            "Network requests",
            "Model parameter gradients",
            "Database migrations",
            "Image file paths",
        ],
        1,
        "Backward computes gradients through the computation graph.",
    ),

    # Docker

    question(
        "docker-01", "Docker", "beginner",
        "What is a Docker image?",
        [
            "A runnable container template",
            "A JPEG photograph",
            "A SQL query",
            "A Git branch",
        ],
        0,
        "A Docker image contains the files and configuration used to create containers.",
    ),

    question(
        "docker-02", "Docker", "intermediate",
        "What is a Docker volume commonly used for?",
        [
            "Changing monitor brightness",
            "Persistent application data",
            "Training neural networks automatically",
            "Replacing HTTP",
        ],
        1,
        "Volumes provide storage independent of a container's writable layer.",
    ),
]


INTERVIEW_BANK = [

    {
        "id": "int-py-01",
        "skill": "Python",
        "difficulty": "beginner",
        "prompt": "Explain the difference between lists and tuples.",
        "concepts": ["mutable", "immutable", "sequence"],
        "reference": (
            "Lists and tuples are ordered sequences. "
            "Lists are mutable, while tuples are immutable."
        ),
    },

    {
        "id": "int-py-02",
        "skill": "Python",
        "difficulty": "intermediate",
        "prompt": "Explain how Python generators work.",
        "concepts": ["yield", "iterator", "lazy"],
        "reference": (
            "Generators produce values lazily using yield "
            "and implement the iterator protocol."
        ),
    },

    {
        "id": "int-sql-01",
        "skill": "SQL",
        "difficulty": "beginner",
        "prompt": "Explain the purpose of a primary key.",
        "concepts": ["unique", "row", "identifier"],
        "reference": (
            "A primary key uniquely identifies each row "
            "and does not permit null values."
        ),
    },

    {
        "id": "int-sql-02",
        "skill": "SQL",
        "difficulty": "intermediate",
        "prompt": "Explain database indexing.",
        "concepts": ["search", "performance", "storage"],
        "reference": (
            "Indexes help locate records efficiently, improving "
            "some query performance at the cost of additional "
            "storage and write-maintenance overhead."
        ),
    },

    {
        "id": "int-api-01",
        "skill": "FastAPI",
        "difficulty": "intermediate",
        "prompt": "Explain dependency injection in FastAPI.",
        "concepts": ["depends", "reusable", "dependency"],
        "reference": (
            "FastAPI uses Depends to declare dependencies, "
            "allowing reusable logic such as authentication "
            "and database sessions."
        ),
    },

    {
        "id": "int-ml-01",
        "skill": "Machine Learning",
        "difficulty": "beginner",
        "prompt": "Explain supervised learning.",
        "concepts": ["labelled", "training", "prediction"],
        "reference": (
            "Supervised learning trains models using labelled "
            "examples to make predictions on unseen inputs."
        ),
    },

    {
        "id": "int-ml-02",
        "skill": "Machine Learning",
        "difficulty": "intermediate",
        "prompt": "Explain overfitting and how it can be reduced.",
        "concepts": [
            "training", "generalization", "regularization"
        ],
        "reference": (
            "Overfitting occurs when a model learns training-specific "
            "patterns and generalizes poorly. Regularization, "
            "validation and appropriate model complexity can help."
        ),
    },

    {
        "id": "int-dl-01",
        "skill": "Deep Learning",
        "difficulty": "intermediate",
        "prompt": "Explain backpropagation.",
        "concepts": ["gradient", "loss", "chain rule"],
        "reference": (
            "Backpropagation applies the chain rule to compute "
            "gradients of the loss with respect to model parameters."
        ),
    },

    {
        "id": "int-react-01",
        "skill": "React",
        "difficulty": "beginner",
        "prompt": "Explain the difference between props and state.",
        "concepts": ["props", "state", "component"],
        "reference": (
            "Props are inputs supplied to a component. "
            "State represents data managed by the component."
        ),
    },

    {
        "id": "int-git-01",
        "skill": "Git",
        "difficulty": "beginner",
        "prompt": "Explain the difference between commit and push.",
        "concepts": ["local", "remote", "repository"],
        "reference": (
            "A commit records a snapshot in the local repository. "
            "Push transfers commits to a remote repository."
        ),
    },
]