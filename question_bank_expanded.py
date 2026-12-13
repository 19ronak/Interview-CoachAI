"""Topic-driven, curated expansion data for the interview question bank.

Each category has 50 distinct topics. Prompts are assembled centrally to keep
question content out of frontend components and maintainable alongside the
existing hand-curated QUESTION_BANK.
"""

TOPICS: dict[str, list[str]] = {
    "HR": "career motivation; strengths; professional weakness; company fit; five-year goals; difficult feedback; deadline management; teamwork; personal motivation; candidate differentiation; career goals; recovering from failure; leadership without authority; questions for an interviewer; conflict resolution; ambiguity at work; competing priorities; stakeholder communication; ethical judgment; adapting to change; receiving critical feedback; influencing a decision; learning from a mistake; handling a missed target; taking ownership; supporting an underperforming teammate; working with a difficult colleague; disagreeing with a manager; communicating bad news; managing stress; inclusive collaboration; customer empathy; initiative; measuring personal success; making a trade-off; asking for help; handling confidential information; motivation during repetitive work; resilience after rejection; mentoring a peer; making a decision with incomplete information; explaining a career transition; explaining an employment gap; negotiating priorities; exceeding expectations; responding to a sudden change; working across cultures; resolving a misunderstanding; describing a proud achievement; receiving recognition; defining a healthy team culture".split("; "),
    "Technical": "data structures; algorithm selection; complexity analysis; process scheduling; thread synchronization; memory allocation; cache invalidation; HTTP request lifecycle; DNS resolution; TLS handshake; load balancing; horizontal scaling; database transactions; eventual consistency; message queues; REST API design; authentication versus authorization; secure secrets management; observability; distributed tracing; fault tolerance; circuit breakers; rate limiting; race conditions; deadlock prevention; garbage collection; compiler versus interpreter; API versioning; schema evolution; network partition; latency versus throughput; blue-green deployment; graceful degradation; test pyramid; property-based testing; dependency injection; event-driven architecture; idempotent operations; database indexing; data replication; backup recovery; container isolation; Linux process signals; resource contention; thread pools; cache eviction; service discovery; backward compatibility; incident severity; error budgets; technical debt".split("; "),
    "Python": "variables and data types; list versus tuple; sets and dictionaries; mutability and hashability; function arguments; recursion; object-oriented design; inheritance and composition; polymorphism; exception hierarchy; context managers; file handling; list comprehensions; generator expressions; decorators; generators; iterators and iterables; modules and packages; virtual environments; dependency pinning; GIL behavior; threading versus multiprocessing; asyncio event loop; memory management; garbage collection; shallow and deep copies; descriptors; metaclasses; dataclasses; type hints; structural pattern matching; closures; lexical scope; functools and itertools; Python testing; mocking dependencies; logging practices; profiling bottlenecks; time and space complexity; sorting algorithms; dictionary collision handling; serialization formats; secure subprocess use; SQLAlchemy session lifecycle; WSGI versus ASGI; FastAPI request validation; pandas groupby; NumPy broadcasting; package publishing; debugging a traceback; generator-based streaming".split("; "),
    "Java": "JVM architecture; JRE versus JDK; class loading; object lifecycle; encapsulation; abstraction; inheritance; polymorphism; interface versus abstract class; method overloading; method overriding; checked versus unchecked exceptions; try-with-resources; generics and type erasure; collections framework; HashMap internals; ConcurrentHashMap; equals and hashCode; immutable objects; String pool; StringBuilder versus StringBuffer; garbage collection; heap versus stack; memory leaks; thread lifecycle; synchronization; volatile semantics; locks and atomics; executor services; CompletableFuture; streams and lambdas; functional interfaces; Optional usage; records; sealed classes; JDBC transactions; connection pooling; prepared statements; dependency injection; unit testing with JUnit; mocking boundaries; Maven dependency scopes; Gradle build lifecycle; Java serialization; reflection risks; annotations; REST service design; Spring bean scope; transaction propagation; cache consistency; profiling a JVM; diagnosing deadlocks".split("; "),
    "JavaScript": "var let and const; lexical scope; hoisting; temporal dead zone; closures; this binding; prototype chain; classes and inheritance; primitive versus reference values; equality and coercion; truthy and falsy values; array map filter and reduce; object destructuring; spread and rest syntax; modules and imports; promises; async and await; event loop; microtask queue; timers; error propagation; fetch cancellation; HTTP response handling; DOM querying; event delegation; bubbling and capturing; form validation; browser storage; cookies and security; JSON parsing; debounce and throttle; memory leaks; garbage collection; immutable state; shallow copying; iterators and generators; symbols; proxies; web workers; service workers; accessibility events; TypeScript narrowing; union and intersection types; generic functions; React state updates; effect cleanup; Next.js rendering; Node.js streams; Express middleware; input sanitization; unit testing asynchronous code".split("; "),
    "Web Development": "HTML semantic landmarks; accessible forms; CSS cascade; specificity and inheritance; Flexbox layout; CSS Grid; responsive breakpoints; mobile-first design; keyboard accessibility; screen-reader labels; browser rendering pipeline; JavaScript event loop; TypeScript type narrowing; React component boundaries; React state ownership; React effects and cleanup; Next.js server rendering; static generation; client-side navigation; Node.js event loop; Express middleware order; REST resource design; HTTP methods; HTTP status codes; cookies and sessions; OAuth authorization flow; CSRF protection; cross-site scripting; content security policy; CORS preflight; password hashing; rate limiting; input validation; SQL injection prevention; parameterized queries; relational schema design; database connection pools; pagination strategies; cache-control headers; CDN behavior; image optimization; code splitting; Core Web Vitals; browser performance profiling; web sockets; server-sent events; deployment rollback; environment configuration; Git branching strategy; CI pipeline quality gates; observability for web services; graceful API deprecation".split("; "),
    "SQL": "SELECT projection; filtering with WHERE; NULL semantics; INSERT and upsert; safe UPDATE; DELETE versus TRUNCATE; INNER JOIN; LEFT JOIN; self joins; many-to-many joins; correlated subqueries; common table expressions; window functions; aggregate functions; GROUP BY; HAVING; primary keys; foreign keys; unique constraints; check constraints; normalization to third normal form; denormalization trade-offs; clustered indexes; composite indexes; covering indexes; query execution plans; index selectivity; transaction boundaries; ACID properties; isolation levels; dirty reads; non-repeatable reads; phantom reads; deadlock handling; optimistic concurrency; pessimistic locking; stored procedures; views and materialized views; triggers; pagination with keysets; offset pagination costs; SQL injection defenses; parameterized statements; data types and precision; date and time zones; JSON columns; partitioning; replication lag; backup and restore; schema migration; query plan regression; analytical star schemas; data warehouse slowly changing dimensions".split("; "),
    "Cybersecurity": "CIA triad; authentication factors; authorization models; password hashing; symmetric encryption; public-key cryptography; digital signatures; TLS certificates; key rotation; SQL injection; cross-site scripting; CSRF; SSRF; insecure deserialization; command injection; path traversal; access control failures; secure session cookies; multi-factor authentication; least privilege; threat modeling; attack surface mapping; vulnerability assessment; penetration testing scope; OWASP Top 10; security headers; content security policy; network segmentation; firewall rules; VPN limitations; DNS security; phishing response; malware triage; endpoint detection; security logging; incident containment; evidence preservation; breach notification workflow; secrets management; dependency vulnerability scanning; software supply-chain security; container hardening; cloud IAM; encryption at rest; data retention; backup resilience; zero-trust architecture; denial-of-service mitigation; rate limiting; responsible disclosure; security testing in CI; privacy by design".split("; "),
    "Data Analytics": "spreadsheet formulas; lookup functions; pivot tables; data validation; Power Query; Power BI data model; DAX measures; dashboard audience design; chart selection; misleading visualizations; data cleaning; missing value treatment; duplicate detection; outlier analysis; data lineage; SQL aggregation; window functions for analytics; pandas indexing; pandas groupby; NumPy vectorization; descriptive statistics; sampling bias; confidence intervals; hypothesis testing; p-values; correlation versus causation; linear regression; classification metrics; time-series decomposition; cohort analysis; funnel conversion; retention analysis; A/B test design; statistical power; survey response bias; KPI definition; dimensional modeling; star schema; slowly changing dimensions; ETL versus ELT; data quality checks; reproducible notebooks; feature leakage; imbalanced classes; precision and recall; ROC versus PR curves; geospatial summaries; experiment guardrails; communicating uncertainty; executive data storytelling; dashboard performance".split("; "),
    "General Software Engineering": "software development lifecycle; requirements decomposition; agile delivery; Scrum ceremonies; Kanban flow; estimation uncertainty; Git branching; pull request review; merge conflict resolution; semantic versioning; code review etiquette; SOLID principles; cohesion and coupling; design patterns; dependency inversion; modular architecture; monolith versus microservices; API contracts; system design requirements; capacity estimation; caching strategies; database selection; distributed transactions; message delivery guarantees; idempotency; retry and backoff; circuit breakers; observability signals; structured logging; incident response; root-cause analysis; unit testing; integration testing; end-to-end testing; contract testing; test doubles; boundary-value analysis; property-based testing; static analysis; secure coding; threat modeling; performance profiling; algorithmic complexity; data structure selection; technical debt prioritization; refactoring safety; feature flags; deployment strategies; rollback planning; disaster recovery; accessibility in product engineering".split("; "),
    "Fresher": "self introduction; choice of degree; favorite programming language; variables and types; conditional statements; loops; functions; arrays and lists; strings; basic object-oriented programming; class and object; inheritance; exception handling; SQL SELECT; primary keys; HTML structure; CSS purpose; HTTP request; Git basics; debugging a simple error; writing a unit test; explaining a class project; describing personal contribution; learning a new tool; asking for help; handling a deadline; teamwork example; receiving feedback; solving a disagreement; prioritizing tasks; explaining a failed attempt; choosing a data structure; searching an array; sorting basics; recursion fundamentals; simple API integration; validating form input; database normalization basics; safe password storage; responsive design; code readability; naming variables; handling missing data; documenting code; finding a memory issue; estimating work; communicating blockers; planning a study week; explaining a technical decision; testing an edge case; career motivation; first-month learning plan".split("; ")
}
TOPICS["Technical Web Development"] = TOPICS["Web Development"]

LEVELS = ("Easy", "Medium", "Hard")
TYPES = ("theoretical", "practical", "scenario", "problem-solving")
CRITERIA = {
    "theoretical": ["Conceptual accuracy", "Clear explanation", "Relevant terminology"],
    "practical": ["Applicable example", "Sound implementation", "Expected outcome"],
    "scenario": ["Problem framing", "Reasoned decisions", "Trade-offs and outcome"],
    "problem-solving": ["Correctness", "Step-by-step reasoning", "Edge cases", "Complexity where applicable"],
}


def expanded_questions() -> dict[str, dict[str, list]]:
    from models import Question

    result = {}
    for category, topics in TOPICS.items():
        if len(topics) < 50:
            raise ValueError(f"{category} must define at least 50 question topics; found {len(topics)}")
        levels: dict[str, list] = {level: [] for level in LEVELS}
        for index, topic in enumerate(topics[:50]):
            difficulty = LEVELS[min(index // 17, 2)]
            kind = TYPES[index % len(TYPES)]
            if kind == "theoretical":
                text = f"Explain {topic} and identify the key principle an interviewer should hear in a {category} interview."
            elif kind == "practical":
                text = f"Give a concrete example of applying {topic} in a realistic {category} work or project context."
            elif kind == "scenario":
                text = f"A project team encounters a challenge involving {topic}. How would you assess the situation and decide what to do?"
            else:
                text = f"Describe a step-by-step approach to solve a problem involving {topic}; include assumptions and important edge cases."
            words = [word for word in topic.split() if len(word) > 3][:4]
            levels[difficulty].append(Question(
                question_id=f"{category.lower().replace(' ', '_')}_expanded_{index + 1:02d}",
                text=text,
                category=topic.title(),
                difficulty=difficulty,
                tags=[category.lower().replace(" ", "-"), kind, *words],
                question_type=kind,
                evaluation_criteria=CRITERIA[kind],
            ))
        result[category] = levels
    coding_problems = {
        "Python": [
            ("Given an integer list of length 1–100,000 and a target, return the two distinct indices whose values sum to the target. Assume exactly one solution; aim for O(n) time and explain space use.", "Easy"),
            ("Given a string of up to 100,000 characters containing only parentheses and brackets, return whether delimiters are balanced. Explain how your solution handles empty input and nesting.", "Easy"),
            ("Given a list of meeting intervals with 1 ≤ n ≤ 100,000 and start < end for each, merge every overlapping interval. State time and space complexity.", "Medium"),
            ("Implement an LRU cache with capacity 1–100,000 supporting get and put in O(1) average time. Explain your data structures and eviction behavior.", "Hard"),
            ("Given a sorted integer array of up to 1,000,000 values and a target, return the first and last matching index in O(log n); return [-1, -1] if absent.", "Hard"),
        ],
        "Java": [
            ("Given an int array of length 1–100,000 and a target, return two distinct indices with values summing to the target. Assume exactly one solution and target O(n) time.", "Easy"),
            ("Given a string of up to 100,000 brackets, use Java collections to determine whether every opening bracket is correctly closed and nested.", "Easy"),
            ("Merge up to 100,000 intervals represented by int pairs. Return a sorted list with no overlaps and explain ordering and complexity.", "Medium"),
            ("Design a thread-safe LRU cache for capacity 1–100,000 with O(1) average get/put. Describe synchronization and eviction trade-offs.", "Hard"),
            ("For a sorted int array of up to 1,000,000 elements, find the first and last target index in O(log n), or return [-1, -1]. Avoid integer overflow in midpoint calculation.", "Hard"),
        ],
        "JavaScript": [
            ("Given an array of 1–100,000 integers and a target, return two distinct indices whose values sum to it. Assume exactly one solution; target O(n) time.", "Easy"),
            ("Given a string of up to 100,000 bracket characters, write a function that returns whether it is balanced, including correct nesting and empty input.", "Easy"),
            ("Merge up to 100,000 numeric intervals, each with start < end, into a sorted array without overlapping ranges. State complexity.", "Medium"),
            ("Implement a bounded LRU cache with O(1) average get/put for capacity 1–100,000. Explain Map ordering, updates and eviction.", "Hard"),
            ("Given a sorted array of up to 1,000,000 numbers, return the first and last index of a target in O(log n), or [-1, -1]. Handle duplicates.", "Hard"),
        ],
        "SQL": [
            ("Given Employees(employee_id, department_id, salary), write a query returning the highest-paid employee in each department, including ties. State how NULL salaries are handled.", "Medium"),
            ("Given Orders(order_id, customer_id, order_date, amount), write a query for each customer's latest order using deterministic tie-breaking on order_id.", "Medium"),
            ("Given Events(user_id, event_time), write a query that reports daily active users for the last 30 days. Clarify date boundaries and duplicate events.", "Medium"),
            ("Given Transactions(account_id, posted_at, amount), write a window-function query returning each row and the running account balance ordered by timestamp and transaction ID.", "Hard"),
            ("Given Products(product_id, category_id, price), return the three most expensive products per category using a window function, including deterministic tie handling.", "Hard"),
        ],
        "Data Analytics": [
            ("Given 100,000 timestamped events with user_id and event_name, compute daily unique active users. Describe null handling and a scalable implementation.", "Medium"),
            ("Given experiment assignments and conversions, calculate conversion rates and a 95% confidence interval. State assumptions and guard against sample-ratio mismatch.", "Hard"),
            ("Given a CSV of up to 1,000,000 sales rows with missing dates and amounts, define a reproducible cleaning pipeline and report data-quality checks.", "Medium"),
        ],
        "Web Development": [
            ("Implement a debounced search for 10,000 records with keyboard access and cancellable requests. Prevent stale responses from replacing newer results.", "Medium"),
            ("Design a paginated API for a table with up to 10 million rows. Specify stable ordering, cursor fields, validation and query-index requirements.", "Hard"),
        ],
        "Technical Web Development": [
            ("Implement a debounced, keyboard-accessible search for 10,000 records with cancellable requests. Explain how to prevent stale results and test the behavior.", "Medium"),
            ("Design a cursor-paginated REST endpoint over 10 million records. Specify stable sort keys, authorization, validation, indexes and latency trade-offs.", "Hard"),
        ],
        "General Software Engineering": [
            ("Design an idempotent POST workflow for a payment-like operation that may be retried after a client timeout. Specify key validation, persistence and concurrency handling.", "Hard"),
            ("Given a queue consumer that may receive the same message more than once, propose an implementation that avoids duplicate side effects and explain its failure boundaries.", "Hard"),
        ],
    }
    for category, problems in coding_problems.items():
        for index, (text, difficulty) in enumerate(problems, start=1):
            result[category][difficulty].append(Question(
                question_id=f"{category.lower().replace(' ', '_')}_coding_{index:02d}",
                text=text,
                category="Coding and problem solving",
                difficulty=difficulty,
                tags=["coding", "problem-solving", category.lower().replace(" ", "-")],
                question_type="problem-solving",
                evaluation_criteria=["Correctness", "Constraint compliance", "Edge cases", "Complexity analysis", "Clear reasoning"],
            ))
    return result
