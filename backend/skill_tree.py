
SKILL_QUESTION_TREE = {

    "java": {
        "intro": [
            "Explain Java architecture.",
            "Why is Java platform independent?",
            "Difference between JDK, JRE, and JVM.",
            "Explain Super Keyword in Java.",
            "Explain 'this' keyword in Java.",
            "Explain public static void main(String[] args) method.",
            "What are Java primitive data types?",
            "What is the difference between == and .equals() in Java?",
            "What is object and class in Java?",
            "What is constructor in Java?",
            "What is method overloading and method overriding? Explain with example.",
            "What is interface and abstract class?",
            "What is exception handling in Java?",
            "Explain try-catch-finally block in Java.",
            "What is multithreading in Java?",
            "What is the difference between Process and Thread?",
            "What is synchronization in Java?",
            "What are Java Collections?",
            "What is Generics in Java?",
            "What is Lambda Expression in Java?",
            "Explain operators in Java.",
            "What are access modifiers in Java?",
            "Differentiate between ArrayList and LinkedList in Java."
        ],

        "oops": {
            "questions": [
                "What are OOPS concepts?",
                "Explain OOPS with a real-world example.",
                "Why OOPS over Procedural programming?",
                "Explain four pillars of OOPS.",
                "Explain with example: class and object, inheritance, polymorphism, abstraction, encapsulation.",
                "Difference between Object-Oriented and Procedural-Oriented Programming."
            ],
            "deep": {
                "encapsulation": [
                    "What is encapsulation?",
                    "How to implement it using private keywords?",
                    "Data hiding vs Encapsulation.",
                    "Can we have a class as private?"
                ],
                "inheritance": [
                    "Types of inheritance in Java.",
                    "Why is multiple inheritance not supported via classes?",
                    "Diamond problem in Java.",
                    "IS-A vs HAS-A relationship."
                ],
                "polymorphism": [
                    "Method Overloading vs Overriding.",
                    "Compile-time vs Runtime polymorphism.",
                    "Can we override a static method?",
                    "Covariant return types in overriding."
                ],
                "abstraction": [
                    "Abstract class vs Interface.",
                    "When to use an interface?",
                    "What is a Marker interface?",
                    "Default and Static methods in interfaces (Java 8)."
                ]
            }
        },

        "memory_management": {
            "questions": [
                "How does Garbage Collection work?",
                "Stack vs Heap memory.",
                "What is a Memory Leak in Java?"
            ],
            "deep": {
                "gc_algorithms": [
                    "G1 Garbage Collector vs CMS.",
                    "What is Stop-The-World event?",
                    "Minor, Major, and Full GC."
                ],
                "references": [
                    "Strong, Weak, Soft, and Phantom references."
                ]
            }
        },

        "collections": {
            "questions": [
                "Hierarchy of Collection Framework.",
                "Fail-fast vs Fail-safe iterators.",
                "Internal working of HashMap."
            ],
            "deep": {
                "streams": [
                    "What is Stream API?",
                    "Intermediate vs Terminal operations.",
                    "Parallel Streams performance."
                ],
                "sorting": [
                    "Comparable vs Comparator.",
                    "How does TreeMap maintain order?"
                ]
            }
        },

        "spring_boot": {
            "intro": [
                "What is Dependency Injection?",
                "Spring vs Spring Boot.",
                "@SpringBootApplication annotation components."
            ],
            "deep": {
                "beans": [
                    "Bean Scopes: Singleton, Prototype, Request, Session.",
                    "Life cycle of a Spring Bean."
                ],
                "rest": [
                    "@RestController vs @Controller.",
                    "How to handle exceptions globally in Spring Boot?"
                ]
            }
        }
    },}

# 🔑 Keywords for dynamic detection (VERY IMPORTANT)
KEYWORDS = [
    "java", "python", "sql", "database", "docker", "microservices",
    "system design", "oops", "object oriented",
    "encapsulation", "inheritance", "polymorphism", "abstraction",
    "spring", "spring boot", "collections", "garbage collection",
    "hashmap", "streams", "kafka", "rabbitmq", "api gateway",
    "scaling", "load balancer", "caching", "cap theorem"
]
FILLER_WORDS = [
    "uh", "um", "uhh", "umm",
    "like", "you know", "i mean",
    "actually", "basically", "literally",
    "so", "okay", "right", "hmm",
    "kind of", "sort of",
    "let me think", "as such"
]
INTERVIEWER_TRANSITIONS = [
    "Alright.",
    "Okay.",
    "Great.",
    "Good.",
    "Hmm, interesting.",
    "That makes sense.",
    "I see.",
    "Alright, moving on.",
    "Okay, let’s talk about this.",
    "So tell me,"
]
SKILL_SYNONYMS = {
    "java": ["java", "jvm", "jdk"],
    "python": ["python"],
    "sql_databases": ["sql", "database", "db", "queries"],
    "docker": ["docker", "containerization", "containers"],
    "microservices": ["microservices", "distributed services"],
    "system_design": [
        "system design",
        "high level design",
        "low level design",
        "scalable systems"
    ]
}
