"""
Demo seed data — runs once at startup if tables are empty.
Mirrors the Node.js in-memory demo data.
"""

import uuid
from datetime import datetime
from extensions import db, bcrypt


def seed_demo_data():
    """Insert demo users, subjects, questions and one sample paper if DB is empty."""
    from models import User, Subject, Question, Paper

    if User.query.count() > 0:
        return  # already seeded

    print("🌱 Seeding demo data...")

    # ── Users ──────────────────────────────────────────────────────────────
    admin = User(
        id="admin-001", name="Dr. Admin",
        email="admin@university.edu", role="admin",
        department="Computer Science", designation="Professor & HOD",
    )
    admin.set_password("password")

    faculty = User(
        id="faculty-001", name="Prof. Faculty",
        email="faculty@university.edu", role="faculty",
        department="Computer Science", designation="Assistant Professor",
    )
    faculty.set_password("password")

    faculty2 = User(
        id="faculty-002", name="Dr. Sarah Johnson",
        email="sarah@university.edu", role="faculty",
        department="Mathematics", designation="Associate Professor",
    )
    faculty2.set_password("password")

    db.session.add_all([admin, faculty, faculty2])
    db.session.flush()

    # ── Subjects ───────────────────────────────────────────────────────────
    sub_dsa = Subject(
        id="sub-001", name="Data Structures and Algorithms", code="CS301",
        department="Computer Science", semester=3, credits=4,
        description="Fundamental data structures and algorithm design techniques",
    )
    sub_dsa.units = [
        {"unitNumber": 1, "title": "Arrays and Linked Lists",
         "topics": ["Arrays", "Linked Lists", "Stacks", "Queues"], "hours": 12},
        {"unitNumber": 2, "title": "Trees and Graphs",
         "topics": ["Binary Trees", "BST", "AVL Trees", "Graph Traversal"], "hours": 14},
        {"unitNumber": 3, "title": "Sorting and Searching",
         "topics": ["Bubble Sort", "Merge Sort", "Quick Sort", "Binary Search"], "hours": 10},
        {"unitNumber": 4, "title": "Dynamic Programming",
         "topics": ["Memoization", "Tabulation", "Knapsack", "LCS"], "hours": 12},
        {"unitNumber": 5, "title": "Advanced Topics",
         "topics": ["Hashing", "Heaps", "Tries", "Segment Trees"], "hours": 12},
    ]

    sub_dbms = Subject(
        id="sub-002", name="Database Management Systems", code="CS302",
        department="Computer Science", semester=3, credits=3,
        description="Concepts of database design, SQL, and transaction management",
    )
    sub_dbms.units = [
        {"unitNumber": 1, "title": "Introduction to DBMS",
         "topics": ["ER Model", "Relational Model", "Schema", "Keys"], "hours": 10},
        {"unitNumber": 2, "title": "SQL and Queries",
         "topics": ["DDL", "DML", "Joins", "Subqueries", "Aggregation"], "hours": 12},
        {"unitNumber": 3, "title": "Normalization",
         "topics": ["1NF", "2NF", "3NF", "BCNF", "Functional Dependencies"], "hours": 10},
        {"unitNumber": 4, "title": "Transactions and Concurrency",
         "topics": ["ACID Properties", "Locking", "Deadlock", "Recovery"], "hours": 10},
        {"unitNumber": 5, "title": "Advanced DBMS",
         "topics": ["Indexing", "Query Optimization", "NoSQL", "Data Warehousing"], "hours": 10},
    ]

    sub_os = Subject(
        id="sub-003", name="Operating Systems", code="CS303",
        department="Computer Science", semester=4, credits=4,
        description="Concepts of process management, memory, file systems",
    )
    sub_os.units = [
        {"unitNumber": 1, "title": "Introduction & Process Management",
         "topics": ["OS Structure", "Process Concepts", "PCB", "Context Switching"], "hours": 10},
        {"unitNumber": 2, "title": "CPU Scheduling",
         "topics": ["FCFS", "SJF", "Round Robin", "Priority Scheduling"], "hours": 10},
        {"unitNumber": 3, "title": "Memory Management",
         "topics": ["Paging", "Segmentation", "Virtual Memory", "Page Replacement"], "hours": 12},
        {"unitNumber": 4, "title": "Synchronization & Deadlock",
         "topics": ["Mutex", "Semaphores", "Monitors", "Banker's Algorithm"], "hours": 10},
        {"unitNumber": 5, "title": "File Systems & I/O",
         "topics": ["File Allocation", "Directory Structure", "Disk Scheduling", "RAID"], "hours": 10},
    ]

    db.session.add_all([sub_dsa, sub_dbms, sub_os])
    db.session.flush()

    # ── Questions ──────────────────────────────────────────────────────────
    def q(id_, sub_id, code, unit, topic, text, qtype, diff, blooms, marks,
          options=None, answer="", explanation="", tags=None, ai=False):
        obj = Question(
            id=id_, subject_id=sub_id, subject_code=code, unit=unit, topic=topic,
            question_text=text, question_type=qtype, difficulty=diff,
            blooms_level=blooms, marks=marks, answer=answer,
            explanation=explanation, is_ai_generated=ai,
        )
        obj.options = options or []
        obj.tags = tags or []
        return obj

    qs = [
        q("q-001","sub-001","CS301",1,"Arrays",
          "What is the time complexity of accessing an element in an array by index?",
          "MCQ","EASY","REMEMBER",1,
          [{"label":"A","text":"O(1)","isCorrect":True},
           {"label":"B","text":"O(n)","isCorrect":False},
           {"label":"C","text":"O(log n)","isCorrect":False},
           {"label":"D","text":"O(n²)","isCorrect":False}],
          "A","Array access by index is O(1) as it uses direct memory address calculation.",
          ["arrays","complexity"]),

        q("q-002","sub-001","CS301",1,"Linked Lists",
          "Explain the difference between singly linked list and doubly linked list with examples.",
          "SHORT_ANSWER","MEDIUM","UNDERSTAND",5,
          answer="Singly linked list has each node pointing to the next node only (one direction traversal). "
                 "Doubly linked list has each node pointing to both next and previous nodes (bidirectional traversal). "
                 "Example: 1->2->3 (singly) vs 1<->2<->3 (doubly).",
          tags=["linked-list","data-structures"]),

        q("q-003","sub-001","CS301",2,"Binary Trees",
          "Write an algorithm to perform inorder traversal of a binary tree and analyse its time and space complexity.",
          "LONG_ANSWER","HARD","ANALYZE",10,
          answer="Inorder traversal visits Left, Root, Right recursively. "
                 "inorder(node): if node: inorder(node.left); visit(node); inorder(node.right). "
                 "Time: O(n), Space: O(h) where h is tree height.",
          tags=["trees","traversal","recursion"]),

        q("q-004","sub-001","CS301",3,"Sorting",
          "Which sorting algorithm has the best average-case time complexity?",
          "MCQ","MEDIUM","UNDERSTAND",2,
          [{"label":"A","text":"Bubble Sort - O(n²)","isCorrect":False},
           {"label":"B","text":"Merge Sort - O(n log n)","isCorrect":True},
           {"label":"C","text":"Insertion Sort - O(n²)","isCorrect":False},
           {"label":"D","text":"Selection Sort - O(n²)","isCorrect":False}],
          "B","Merge Sort has O(n log n) in all cases.",
          ["sorting","complexity"]),

        q("q-005","sub-001","CS301",4,"Dynamic Programming",
          "Solve the 0/1 Knapsack problem using DP for: weights=[2,3,4,5], values=[3,4,5,6], capacity=5.",
          "NUMERICAL","HARD","APPLY",10,
          answer="Maximum value = 7 (items w=2,v=3 and w=3,v=4). DP table shows optimal substructure.",
          tags=["dp","knapsack"]),

        q("q-006","sub-001","CS301",1,"Stacks",
          "What is a stack data structure?",
          "MCQ","EASY","REMEMBER",1,
          [{"label":"A","text":"FIFO structure","isCorrect":False},
           {"label":"B","text":"LIFO structure","isCorrect":True},
           {"label":"C","text":"Random access structure","isCorrect":False},
           {"label":"D","text":"Priority based structure","isCorrect":False}],
          "B","Stack follows Last In First Out (LIFO) principle.",
          ["stack"]),

        q("q-007","sub-002","CS302",1,"ER Model",
          "Define entity, attribute, and relationship in the context of ER diagrams.",
          "SHORT_ANSWER","EASY","REMEMBER",3,
          answer="Entity: A real-world object (e.g., Student). Attribute: Property of an entity (e.g., StudentID). "
                 "Relationship: Association between entities (e.g., Student ENROLLS IN Course).",
          tags=["er-model","dbms-basics"]),

        q("q-008","sub-002","CS302",2,"SQL",
          "Write a SQL query to find the second highest salary from the Employee table.",
          "SHORT_ANSWER","MEDIUM","APPLY",5,
          answer="SELECT MAX(salary) FROM Employee WHERE salary < (SELECT MAX(salary) FROM Employee); "
                 "OR SELECT salary FROM Employee ORDER BY salary DESC LIMIT 1 OFFSET 1;",
          tags=["sql","subqueries"]),

        q("q-009","sub-002","CS302",3,"3NF",
          "A relation R(A,B,C,D) has FDs A→B, B→C, C→D. Is this in 3NF? If not, decompose it.",
          "NUMERICAL","HARD","ANALYZE",10,
          answer="Not in 3NF due to transitive dependencies. Decompose: R1(A,B), R2(B,C), R3(C,D). Each relation is now in 3NF.",
          tags=["normalization","3nf"]),

        q("q-010","sub-003","CS303",2,"CPU Scheduling",
          "Given P1(arrival=0,burst=8), P2(arrival=1,burst=4), P3(arrival=2,burst=9), P4(arrival=3,burst=5), "
          "calculate average waiting time using SJF (non-preemptive).",
          "NUMERICAL","HARD","APPLY",10,
          answer="Order: P1(0-8), P2(8-12), P4(12-17), P3(17-26). "
                 "Waiting: P1=0, P2=7, P3=15, P4=9. Average = 7.75 ms",
          tags=["scheduling","sjf"]),

        q("q-011","sub-003","CS303",4,"Deadlock",
          "Explain the four necessary conditions for deadlock to occur.",
          "SHORT_ANSWER","MEDIUM","UNDERSTAND",4,
          answer="1. Mutual Exclusion. 2. Hold and Wait. 3. No Preemption. 4. Circular Wait.",
          tags=["deadlock","conditions"]),

        q("q-012","sub-003","CS303",3,"Paging",
          "What is the purpose of a Translation Lookaside Buffer (TLB) in paging?",
          "MCQ","MEDIUM","UNDERSTAND",2,
          [{"label":"A","text":"To store page tables permanently","isCorrect":False},
           {"label":"B","text":"To cache recent page table entries for faster access","isCorrect":True},
           {"label":"C","text":"To replace pages in memory","isCorrect":False},
           {"label":"D","text":"To handle page faults","isCorrect":False}],
          "B","TLB is a hardware cache for virtual-to-physical address translations.",
          ["paging","tlb","memory"]),

        q("q-013","sub-001","CS301",2,"Graph Traversal",
          "Describe a real-world application of BFS and explain how the algorithm works step by step.",
          "LONG_ANSWER","MEDIUM","EVALUATE",8,
          answer="Real-world: Social network friend suggestions. "
                 "BFS: Start at source, mark visited, enqueue. Dequeue, explore unvisited neighbours, enqueue them. Repeat.",
          tags=["graph","bfs","applications"]),

        q("q-014","sub-002","CS302",4,"ACID Properties",
          "A bank transfer of $500 from Account A to B fails midway. "
          "Which ACID property ensures the database remains consistent?",
          "CASE_STUDY","MEDIUM","APPLY",6,
          answer="Atomicity ensures either both debit and credit complete or neither does. "
                 "The transaction is rolled back if it fails midway.",
          tags=["acid","transactions","atomicity"]),

        q("q-015","sub-001","CS301",5,"Hashing",
          "What is a hash collision and what are the methods to handle it?",
          "SHORT_ANSWER","MEDIUM","UNDERSTAND",5,
          answer="Collision occurs when two keys map to the same bucket. "
                 "Methods: 1. Chaining, 2. Open Addressing (linear probing, quadratic probing, double hashing).",
          tags=["hashing","collision"]),
    ]

    db.session.add_all(qs)
    db.session.flush()

    # ── Sample Paper ───────────────────────────────────────────────────────
    paper = Paper(
        id="paper-001",
        title="CS301 - Mid Term Examination",
        subject_id="sub-001", subject_code="CS301",
        exam_type="MID_TERM", duration=90,
        total_marks=50, passing_marks=20,
        semester=3, year=2024, status="APPROVED",
    )
    paper.instructions = [
        "All questions are compulsory",
        "Write legibly",
        "Mobile phones not allowed",
    ]
    paper.sections = [
        {
            "sectionName": "Section A - Objective",
            "description": "Multiple Choice Questions",
            "totalMarks": 4,
            "questions": [
                {"question": "q-001", "questionNumber": 1, "marks": 1, "isCompulsory": True},
                {"question": "q-004", "questionNumber": 2, "marks": 2, "isCompulsory": True},
                {"question": "q-006", "questionNumber": 3, "marks": 1, "isCompulsory": True},
            ],
        },
        {
            "sectionName": "Section B - Short Answer",
            "description": "Answer in 50-100 words",
            "totalMarks": 10,
            "questions": [
                {"question": "q-002", "questionNumber": 4, "marks": 5, "isCompulsory": True},
                {"question": "q-015", "questionNumber": 5, "marks": 5, "isCompulsory": True},
            ],
        },
        {
            "sectionName": "Section C - Long Answer",
            "description": "Answer in detail",
            "totalMarks": 10,
            "questions": [
                {"question": "q-003", "questionNumber": 6, "marks": 10, "isCompulsory": True},
            ],
        },
    ]
    paper.marks_distribution = {
        "easy":   {"count": 2, "marks": 2},
        "medium": {"count": 2, "marks": 7},
        "hard":   {"count": 1, "marks": 10},
    }
    paper.blooms_distribution = {
        "REMEMBER": 2, "UNDERSTAND": 1, "APPLY": 0,
        "ANALYZE": 1, "EVALUATE": 0, "CREATE": 0,
    }
    db.session.add(paper)

    db.session.commit()
    print("✅ Demo data seeded: 3 users, 3 subjects, 15 questions, 1 paper.")
