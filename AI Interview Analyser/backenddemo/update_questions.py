#!/usr/bin/env python3
"""Update questions.json with 10+ questions per level"""
import json

def get_additional_questions():
    return {
        "software_engineer": {
            "python": {
                "beginner": [
                    {"type": "descriptive", "question": "What are the basic data types in Python?", "topic": "basics", "hints": ["int", "str", "float", "bool", "list"]},
                    {"type": "descriptive", "question": "How do you create and use lists in Python?", "topic": "data_structures", "hints": ["append", "index", "slice", "iteration"]},
                    {"type": "descriptive", "question": "What is string concatenation and how do you do it?", "topic": "strings", "hints": ["+ operator", "join()", "f-strings"]},
                    {"type": "descriptive", "question": "Explain the concept of indentation in Python.", "topic": "basics", "hints": ["block structure", "readability", "syntax requirement"]},
                    {"type": "descriptive", "question": "What is a dictionary and when do you use it?", "topic": "data_structures", "hints": ["key-value", "hash map", "lookup"]},
                    {"type": "descriptive", "question": "How do you handle exceptions in Python?", "topic": "error_handling", "hints": ["try", "except", "finally", "raise"]},
                ],
                "intermediate": [
                    {"type": "descriptive", "question": "What is a lambda function and when should you use it?", "topic": "functions", "hints": ["anonymous", "one-liner", "functional programming"]},
                    {"type": "descriptive", "question": "Explain list comprehensions and their advantages.", "topic": "advanced_functions", "hints": ["syntax", "readability", "performance"]},
                    {"type": "descriptive", "question": "What is a generator and how is it different from a list?", "topic": "advanced_functions", "hints": ["lazy evaluation", "memory efficient", "yield"]},
                    {"type": "descriptive", "question": "What are static methods and class methods in Python?", "topic": "oop", "hints": ["@staticmethod", "@classmethod", "decorator"]},
                    {"type": "descriptive", "question": "Explain duck typing in Python.", "topic": "oop", "hints": ["dynamic typing", "polymorphism", "interface"]},
                    {"type": "descriptive", "question": "What is property in Python and why use it?", "topic": "oop", "hints": ["getter", "setter", "encapsulation"]},
                ],
                "advanced": [
                    {"type": "descriptive", "question": "Design a caching mechanism with TTL support.", "topic": "system_design", "hints": ["expiration", "thread-safe", "LRU"]},
                    {"type": "descriptive", "question": "Explain context managers and write a custom one.", "topic": "advanced_oop", "hints": ["__enter__", "__exit__", "with statement"]},
                    {"type": "descriptive", "question": "How would you optimize a function with memoization?", "topic": "optimization", "hints": ["recursion", "caching", "decorator"]},
                    {"type": "descriptive", "question": "Explain monkey patching and its risks.", "topic": "advanced_oop", "hints": ["runtime modification", "side effects", "testing"]},
                    {"type": "descriptive", "question": "Design a thread-safe queue for multi-threaded processing.", "topic": "concurrency", "hints": ["locks", "condition variables", "producer-consumer"]},
                    {"type": "descriptive", "question": "Explain memory management in Python.", "topic": "internals", "hints": ["reference counting", "garbage collection", "heap"]},
                ]
            },
            "javascript": {
                "beginner": [
                    {"type": "descriptive", "question": "What are primitive data types in JavaScript?", "topic": "basics", "hints": ["string", "number", "boolean", "null", "undefined"]},
                    {"type": "descriptive", "question": "Explain the difference between == and ===.", "topic": "operators", "hints": ["type coercion", "strict equality"]},
                    {"type": "descriptive", "question": "What is the DOM and how do you manipulate it?", "topic": "dom", "hints": ["document.getElementById", "querySelector", "innerHTML"]},
                    {"type": "descriptive", "question": "How do you create and call functions in JavaScript?", "topic": "functions", "hints": ["function declaration", "function expression", "arrow function"]},
                    {"type": "descriptive", "question": "What are objects and how do they work?", "topic": "objects", "hints": ["key-value pairs", "properties", "methods"]},
                    {"type": "descriptive", "question": "Explain array methods like map, filter, and reduce.", "topic": "arrays", "hints": ["higher-order functions", "immutability"]},
                ],
                "intermediate": [
                    {"type": "descriptive", "question": "What is a callback function and how is it used?", "topic": "async", "hints": ["async operations", "event handling"]},
                    {"type": "descriptive", "question": "Explain Promises and their states.", "topic": "async", "hints": ["pending", "resolved", "rejected"]},
                    {"type": "descriptive", "question": "What is prototypal inheritance in JavaScript?", "topic": "oop", "hints": ["prototype chain", "constructor", "Object.create"]},
                    {"type": "descriptive", "question": "How does the event loop work in JavaScript?", "topic": "concurrency", "hints": ["call stack", "task queue", "micro-tasks"]},
                    {"type": "descriptive", "question": "What is forEach and when do you use it?", "topic": "arrays", "hints": ["iteration", "side effects", "no return"]},
                    {"type": "descriptive", "question": "Explain destructuring in JavaScript.", "topic": "modern_js", "hints": ["arrays", "objects", "parameters"]},
                ],
                "advanced": [
                    {"type": "descriptive", "question": "Design a state management system like Redux.", "topic": "architecture", "hints": ["single source of truth", "actions", "reducers"]},
                    {"type": "descriptive", "question": "Explain garbage collection.", "topic": "internals", "hints": ["mark and sweep", "weak references"]},
                    {"type": "descriptive", "question": "How to implement a custom event emitter?", "topic": "design_patterns", "hints": ["observer pattern", "subscribe", "emit"]},
                    {"type": "descriptive", "question": "Explain Web Workers and their use cases.", "topic": "concurrency", "hints": ["multi-threading", "background tasks"]},
                    {"type": "descriptive", "question": "Design a caching layer for API responses.", "topic": "performance", "hints": ["expiration", "invalidation", "storage"]},
                    {"type": "descriptive", "question": "Explain TypeScript and its advantages.", "topic": "modern_js", "hints": ["type safety", "compilation", "tooling"]},
                ]
            },
            "java": {
                "beginner": [
                    {"type": "descriptive", "question": "What are primitive types in Java?", "topic": "basics", "hints": ["int", "double", "boolean", "char"]},
                    {"type": "descriptive", "question": "How do you create an array?", "topic": "arrays", "hints": ["new", "index", "length"]},
                    {"type": "descriptive", "question": "Explain access modifiers.", "topic": "oop", "hints": ["visibility", "encapsulation", "scope"]},
                    {"type": "descriptive", "question": "What are interfaces and abstract classes?", "topic": "oop", "hints": ["contract", "inheritance", "implementation"]},
                    {"type": "descriptive", "question": "How does garbage collector work in Java?", "topic": "memory", "hints": ["unreferenced objects", "automatic", "GC roots"]},
                    {"type": "descriptive", "question": "Explain packages in Java.", "topic": "organization", "hints": ["namespacing", "import", "structure"]},
                ],
                "intermediate": [
                    {"type": "descriptive", "question": "What are generics and why use them?", "topic": "advanced_types", "hints": ["type-safe", "List<T>", "compile-time checking"]},
                    {"type": "descriptive", "question": "Explain Collections framework in Java.", "topic": "collections", "hints": ["List", "Set", "Map", "interface"]},
                    {"type": "descriptive", "question": "What is multithreading?", "topic": "concurrency", "hints": ["Thread", "Runnable", "synchronization"]},
                    {"type": "descriptive", "question": "Explain exception handling.", "topic": "error_handling", "hints": ["throws", "custom exceptions", "stack trace"]},
                    {"type": "descriptive", "question": "What are annotations?", "topic": "advanced_features", "hints": ["metadata", "@Override", "custom annotations"]},
                    {"type": "descriptive", "question": "Explain Stream API.", "topic": "modern_java", "hints": ["functional", "filter", "map", "lambda"]},
                ],
                "advanced": [
                    {"type": "descriptive", "question": "Design a thread-safe singleton pattern.", "topic": "design_patterns", "hints": ["synchronization", "eager", "lazy loading"]},
                    {"type": "descriptive", "question": "Explain reflection.", "topic": "advanced_features", "hints": ["runtime inspection", "method invocation", "security"]},
                    {"type": "descriptive", "question": "How to implement a custom ClassLoader?", "topic": "internals", "hints": ["dynamic loading", "security", "parent-child relationship"]},
                    {"type": "descriptive", "question": "Explain dependency injection patterns.", "topic": "design_patterns", "hints": ["IoC", "constructor injection", "setter injection"]},
                    {"type": "descriptive", "question": "Design a distributed system with Java.", "topic": "system_design", "hints": ["messaging", "load balancing", "fault tolerance"]},
                    {"type": "descriptive", "question": "Explain JVM memory and GC algorithms.", "topic": "performance", "hints": ["heap", "stack", "G1GC", "CMS"]},
                ]
            }
        }
    }

# Read existing
with open('data/questions.json') as f:
    data = json.load(f)

# Merge
for role in get_additional_questions():
    if role not in data:
        data[role] = {}
    for language in get_additional_questions()[role]:
        if language not in data[role]:
            data[role][language] = {}
        for level in get_additional_questions()[role][language]:
            if level not in data[role][language]:
                data[role][language][level] = []
            data[role][language][level].extend(get_additional_questions()[role][language][level])

# Write
with open('data/questions.json', 'w') as f:
    json.dump(data, f, indent=2)

print("Updated questions.json successfully!")
