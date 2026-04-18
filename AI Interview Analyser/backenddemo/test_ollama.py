#!/usr/bin/env python
"""Test Ollama question generation"""

from services.question_generator import generate_question

print('[TEST] Testing question generation...')
result = generate_question('frontend_developer', 'javascript', 'beginner')
if 'error' in result:
    print('[ERROR]', result['error'])
else:
    print('[SUCCESS] Generated question:')
    print(result.get('question', 'NO QUESTION TEXT')[:500])
    print()
    print('Hints:', result.get('hints', []))
