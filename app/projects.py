"""Ordered public portfolio. The first entry is the default showcase.

Keep IDs stable for bookmarks and return links. A project has one launch
target: a demo collection, public repository, Flask endpoint or legacy file.
Labels in the catalog also supply both filter menus.
"""

PROJECTS = [
    {
        "id": "local-websites",
        "title": "Local Business Websites",
        "category": "Web development",
        "description": (
            "I built five sites with one shared TypeScript library. Try a service "
            "request, compare landscaping projects or plan a stay for your dog. "
            "The businesses are fictional and all requests are simulated."
        ),
        "tech_stack": ["TypeScript", "HTML", "CSS", "Playwright", "GitHub Actions"],
        "notes": (
            "Each site has its own configuration, design and Git history. "
            "The shared library validates the content and generates static pages. "
            "All five demos run entirely in your browser."
        ),
        "folder": "local-websites",
        "demos": [
            ("automotive", "Torque Ridge", "Diesel & auto repair"),
            ("home-services", "Bluebird Air", "Heating & cooling"),
            ("contractors", "Stone & Sedge", "Landscape design"),
            ("appointments", "Wagglewood", "Dog care & boarding"),
            ("storefront", "Daybreak", "Coffee & bakery"),
        ],
    },
    {
        "id": "genai-rag",
        "title": "GenAI RAG",
        "category": "AI & machine learning",
        "description": "Ask questions across local folders and check each answer against the "
                       "original PDF page, spreadsheet or document passage.",
        "tech_stack": ["Python", "Ollama", "SQLite", "Docker"],
        "repository": "https://github.com/davenull311/GenAI_RAG",
        "notes": "I combined keyword and embedding search so exact terms and related ideas "
                 "both turn up. The index stays local, and the answer model can change "
                 "without rebuilding it.",
    },
    {
        "id": "image-recognition",
        "title": "Image Recognition",
        "category": "AI & machine learning",
        "description": "Upload a photo to see ResNet50’s three most likely labels and confidence "
                       "scores. My own profile photo makes a good test of the model’s limits.",
        "tech_stack": ["Python", "TensorFlow", "FastAPI", "Node.js", "Docker"],
        "repository": "https://github.com/davenull311/image-recognition-app",
        "notes": "A Node.js interface sends the image to a Python service. The API converts "
                 "it to RGB, resizes it to 224 × 224 pixels and ranks ImageNet labels. "
                 "An unfamiliar object can still get a confident prediction.",
    },
    {
        "id": "seaport",
        "title": "SeaPort",
        "category": "Simulation",
        "description": "Watch ships compete for berths and crew in a Java simulation. "
                       "Change the harbor scenario and follow the scheduler in a browser.",
        "tech_stack": ["Java", "JavaScript", "HTML", "CSS"],
        "repository": "https://github.com/davenull311/SeaPort",
        "notes": "This began as an undergraduate concurrency project in Swing. I expanded "
                 "it into a Java 21 simulation with a browser dashboard that shows "
                 "job progress, crew availability and waiting ships.",
    },
    {
        "id": "infrastructure",
        "title": "Research Cloud",
        "category": "Infrastructure",
        "description": "Follow a virtual machine launch or a dataset read. Change the "
                       "number of workers to find the bottleneck in a sample research cloud.",
        "tech_stack": ["Linux", "OpenStack", "Ceph", "JavaScript"],
        "endpoint": "infrastructure",
        "action": "Explore architecture",
        "notes": "I built a browser model with fictional capacity limits. The same workload "
                 "can be limited by compute, networking or storage, depending on the resources available.",
    },
    {
        "id": "puzzle",
        "title": "Puzzle",
        "category": "Games",
        "description": "Piece together a photograph or turn your live camera feed into a jigsaw.",
        "tech_stack": ["JavaScript", "Canvas", "MediaDevices"],
        "notes": "Each pair of neighbors shares one curved edge. The board remembers placed "
                 "pieces by position, so rotating a phone keeps the game intact.",
        "entry": "puzzle.html",
        "action": "Play Puzzle",
    },
    {
        "id": "webcomponents",
        "title": "Web Components",
        "category": "Web development",
        "description": "Try nine interactive examples, from an animated checkbox to a lighthouse at dusk.",
        "tech_stack": ["HTML", "CSS", "JavaScript"],
        "notes": "Each example runs in its own document so its styles stay independent. "
                 "Open a demo on its own or follow the links to its HTML and CSS.",
        "entry": "index.html",
        "action": "Explore components",
    },
]
