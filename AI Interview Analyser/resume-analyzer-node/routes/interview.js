const express = require('express');
const InterviewSession = require('../models/InterviewSession');
const { OpenAI } = require('openai');
const natural = require('natural');

const router = express.Router();
const openai = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });

const questionsByLanguage = {
  JavaScript: [
    'Explain closures in JavaScript and provide an example use case.',
    'What are the differences between var, let, and const?',
    'How do promises work and what is async/await?',
    'Describe event delegation and why it is useful.',
    'How would you optimize a slow-loading webpage?',
    'Explain the difference between null and undefined.',
    'What is hoisting in JavaScript?',
    'How do you handle errors in asynchronous code?',
    'Describe the prototype chain and inheritance in JavaScript.',
    'What are arrow functions, and how do they differ from normal functions?',
    'Explain the concept of functional programming in JavaScript.',
    'How does destructuring assignment work?',
    'What is a JavaScript module, and why are modules useful?',
    'Explain how the event loop works in JavaScript.',
    'Describe how to debounce and throttle events.',
    'What is the difference between call, apply, and bind?',
    'How would you implement a simple memoization function?',
    'Explain the difference between synchronous and asynchronous code.',
    'What is a REST API and how would you call it from JavaScript?',
    'Why is immutability useful in state management?'
  ],
  Python: [
    'What are list comprehensions and how do you use them?',
    'How does Python handle memory management?',
    'Describe the difference between a list and a tuple.',
    'What is a generator, and when would you use one?',
    'Explain the concept of decorators in Python.',
    'How do you manage dependencies in a Python project?',
    'What is the Global Interpreter Lock (GIL)?',
    'How do you handle exceptions in Python?',
    'Describe the differences between Python 2 and Python 3.',
    'What are context managers and why are they useful?',
    'How does duck typing work in Python?',
    'What is the difference between deep copy and shallow copy?',
    'How would you read and write JSON data in Python?',
    'Explain the purpose of virtual environments.',
    'What is a Python iterator?',
    'How do you profile performance in Python?',
    'Explain the difference between append() and extend() for lists.',
    'What are Python dataclasses used for?',
    'How would you connect to a database from Python?',
    'Explain the role of __init__.py in a package.'
  ],
  Java: [
    'What are the main principles of object-oriented programming in Java?',
    'Explain the difference between interfaces and abstract classes.',
    'How does garbage collection work in Java?',
    'Describe the role of the JVM.',
    'What is multithreading and how do you create a thread in Java?',
    'Explain the differences between ArrayList and LinkedList.',
    'How do you handle exceptions in Java?',
    'What is the difference between == and equals()?',
    'What are generics and why are they important?',
    'Describe the Java memory model.',
    'What is the purpose of the volatile keyword?',
    'How do you use streams in Java?',
    'Explain dependency injection in Spring.',
    'What is a Java lambda expression?',
    'How does the final keyword change variable behavior?',
    'What is the difference between checked and unchecked exceptions?',
    'Describe a singleton and how to implement it.',
    'Explain the difference between HashMap and Hashtable.',
    'How do you manage resources using try-with-resources?',
    'What is polymorphism in Java?'
  ],
  'C++': [
    'Explain pointers and references in C++.',
    'What is RAII and why is it important?',
    'Describe the difference between stack and heap memory.',
    'How do constructors and destructors work?',
    'Explain the purpose of virtual functions.',
    'What is a smart pointer?',
    'How does function overloading work?',
    'What are templates in C++?',
    'How do you prevent resource leaks?',
    'Explain the difference between public, private, and protected.',
    'What is an lvalue and rvalue?',
    'How does C++ support object-oriented programming?',
    'What is multiple inheritance and what are the challenges?',
    'Describe move semantics and std::move.',
    'How do you implement operator overloading?',
    'What is the difference between new and malloc?',
    'How do you use std::vector?',
    'What is exception handling in C++?',
    'Explain the purpose of the const keyword.',
    'What are lambda expressions in C++?'
  ],
  'C#': [
    'What are the main features of C#?',
    'Explain the difference between value types and reference types.',
    'How does garbage collection work in C#?',
    'What is LINQ and how do you use it?',
    'Describe async/await in C#.',
    'What is the purpose of interfaces?',
    'How do you handle exceptions in C#?',
    'Explain the difference between class and struct.',
    'What are delegates and events?',
    'Describe the use of nullable reference types.',
    'How do you create a class library?',
    'What is dependency injection in .NET?',
    'Explain property getters and setters.',
    'What is a namespace?',
    'How does C# support polymorphism?',
    'What is the purpose of using statements?',
    'How do you work with JSON in C#?',
    'What is an enum?',
    'Explain the difference between override and new.',
    'How do you use async streams?'
  ],
  SQL: [
    'What is normalization and why is it important?',
    'What are the different types of joins in SQL?',
    'Explain the difference between clustered and non-clustered indexes.',
    'How do you write a subquery?',
    'What is a primary key and foreign key?',
    'Explain the difference between UNION and UNION ALL.',
    'How do you use GROUP BY and HAVING?',
    'What is a transaction and why is it important?',
    'Explain ACID properties.',
    'What is denormalization?',
    'How do you optimize a slow query?',
    'What are views used for?',
    'Explain the difference between DELETE and TRUNCATE.',
    'What is a stored procedure?',
    'How do you use window functions?',
    'What are constraints in SQL?',
    'Explain the difference between scalar and aggregate functions.',
    'What is indexing and how does it improve performance?',
    'How do you ensure data integrity?',
    'What is a data warehouse?'
  ]
};

router.get('/questions', async (req, res) => {
  try {
    const language = req.query.language || 'JavaScript';
    const questions = questionsByLanguage[language] || questionsByLanguage.JavaScript;
    return res.json({ success: true, language, questions });
  } catch (error) {
    console.error('Question list error:', error);
    return res.status(500).json({ success: false, message: 'Unable to load questions.' });
  }
});

router.post('/ask', async (req, res) => {
  try {
    const { question, answer, language, sessionId, questions } = req.body;
    if (!question || !answer || !language) {
      return res.status(400).json({ success: false, message: 'Question, answer, and language are required.' });
    }

    let score = 0;
    let feedback = '';

    // Try OpenAI first
    try {
      const prompt = `You are a friendly technical interviewer. Review the following answer and give concise feedback with a score between 0 and 5 (where 5 is excellent), and a brief explanation of the score. Format: Score: X/5\nFeedback: [brief explanation]

Question: ${question}
Answer: ${answer}`;

      const completion = await openai.chat.completions.create({
        model: 'gpt-3.5-turbo',
        messages: [
          { role: 'system', content: 'You are a helpful interview coach.' },
          { role: 'user', content: prompt }
        ],
        max_tokens: 150,
        temperature: 0.7
      });

      const aiResponse = completion.choices?.[0]?.message?.content?.trim() || '';
      const scoreMatch = aiResponse.match(/Score:\s*(\d+)\/5/i);
      score = scoreMatch ? parseInt(scoreMatch[1]) : 0;
      feedback = aiResponse.replace(/Score:\s*\d+\/5\s*/i, '').trim() || 'Feedback generated by AI';

      // Validate score range
      if (score < 0 || score > 5) score = 3;

    } catch (openaiError) {
      console.log('OpenAI evaluation failed, using NLP fallback:', openaiError.message);

      // Fallback to NLP evaluation
      const nlpResult = evaluateAnswerNLP(question, answer, language);
      score = nlpResult.score;
      feedback = nlpResult.feedback + ' (NLP Analysis)';
    }

    let session = null;

    if (sessionId) {
      session = await InterviewSession.findById(sessionId);
    }

    if (!session) {
      session = await InterviewSession.create({
        userId: req.user?.id || 'anonymous',
        language,
        questions: Array.isArray(questions) ? questions : [],
        messages: []
      });
    }

    const currentIndex = session.messages.filter(m => m.role === 'user').length;
    session.messages.push({
      role: 'user',
      text: answer,
      questionIndex: currentIndex
    });
    session.messages.push({
      role: 'ai',
      text: feedback,
      questionIndex: currentIndex,
      score,
      feedback
    });

    const isLastQuestion = currentIndex + 1 >= session.questions.length;
    if (isLastQuestion) {
      session.completed = true;
      session.totalScore = session.messages.filter(m => m.role === 'ai' && m.score !== null).reduce((sum, m) => sum + m.score, 0);
      await generateReport(session);
    }

    await session.save();

    res.json({
      success: true,
      feedback,
      score,
      sessionId: session._id,
      completed: session.completed,
      report: session.completed ? session.report : null
    });
  } catch (error) {
    console.error('Interview ask error:', error);
    res.status(500).json({ success: false, message: 'Unable to process interview response.' });
  }
});

module.exports = router;

async function generateReport(session) {
  const scores = session.messages.filter(m => m.role === 'ai' && m.score !== null).map(m => m.score);
  const averageScore = scores.length > 0 ? (scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(1) : 0;

  const prompt = `Based on the interview session for ${session.language}, with questions: ${session.questions.join('; ')}, and scores: ${scores.join(', ')}, generate a comprehensive interview report including:
  - Total score out of 100 (based on average score of ${averageScore}/5)
  - Strengths (list 3-5 key strengths)
  - Weak areas (list 2-4 areas needing improvement)
  - Suggestions for improvement (list 3-5 actionable suggestions)
  - Recommended topics to study (list 4-6 specific topics)

  Format as JSON with keys: totalScore, strengths (array), weakAreas (array), suggestions (array), recommendedTopics (array).`;

  try {
    const completion = await openai.chat.completions.create({
      model: 'gpt-3.5-turbo',
      messages: [
        { role: 'system', content: 'You are an expert interview evaluator. Generate detailed reports in JSON format.' },
        { role: 'user', content: prompt }
      ],
      max_tokens: 500,
      temperature: 0.7
    });

    const reportText = completion.choices?.[0]?.message?.content?.trim() || '{}';
    const report = JSON.parse(reportText.replace(/```json|```/g, '').trim());
    session.report = report;
  } catch (error) {
    console.error('Report generation error:', error);
    session.report = {
      totalScore: Math.round((averageScore / 5) * 100),
      strengths: ['Good effort in answering questions'],
      weakAreas: ['Need more practice'],
      suggestions: ['Review basic concepts', 'Practice coding problems'],
      recommendedTopics: ['Data structures', 'Algorithms', 'Language-specific features']
    };
  }
}

// NLP-based answer evaluation function
function evaluateAnswerNLP(question, answer, language) {
  const tokenizer = new natural.WordTokenizer();
  const stemmer = natural.PorterStemmer;

  // Normalize text
  const normalizeText = (text) => {
    return text.toLowerCase()
      .replace(/[^\w\s]/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();
  };

  const questionTokens = tokenizer.tokenize(normalizeText(question)) || [];
  const answerTokens = tokenizer.tokenize(normalizeText(answer)) || [];

  // Stem tokens
  const questionStems = questionTokens.map(token => stemmer.stem(token));
  const answerStems = answerTokens.map(token => stemmer.stem(token));

  // Define keyword sets for different languages and concepts
  const keywordSets = {
    JavaScript: {
      closures: ['closure', 'function', 'scope', 'variable', 'lexical'],
      promises: ['promise', 'async', 'await', 'resolve', 'reject', 'then'],
      variables: ['var', 'let', 'const', 'scope', 'hoist'],
      events: ['event', 'delegation', 'bubble', 'capture', 'listener'],
      optimization: ['optimize', 'performance', 'load', 'speed', 'cache'],
      nullUndefined: ['null', 'undefined', 'falsy', 'type', 'check'],
      hoisting: ['hoist', 'declaration', 'var', 'function', 'top'],
      errorHandling: ['error', 'try', 'catch', 'throw', 'finally'],
      prototype: ['prototype', 'chain', 'inherit', 'object', '__proto__'],
      arrowFunctions: ['arrow', 'function', 'this', 'lexical', 'bind'],
      functional: ['functional', 'pure', 'immutable', 'compose', 'curry'],
      destructuring: ['destructur', 'object', 'array', 'assign', 'spread'],
      modules: ['module', 'import', 'export', 'require', 'commonjs'],
      eventLoop: ['event', 'loop', 'call', 'stack', 'queue', 'async'],
      debounce: ['debounce', 'throttle', 'delay', 'timer', 'performance'],
      callApplyBind: ['call', 'apply', 'bind', 'this', 'context'],
      memoization: ['memo', 'cache', 'performance', 'recursive', 'store'],
      syncAsync: ['synchronous', 'asynchronous', 'blocking', 'non-blocking'],
      restApi: ['api', 'rest', 'http', 'fetch', 'axios', 'request'],
      immutability: ['immutable', 'mutation', 'state', 'pure', 'redux']
    },
    Python: {
      listComprehensions: ['list', 'comprehension', 'expression', 'iterable'],
      memory: ['memory', 'garbage', 'collector', 'reference', 'count'],
      listTuple: ['list', 'tuple', 'mutable', 'immutable', 'sequence'],
      generators: ['generator', 'yield', 'iterator', 'lazy', 'memory'],
      decorators: ['decorator', 'function', 'wrap', 'meta', '@'],
      dependencies: ['pip', 'requirements', 'virtualenv', 'conda', 'package'],
      gil: ['gil', 'global', 'interpreter', 'lock', 'thread'],
      exceptions: ['exception', 'try', 'except', 'raise', 'finally'],
      python2vs3: ['python2', 'python3', 'print', 'unicode', 'division'],
      contextManagers: ['context', 'manager', 'with', 'enter', 'exit'],
      duckTyping: ['duck', 'type', 'dynamic', 'interface', 'polymorphism'],
      copy: ['copy', 'deep', 'shallow', 'reference', 'mutable'],
      json: ['json', 'load', 'dump', 'parse', 'serialize'],
      virtualenv: ['virtual', 'environment', 'isolate', 'dependency', 'pip'],
      iterator: ['iterator', 'iterable', 'next', '__iter__', '__next__'],
      profiling: ['profile', 'performance', 'time', 'cProfile', 'optimize'],
      appendExtend: ['append', 'extend', 'list', 'add', 'concatenate'],
      dataclass: ['dataclass', 'class', 'attribute', 'init', 'repr'],
      database: ['database', 'sqlite', 'mysql', 'postgresql', 'connection']
    },
    Java: {
      oop: ['object', 'oriented', 'class', 'inheritance', 'polymorphism', 'encapsulation', 'abstraction'],
      interfaces: ['interface', 'abstract', 'class', 'implement', 'extends'],
      garbage: ['garbage', 'collection', 'memory', 'heap', 'jvm'],
      jvm: ['jvm', 'java', 'virtual', 'machine', 'bytecode', 'runtime'],
      multithreading: ['thread', 'multithread', 'synchronized', 'runnable', 'concurrent'],
      collections: ['arraylist', 'linkedlist', 'hashmap', 'hashset', 'collection'],
      exceptions: ['exception', 'try', 'catch', 'throw', 'finally', 'checked', 'unchecked'],
      equals: ['equals', '==', 'reference', 'value', 'comparison'],
      generics: ['generic', 'type', 'parameter', 'erasure', 'wildcard'],
      memory: ['memory', 'model', 'heap', 'stack', 'jmm'],
      volatile: ['volatile', 'synchronized', 'visibility', 'happens-before'],
      streams: ['stream', 'lambda', 'filter', 'map', 'collect'],
      spring: ['spring', 'dependency', 'injection', 'bean', 'autowired'],
      lambda: ['lambda', 'functional', 'interface', 'expression'],
      final: ['final', 'constant', 'immutable', 'method', 'class'],
      singleton: ['singleton', 'pattern', 'instance', 'static', 'thread-safe'],
      hashmap: ['hashmap', 'hashtable', 'concurrent', 'synchronized'],
      tryWithResources: ['try', 'resources', 'auto', 'closeable', 'finally'],
      polymorphism: ['polymorphism', 'override', 'overload', 'inheritance']
    },
    'C++': {
      pointers: ['pointer', 'reference', 'address', 'dereference', '*', '&'],
      raii: ['raii', 'resource', 'acquisition', 'initialization', 'destructor'],
      memory: ['stack', 'heap', 'memory', 'allocation', 'free'],
      constructors: ['constructor', 'destructor', 'initialize', 'cleanup'],
      virtual: ['virtual', 'function', 'polymorphism', 'override', 'vtable'],
      smartPointers: ['smart', 'pointer', 'unique_ptr', 'shared_ptr', 'weak_ptr'],
      overloading: ['overload', 'function', 'operator', 'signature'],
      templates: ['template', 'generic', 'typename', 'instantiate'],
      resourceLeaks: ['leak', 'memory', 'resource', 'delete', 'destructor'],
      access: ['public', 'private', 'protected', 'inheritance', 'access'],
      lvalue: ['lvalue', 'rvalue', 'move', 'reference', 'temporary'],
      oop: ['object', 'oriented', 'class', 'inheritance', 'polymorphism'],
      multipleInheritance: ['multiple', 'inheritance', 'diamond', 'problem', 'virtual'],
      moveSemantics: ['move', 'semantics', 'rvalue', 'std::move', 'efficiency'],
      operatorOverloading: ['operator', 'overload', 'custom', 'behavior'],
      new: ['new', 'malloc', 'allocation', 'delete', 'free'],
      vector: ['vector', 'std::vector', 'dynamic', 'array', 'container'],
      exception: ['exception', 'try', 'catch', 'throw', 'handler'],
      const: ['const', 'constant', 'immutable', 'modifier'],
      lambda: ['lambda', 'expression', 'capture', 'auto', 'function']
    },
    'C#': {
      features: ['c#', 'features', 'language', 'net', 'framework'],
      valueReference: ['value', 'type', 'reference', 'type', 'struct', 'class'],
      garbage: ['garbage', 'collection', 'memory', 'managed', 'heap'],
      linq: ['linq', 'query', 'expression', 'lambda', 'extension'],
      async: ['async', 'await', 'task', 'asynchronous', 'threading'],
      interfaces: ['interface', 'contract', 'implementation', 'polymorphism'],
      exceptions: ['exception', 'try', 'catch', 'throw', 'finally'],
      classStruct: ['class', 'struct', 'reference', 'value', 'heap', 'stack'],
      delegates: ['delegate', 'event', 'callback', 'function', 'pointer'],
      nullable: ['nullable', 'reference', 'type', '?', 'null'],
      classLibrary: ['class', 'library', 'dll', 'assembly', 'namespace'],
      dependency: ['dependency', 'injection', 'ioc', 'container', 'service'],
      properties: ['property', 'getter', 'setter', 'auto', 'backing'],
      namespace: ['namespace', 'using', 'scope', 'organization'],
      polymorphism: ['polymorphism', 'virtual', 'override', 'abstract'],
      using: ['using', 'statement', 'dispose', 'resource', 'cleanup'],
      json: ['json', 'serialize', 'deserialize', 'newtonsoft', 'system.text'],
      enum: ['enum', 'enumeration', 'constant', 'flag'],
      override: ['override', 'virtual', 'new', 'hiding'],
      asyncStreams: ['async', 'stream', 'ienumerable', 'yield', 'await']
    },
    SQL: {
      normalization: ['normalization', 'normal', 'form', '1nf', '2nf', '3nf'],
      joins: ['join', 'inner', 'outer', 'left', 'right', 'cross'],
      indexes: ['index', 'clustered', 'non-clustered', 'performance'],
      subquery: ['subquery', 'nested', 'query', 'correlated'],
      union: ['union', 'union all', 'combine', 'distinct'],
      groupBy: ['group by', 'having', 'aggregate', 'sum', 'count'],
      transaction: ['transaction', 'acid', 'commit', 'rollback'],
      acid: ['acid', 'atomicity', 'consistency', 'isolation', 'durability'],
      denormalization: ['denormalization', 'performance', 'read', 'optimization'],
      views: ['view', 'virtual', 'table', 'security', 'simplify'],
      deleteTruncate: ['delete', 'truncate', 'log', 'identity', 'performance'],
      storedProcedure: ['stored', 'procedure', 'compiled', 'parameter'],
      windowFunctions: ['window', 'function', 'over', 'partition', 'frame'],
      constraints: ['constraint', 'primary', 'foreign', 'key', 'check'],
      scalarAggregate: ['scalar', 'aggregate', 'function', 'single', 'row'],
      indexing: ['indexing', 'performance', 'query', 'optimization'],
      integrity: ['integrity', 'constraint', 'referential', 'data', 'quality'],
      dataWarehouse: ['data', 'warehouse', 'olap', 'reporting', 'analysis']
    }
  };

  // Find relevant keywords for the question
  const questionLower = question.toLowerCase();
  let relevantKeywords = [];

  if (keywordSets[language]) {
    for (const [concept, keywords] of Object.entries(keywordSets[language])) {
      if (keywords.some(keyword => questionLower.includes(keyword))) {
        relevantKeywords = relevantKeywords.concat(keywords);
      }
    }
  }

  // If no specific keywords found, use general programming terms
  if (relevantKeywords.length === 0) {
    relevantKeywords = ['function', 'variable', 'class', 'object', 'method', 'code', 'program', 'algorithm'];
  }

  // Calculate keyword match score
  const keywordMatches = relevantKeywords.filter(keyword =>
    answerStems.includes(stemmer.stem(keyword))
  ).length;

  const keywordScore = Math.min(keywordMatches / Math.max(relevantKeywords.length * 0.3, 1), 1);

  // Calculate answer length score (reasonable length)
  const answerLength = answerTokens.length;
  const lengthScore = answerLength > 5 && answerLength < 100 ? 1 : Math.max(0, 1 - Math.abs(30 - answerLength) / 30);

  // Calculate semantic similarity using Jaccard similarity
  const questionSet = new Set(questionStems);
  const answerSet = new Set(answerStems);
  const intersection = new Set([...questionSet].filter(x => answerSet.has(x)));
  const union = new Set([...questionSet, ...answerSet]);
  const jaccardSimilarity = union.size > 0 ? intersection.size / union.size : 0;

  // Combine scores
  const totalScore = (keywordScore * 0.5 + lengthScore * 0.2 + jaccardSimilarity * 0.3);

  // Convert to 0-5 scale
  const finalScore = Math.round(totalScore * 5);

  // Generate feedback based on score
  let feedback = '';
  if (finalScore >= 4) {
    feedback = 'Excellent answer! You demonstrated strong understanding of the concept.';
  } else if (finalScore >= 3) {
    feedback = 'Good answer. You covered the main points but could provide more detail.';
  } else if (finalScore >= 2) {
    feedback = 'Basic understanding shown. Consider expanding on key concepts.';
  } else if (finalScore >= 1) {
    feedback = 'Limited understanding. Review the fundamentals and try again.';
  } else {
    feedback = 'Answer needs significant improvement. Focus on the core concepts.';
  }

  return {
    score: Math.max(0, Math.min(5, finalScore)),
    feedback: feedback
  };
}

async function generateReport(session) {
  const averageScore = scores.length > 0 ? (scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(1) : 0;

  const prompt = `Based on the interview session for ${session.language}, with questions: ${session.questions.join('; ')}, and scores: ${scores.join(', ')}, generate a comprehensive interview report including:
  - Total score out of 100 (based on average score of ${averageScore}/5)
  - Strengths (list 3-5 key strengths)
  - Weak areas (list 2-4 areas needing improvement)
  - Suggestions for improvement (list 3-5 actionable suggestions)
  - Recommended topics to study (list 4-6 specific topics)

  Format as JSON with keys: totalScore, strengths (array), weakAreas (array), suggestions (array), recommendedTopics (array).`;

  try {
    const completion = await openai.chat.completions.create({
      model: 'gpt-3.5-turbo',
      messages: [
        { role: 'system', content: 'You are an expert interview evaluator. Generate detailed reports in JSON format.' },
        { role: 'user', content: prompt }
      ],
      max_tokens: 500,
      temperature: 0.7
    });

    const reportText = completion.choices?.[0]?.message?.content?.trim() || '{}';
    const report = JSON.parse(reportText.replace(/```json|```/g, '').trim());
    session.report = report;
  } catch (error) {
    console.error('Report generation error:', error);
    session.report = {
      totalScore: Math.round((averageScore / 5) * 100),
      strengths: ['Good effort in answering questions'],
      weakAreas: ['Need more practice'],
      suggestions: ['Review basic concepts', 'Practice coding problems'],
      recommendedTopics: ['Data structures', 'Algorithms', 'Language-specific features']
    };
  }
}
