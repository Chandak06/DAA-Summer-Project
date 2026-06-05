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
}

FALLBACK_EXAMPLES = {
    "Array": "A classroom attendance register.",
    "Stack": "A stack of plates in a cafeteria.",
    "Queue": "People standing in a ticket line.",
    "Linked List": "Train compartments connected together.",
}