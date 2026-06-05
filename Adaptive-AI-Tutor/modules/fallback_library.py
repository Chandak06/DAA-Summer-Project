FALLBACK_EXPLANATIONS = {
    "Array": """
An Array is a linear data structure that stores multiple elements of the same type in contiguous memory locations.
Elements are accessed using an index. Arrays allow fast access to elements but have a fixed size.
Example: A list of student marks stored in order.
""",
    "Stack": """
A Stack is a linear data structure that follows the Last In First Out (LIFO) principle.
The last element added is the first element removed.
Common operations include Push and Pop.
Example: A stack of plates.
""",
    "Queue": """
A Queue is a linear data structure that follows the First In First Out (FIFO) principle.
The first element added is the first element removed.
Common operations include Enqueue and Dequeue.
Example: People waiting in a ticket line.
""",
    "Linked List": """
A Linked List is a linear data structure where elements are stored in nodes.
Each node contains data and a reference to the next node.
Linked Lists allow dynamic memory allocation.
Example: Train compartments connected together.
""",
    "Variables": """
A variable is a named reference to a value stored in memory.
It helps a program keep and reuse data.
Example: age = 19 stores a student age.
""",
    "Functions": """
A function is a reusable block of code that performs a task.
It can take input and return output.
Example: a calculator function that adds two numbers.
""",
    "Processes": """
A process is a program that is currently executing.
The operating system manages its memory and CPU time.
Example: a browser tab running independently.
""",
    "Normalization": """
Normalization organizes database tables to reduce redundancy and improve consistency.
It breaks data into smaller related tables.
Example: separating student and department data.
""",
    "Keys": """
Database keys identify records and create relationships between tables.
They help maintain uniqueness and link data safely.
Example: a student ID that uniquely identifies one student.
""",
}

FALLBACK_EXAMPLES = {
    "Array": "A classroom attendance register.",
    "Stack": "A stack of plates in a cafeteria.",
    "Queue": "People standing in a ticket line.",
    "Linked List": "Train compartments connected together.",
    "Variables": "A label on a storage box.",
    "Functions": "A vending machine that gives an item after input.",
    "Processes": "A person actively performing a task.",
    "Normalization": "Organizing books into labeled shelves.",
}


def get_fallback_explanation(topic):
    normalized_topic = str(topic or "").strip()
    if normalized_topic in FALLBACK_EXPLANATIONS:
        return FALLBACK_EXPLANATIONS[normalized_topic].strip()

    for key, value in FALLBACK_EXPLANATIONS.items():
        if key.lower() in normalized_topic.lower():
            return value.strip()

    return "Explanation not available."


def get_fallback_example(topic):
    normalized_topic = str(topic or "").strip()
    if normalized_topic in FALLBACK_EXAMPLES:
        return FALLBACK_EXAMPLES[normalized_topic]

    for key, value in FALLBACK_EXAMPLES.items():
        if key.lower() in normalized_topic.lower():
            return value

    return "Example not available."