import random
from typing import List, Optional

from models import Question


QUESTION_BANK = {

    # =========================================================
    # HR
    # =========================================================

    "HR": {

        "Easy": [
            Question(
                "hr_e_01",
                "Tell me about yourself.",
                "Introduction",
                "Easy",
                ["self-introduction", "communication"]
            ),
            Question(
                "hr_e_02",
                "What are your main strengths?",
                "Strengths",
                "Easy",
                ["strengths", "self-awareness"]
            ),
            Question(
                "hr_e_03",
                "Why do you want to start your career in the technology field?",
                "Career Motivation",
                "Easy",
                ["motivation", "career"]
            ),
        ],

        "Medium": [
            Question(
                "hr_m_01",
                "Tell me about a project that you are proud of and explain your contribution.",
                "Projects",
                "Medium",
                ["projects", "ownership"]
            ),
            Question(
                "hr_m_02",
                "Describe a situation where you had to learn something difficult in a short amount of time.",
                "Learning",
                "Medium",
                ["learning", "adaptability"]
            ),
            Question(
                "hr_m_03",
                "Tell me about a time when you made a mistake and what you learned from it.",
                "Behavioral",
                "Medium",
                ["mistake", "learning"]
            ),
        ],

        "Hard": [
            Question(
                "hr_h_01",
                "Tell me about a situation where you disagreed with a teammate. How did you handle it?",
                "Conflict Management",
                "Hard",
                ["conflict", "teamwork"]
            ),
            Question(
                "hr_h_02",
                "Why should a company choose you over another candidate with similar technical skills?",
                "Self Positioning",
                "Hard",
                ["competition", "communication"]
            ),
            Question(
                "hr_h_03",
                "Describe a failure that significantly changed the way you approach problems.",
                "Failure Analysis",
                "Hard",
                ["failure", "reflection"]
            ),
        ],
    },

    # =========================================================
    # TECHNICAL
    # =========================================================

    "Technical": {

        "Easy": [
            Question(
                "tech_e_01",
                "What is the difference between a compiler and an interpreter?",
                "Programming Fundamentals",
                "Easy",
                ["compiler", "interpreter"]
            ),
            Question(
                "tech_e_02",
                "What is an algorithm?",
                "Algorithms",
                "Easy",
                ["algorithm", "fundamentals"]
            ),
            Question(
                "tech_e_03",
                "What is the difference between RAM and storage?",
                "Computer Fundamentals",
                "Easy",
                ["ram", "storage"]
            ),
        ],

        "Medium": [
            Question(
                "tech_m_01",
                "What is the difference between a process and a thread?",
                "Operating Systems",
                "Medium",
                ["process", "thread"]
            ),
            Question(
                "tech_m_02",
                "Explain time complexity and why Big O notation is useful.",
                "Algorithms",
                "Medium",
                ["big-o", "complexity"]
            ),
            Question(
                "tech_m_03",
                "What is the difference between authentication and authorization?",
                "Security",
                "Medium",
                ["authentication", "authorization"]
            ),
        ],

        "Hard": [
            Question(
                "tech_h_01",
                "How would you design a scalable web application that suddenly receives ten times its normal traffic?",
                "System Design",
                "Hard",
                ["scalability", "architecture"]
            ),
            Question(
                "tech_h_02",
                "Explain the trade-offs between SQL and NoSQL databases for a large application.",
                "Databases",
                "Hard",
                ["sql", "nosql", "architecture"]
            ),
            Question(
                "tech_h_03",
                "How would you investigate a production application that suddenly became extremely slow?",
                "Debugging",
                "Hard",
                ["debugging", "performance"]
            ),
        ],
    },

    # =========================================================
    # PYTHON
    # =========================================================

    "Python": {

        "Easy": [
            Question(
                "py_e_01",
                "What are the main features of Python?",
                "Python Fundamentals",
                "Easy",
                ["python", "fundamentals"]
            ),
            Question(
                "py_e_02",
                "What is the difference between a list and a tuple in Python?",
                "Data Structures",
                "Easy",
                ["list", "tuple"]
            ),
            Question(
                "py_e_03",
                "What is a Python dictionary?",
                "Data Structures",
                "Easy",
                ["dictionary", "mapping"]
            ),
        ],

        "Medium": [
            Question(
                "py_m_01",
                "Explain list comprehension with an example.",
                "Python Syntax",
                "Medium",
                ["list-comprehension"]
            ),
            Question(
                "py_m_02",
                "What is the difference between shallow copy and deep copy?",
                "Memory",
                "Medium",
                ["copy", "memory"]
            ),
            Question(
                "py_m_03",
                "Explain exception handling in Python.",
                "Error Handling",
                "Medium",
                ["try", "except", "finally"]
            ),
        ],

        "Hard": [
            Question(
                "py_h_01",
                "Explain Python decorators and give a practical use case.",
                "Advanced Python",
                "Hard",
                ["decorators"]
            ),
            Question(
                "py_h_02",
                "What is the Global Interpreter Lock and how does it affect multithreading?",
                "Concurrency",
                "Hard",
                ["gil", "threading"]
            ),
            Question(
                "py_h_03",
                "How would you optimize a Python application that is consuming too much memory?",
                "Performance",
                "Hard",
                ["optimization", "memory"]
            ),
        ],
    },

    # =========================================================
    # JAVA
    # =========================================================

    "Java": {

        "Easy": [
            Question(
                "java_e_01",
                "What are the main features of Java?",
                "Java Fundamentals",
                "Easy",
                ["java"]
            ),
            Question(
                "java_e_02",
                "What is the difference between JDK, JRE and JVM?",
                "Java Architecture",
                "Easy",
                ["jdk", "jre", "jvm"]
            ),
            Question(
                "java_e_03",
                "What is a class and what is an object in Java?",
                "OOP",
                "Easy",
                ["class", "object"]
            ),
        ],

        "Medium": [
            Question(
                "java_m_01",
                "Explain method overloading and method overriding.",
                "OOP",
                "Medium",
                ["overloading", "overriding"]
            ),
            Question(
                "java_m_02",
                "What is the difference between an interface and an abstract class?",
                "OOP",
                "Medium",
                ["interface", "abstract-class"]
            ),
            Question(
                "java_m_03",
                "Explain how exception handling works in Java.",
                "Exception Handling",
                "Medium",
                ["exceptions"]
            ),
        ],

        "Hard": [
            Question(
                "java_h_01",
                "Explain Java garbage collection and why memory leaks can still occur.",
                "Memory Management",
                "Hard",
                ["garbage-collection"]
            ),
            Question(
                "java_h_02",
                "How would you make a Java application thread-safe?",
                "Concurrency",
                "Hard",
                ["threading", "synchronization"]
            ),
            Question(
                "java_h_03",
                "Explain the difference between HashMap and ConcurrentHashMap.",
                "Collections",
                "Hard",
                ["hashmap", "concurrency"]
            ),
        ],
    },

    # =========================================================
    # SQL
    # =========================================================

    "SQL": {

        "Easy": [
            Question(
                "sql_e_01",
                "What is a primary key?",
                "Database Fundamentals",
                "Easy",
                ["primary-key"]
            ),
            Question(
                "sql_e_02",
                "What is the difference between DELETE, DROP and TRUNCATE?",
                "SQL Commands",
                "Easy",
                ["delete", "drop", "truncate"]
            ),
            Question(
                "sql_e_03",
                "What is a foreign key?",
                "Database Relationships",
                "Easy",
                ["foreign-key"]
            ),
        ],

        "Medium": [
            Question(
                "sql_m_01",
                "Explain INNER JOIN and LEFT JOIN with an example.",
                "Joins",
                "Medium",
                ["joins"]
            ),
            Question(
                "sql_m_02",
                "What is normalization and why is it useful?",
                "Database Design",
                "Medium",
                ["normalization"]
            ),
            Question(
                "sql_m_03",
                "What is an index and how can it improve query performance?",
                "Performance",
                "Medium",
                ["index", "optimization"]
            ),
        ],

        "Hard": [
            Question(
                "sql_h_01",
                "How would you optimize a SQL query that takes several seconds to execute?",
                "Query Optimization",
                "Hard",
                ["optimization"]
            ),
            Question(
                "sql_h_02",
                "Explain database transactions and the ACID properties.",
                "Transactions",
                "Hard",
                ["acid", "transactions"]
            ),
            Question(
                "sql_h_03",
                "What problems can occur with concurrent database transactions and how can they be handled?",
                "Concurrency",
                "Hard",
                ["concurrency", "transactions"]
            ),
        ],
    },

    # =========================================================
    # WEB DEVELOPMENT
    # =========================================================

    "Web Development": {

        "Easy": [
            Question(
                "web_e_01",
                "What is the difference between HTML, CSS and JavaScript?",
                "Web Fundamentals",
                "Easy",
                ["html", "css", "javascript"]
            ),
            Question(
                "web_e_02",
                "What is responsive web design?",
                "Frontend",
                "Easy",
                ["responsive-design"]
            ),
            Question(
                "web_e_03",
                "What is the difference between GET and POST requests?",
                "HTTP",
                "Easy",
                ["http", "get", "post"]
            ),
        ],

        "Medium": [
            Question(
                "web_m_01",
                "Explain the difference between cookies, localStorage and sessionStorage.",
                "Browser Storage",
                "Medium",
                ["storage", "cookies"]
            ),
            Question(
                "web_m_02",
                "What is an API and how does a frontend application communicate with one?",
                "APIs",
                "Medium",
                ["api", "http"]
            ),
            Question(
                "web_m_03",
                "What is CORS and why can it cause problems in web applications?",
                "Web Security",
                "Medium",
                ["cors"]
            ),
        ],

        "Hard": [
            Question(
                "web_h_01",
                "How would you improve the performance of a web application with a slow initial load time?",
                "Performance",
                "Hard",
                ["performance"]
            ),
            Question(
                "web_h_02",
                "Explain the difference between server-side rendering and client-side rendering.",
                "Architecture",
                "Hard",
                ["ssr", "csr"]
            ),
            Question(
                "web_h_03",
                "How would you design authentication for a modern web application?",
                "Security",
                "Hard",
                ["authentication"]
            ),
        ],
    },

    # =========================================================
    # CYBERSECURITY
    # =========================================================

    "Cybersecurity": {

        "Easy": [
            Question(
                "cyber_e_01",
                "What is phishing?",
                "Security Fundamentals",
                "Easy",
                ["phishing"]
            ),
            Question(
                "cyber_e_02",
                "What is malware?",
                "Security Fundamentals",
                "Easy",
                ["malware"]
            ),
            Question(
                "cyber_e_03",
                "Why are strong passwords important?",
                "Security Fundamentals",
                "Easy",
                ["passwords"]
            ),
        ],

        "Medium": [
            Question(
                "cyber_m_01",
                "What is the difference between symmetric and asymmetric encryption?",
                "Cryptography",
                "Medium",
                ["encryption"]
            ),
            Question(
                "cyber_m_02",
                "What is SQL injection and how can developers prevent it?",
                "Web Security",
                "Medium",
                ["sql-injection"]
            ),
            Question(
                "cyber_m_03",
                "What is the principle of least privilege?",
                "Security Architecture",
                "Medium",
                ["least-privilege"]
            ),
        ],

        "Hard": [
            Question(
                "cyber_h_01",
                "A company discovers unusual outbound network traffic from an internal server. How would you investigate it?",
                "Incident Response",
                "Hard",
                ["incident-response"]
            ),
            Question(
                "cyber_h_02",
                "Explain how a zero-day vulnerability differs from a known vulnerability.",
                "Vulnerabilities",
                "Hard",
                ["zero-day"]
            ),
            Question(
                "cyber_h_03",
                "How would you design a defense-in-depth strategy for a web application?",
                "Security Architecture",
                "Hard",
                ["defense-in-depth"]
            ),
        ],
    },

    # =========================================================
    # FRESHER
    # =========================================================

    "Fresher": {

        "Easy": [
            Question(
                "fresh_e_01",
                "Tell me about yourself.",
                "Introduction",
                "Easy",
                ["introduction"]
            ),
            Question(
                "fresh_e_02",
                "Why did you choose Information Technology?",
                "Education",
                "Easy",
                ["education", "motivation"]
            ),
            Question(
                "fresh_e_03",
                "What programming language are you most comfortable with?",
                "Technical Basics",
                "Easy",
                ["programming"]
            ),
        ],

        "Medium": [
            Question(
                "fresh_m_01",
                "Explain one technical project you have worked on and the problem it solves.",
                "Projects",
                "Medium",
                ["projects"]
            ),
            Question(
                "fresh_m_02",
                "What was the most difficult technical problem you faced in a project?",
                "Problem Solving",
                "Medium",
                ["debugging", "problem-solving"]
            ),
            Question(
                "fresh_m_03",
                "How do you learn a technology that you have never used before?",
                "Learning",
                "Medium",
                ["learning"]
            ),
        ],

        "Hard": [
            Question(
                "fresh_h_01",
                "Suppose you join a team and receive a task involving a technology you have never used. What would you do?",
                "Adaptability",
                "Hard",
                ["learning", "adaptability"]
            ),
            Question(
                "fresh_h_02",
                "Explain a situation where your project did not work as expected and how you solved it.",
                "Problem Solving",
                "Hard",
                ["debugging", "projects"]
            ),
            Question(
                "fresh_h_03",
                "If you had one month to become job-ready for a software development role, how would you plan your preparation?",
                "Career Planning",
                "Hard",
                ["planning", "career"]
            ),
        ],
    },
}


from question_bank_expanded import expanded_questions

for _expanded_category, _expanded_levels in expanded_questions().items():
    _existing_levels = QUESTION_BANK.setdefault(_expanded_category, {"Easy": [], "Medium": [], "Hard": []})
    _known_text = {question.text.strip().casefold() for questions in _existing_levels.values() for question in questions}
    for _level, _questions in _expanded_levels.items():
        _target = _existing_levels.setdefault(_level, [])
        for _question in _questions:
            if _question.text.strip().casefold() not in _known_text:
                _target.append(_question)
                _known_text.add(_question.text.strip().casefold())


class QuestionBank:

    def __init__(self):
        self.questions = QUESTION_BANK
        self.random = random.Random()

    def get_questions(
        self,
        interview_type: str,
        difficulty: str
    ) -> List[Question]:

        return self.questions.get(
            interview_type,
            self.questions["Fresher"]
        ).get(
            difficulty,
            self.questions["Fresher"]["Easy"]
        )

    def get_first_question(
        self,
        interview_type: str,
        difficulty: str
    ) -> Optional[Question]:

        questions = self.get_questions(
            interview_type,
            difficulty
        )

        if not questions:
            return None

        return self.random.choice(questions)

    def get_fallback_question(
        self,
        interview_type: str,
        difficulty: str,
        used_ids: List[str]
    ) -> Optional[Question]:

        questions = self.get_questions(
            interview_type,
            difficulty
        )

        unused = [
            question
            for question in questions
            if question.question_id not in used_ids
        ]

        if not unused:
            return None

        return self.random.choice(unused)
