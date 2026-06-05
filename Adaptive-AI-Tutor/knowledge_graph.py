from __future__ import annotations

from collections import defaultdict, deque

from utils import extract_answer_keywords, normalize_question, normalize_text, question_signature


def _node_key(question):
    normalized = normalize_question(question)
    parts = [normalized.get("subject", "General"), normalized.get("topic", "General"), normalized.get("subtopic", "")]
    return "::".join(normalize_text(part) for part in parts if normalize_text(part))


def _normalized_tokens(values):
    tokens = set()
    for value in values or []:
        token = normalize_text(value)
        if token:
            tokens.add(token)
    return tokens


def build_topic_graph(questions):
    nodes = {}
    edges = defaultdict(set)
    reverse_edges = defaultdict(set)
    topic_lookup = defaultdict(set)
    tag_lookup = defaultdict(set)

    normalized_questions = [normalize_question(question) for question in questions if isinstance(question, dict)]

    for question in normalized_questions:
        node_key = _node_key(question)
        nodes[node_key] = {
            "key": node_key,
            "signature": question_signature(question),
            "subject": question.get("subject", "General"),
            "topic": question.get("topic", "General"),
            "subtopic": question.get("subtopic", ""),
            "difficulty": question.get("difficulty", "easy"),
            "question_id": question.get("id"),
            "question": question.get("question", ""),
            "prerequisites": list(question.get("prerequisites", [])),
            "tags": list(question.get("tags", [])),
            "answer_keywords": extract_answer_keywords(question),
        }

        topic_lookup[normalize_text(question.get("topic", ""))].add(node_key)
        subtopic = normalize_text(question.get("subtopic", ""))
        if subtopic:
            topic_lookup[subtopic].add(node_key)
        for tag in question.get("tags", []):
            tag_lookup[normalize_text(tag)].add(node_key)

    for question in normalized_questions:
        node_key = _node_key(question)
        prerequisite_tokens = _normalized_tokens(question.get("prerequisites", []))
        prerequisite_tokens.update(_normalized_tokens(question.get("tags", [])))

        for token in prerequisite_tokens:
            linked_nodes = set()
            linked_nodes.update(topic_lookup.get(token, set()))
            linked_nodes.update(tag_lookup.get(token, set()))
            for linked_node in linked_nodes:
                if linked_node == node_key:
                    continue
                edges[linked_node].add(node_key)
                reverse_edges[node_key].add(linked_node)

    return {
        "nodes": nodes,
        "edges": {key: sorted(value) for key, value in edges.items()},
        "reverse_edges": {key: sorted(value) for key, value in reverse_edges.items()},
        "topic_lookup": {key: sorted(value) for key, value in topic_lookup.items()},
        "tag_lookup": {key: sorted(value) for key, value in tag_lookup.items()},
    }


def prerequisite_chain(graph, topic_key):
    reverse_edges = graph.get("reverse_edges", {}) if graph else {}
    visited = set()
    order = []
    queue = deque(reverse_edges.get(topic_key, []))

    while queue:
        current = queue.popleft()
        if current in visited:
            continue
        visited.add(current)
        order.append(current)
        for parent in reverse_edges.get(current, []):
            if parent not in visited:
                queue.append(parent)

    return order


def relationship_score(candidate_question, reference_question, graph=None):
    if not reference_question:
        return 0

    candidate_key = _node_key(candidate_question)
    reference_key = _node_key(reference_question)
    if candidate_key == reference_key:
        return 20

    score = 0
    if graph:
        edges = graph.get("edges", {})
        reverse_edges = graph.get("reverse_edges", {})
        if candidate_key in reverse_edges.get(reference_key, []):
            score += 18
        if candidate_key in edges.get(reference_key, []):
            score += 14

    candidate_topic = normalize_text(candidate_question.get("topic", ""))
    reference_topic = normalize_text(reference_question.get("topic", ""))
    if candidate_topic and candidate_topic == reference_topic:
        score += 12

    candidate_subtopic = normalize_text(candidate_question.get("subtopic", ""))
    reference_subtopic = normalize_text(reference_question.get("subtopic", ""))
    if candidate_subtopic and candidate_subtopic == reference_subtopic:
        score += 10

    candidate_tags = _normalized_tokens(candidate_question.get("tags", []))
    reference_tags = _normalized_tokens(reference_question.get("tags", []))
    if candidate_tags.intersection(reference_tags):
        score += 8

    return score


def resolve_learning_path(questions, graph=None, subject=None):
    normalized_questions = [normalize_question(question) for question in questions if isinstance(question, dict)]
    if subject:
        normalized_questions = [
            question
            for question in normalized_questions
            if normalize_text(question.get("subject", "")) == normalize_text(subject)
        ]

    if not normalized_questions:
        return []

    graph = graph or build_topic_graph(normalized_questions)
    scored_nodes = []
    for question in normalized_questions:
        node_key = _node_key(question)
        prereq_count = len(graph.get("reverse_edges", {}).get(node_key, []))
        outgoing_count = len(graph.get("edges", {}).get(node_key, []))
        difficulty_bonus = {"easy": 1, "medium": 2, "hard": 3}.get(question.get("difficulty", "easy"), 1)
        score = (outgoing_count * 2) + prereq_count + difficulty_bonus
        scored_nodes.append((score, node_key, question))

    scored_nodes.sort(key=lambda item: (item[0], item[2].get("topic", ""), item[2].get("subtopic", "")))
    return [item[2] for item in scored_nodes]


def summarize_graph(graph):
    if not graph:
        return {"nodes": 0, "edges": 0, "topics": []}

    nodes = graph.get("nodes", {})
    edges = graph.get("edges", {})
    topics = sorted({f"{node['subject']}::{node['topic']}" for node in nodes.values()})
    return {
        "nodes": len(nodes),
        "edges": sum(len(value) for value in edges.values()),
        "topics": topics,
    }