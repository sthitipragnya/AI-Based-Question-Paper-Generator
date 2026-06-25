/**
 * AI Service — generates questions using OpenAI GPT or local fallback templates.
 */

const generateQuestionsWithAI = async (context) => {
  const OpenAI = require('openai');
  const client = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });

  const { subject, unit, topic, count, difficulty, questionType, bloomsLevel } = context;

  const prompt = `You are an expert educational content creator for ${subject}.

Generate exactly ${count} unique examination question(s) for:
- Subject: ${subject}
- Unit ${unit}: ${topic}
- Question Type: ${questionType}
- Difficulty: ${difficulty}
- Bloom's Taxonomy Level: ${bloomsLevel}

Return ONLY a valid JSON array with this exact structure (no extra text):
[
  {
    "questionText": "Full question text here",
    "questionType": "${questionType}",
    "difficulty": "${difficulty}",
    "bloomsLevel": "${bloomsLevel}",
    "marks": <appropriate_marks_integer>,
    "options": [{"label":"A","text":"option text","isCorrect":false}, ...],
    "answer": "Correct answer or model answer",
    "explanation": "Brief explanation of the answer",
    "tags": ["tag1","tag2"]
  }
]

Rules:
- For MCQ: provide exactly 4 options (A,B,C,D), exactly one isCorrect:true
- For SHORT_ANSWER: marks between 3-6, no options needed (empty array)
- For LONG_ANSWER: marks between 8-15, no options needed
- For NUMERICAL: include step-by-step answer
- For CASE_STUDY: create a realistic scenario question
- Make questions specific, unambiguous, and curriculum appropriate
- Do NOT use placeholder text`;

  const response = await client.chat.completions.create({
    model: 'gpt-3.5-turbo',
    messages: [{ role: 'user', content: prompt }],
    temperature: 0.7,
    max_tokens: 2000
  });

  const content = response.choices[0].message.content.trim();
  const jsonMatch = content.match(/\[[\s\S]*\]/);
  if (!jsonMatch) throw new Error('AI response could not be parsed as JSON array');
  return JSON.parse(jsonMatch[0]);
};

/**
 * Local fallback question generator (no API key needed).
 * Generates realistic-looking demo questions based on topic.
 */
const generateQuestionsLocally = async (context) => {
  const { subject, topic, count, difficulty, questionType, bloomsLevel } = context;

  const templates = {
    MCQ: (topic, difficulty, bloomsLevel) => {
      const diffMap = { EASY: 'basic', MEDIUM: 'intermediate', HARD: 'advanced' };
      const bloomMap = { REMEMBER: 'identify', UNDERSTAND: 'explain', APPLY: 'apply', ANALYZE: 'analyze', EVALUATE: 'evaluate', CREATE: 'design' };
      const action = bloomMap[bloomsLevel] || 'understand';
      const level = diffMap[difficulty] || 'intermediate';
      return {
        questionText: `Which of the following best describes the ${level} concept of ${topic} in the context of ${subject}?`,
        questionType: 'MCQ',
        difficulty,
        bloomsLevel,
        marks: difficulty === 'EASY' ? 1 : difficulty === 'MEDIUM' ? 2 : 3,
        options: [
          { label: 'A', text: `${topic} is a fundamental component that ${action}s the primary system workflow`, isCorrect: true },
          { label: 'B', text: `${topic} is an optional enhancement that rarely affects performance`, isCorrect: false },
          { label: 'C', text: `${topic} can be replaced by any equivalent mechanism without impact`, isCorrect: false },
          { label: 'D', text: `${topic} is deprecated and no longer used in modern ${subject}`, isCorrect: false }
        ],
        answer: 'A',
        explanation: `Option A correctly describes ${topic} as it pertains to ${subject} at the ${level} level.`,
        tags: [topic.toLowerCase().replace(/\s+/g, '-'), subject.toLowerCase().replace(/\s+/g, '-'), difficulty.toLowerCase()]
      };
    },
    SHORT_ANSWER: (topic, difficulty, bloomsLevel) => {
      const verbMap = { REMEMBER: 'Define and list', UNDERSTAND: 'Explain with examples', APPLY: 'Demonstrate the use of', ANALYZE: 'Compare and contrast', EVALUATE: 'Critically assess', CREATE: 'Design a solution using' };
      const verb = verbMap[bloomsLevel] || 'Explain';
      return {
        questionText: `${verb} ${topic} in the context of ${subject}. Support your answer with relevant examples.`,
        questionType: 'SHORT_ANSWER',
        difficulty,
        bloomsLevel,
        marks: difficulty === 'EASY' ? 3 : difficulty === 'MEDIUM' ? 5 : 6,
        options: [],
        answer: `${topic} refers to the fundamental concepts within ${subject}. Key aspects include: (1) Definition and scope, (2) Core properties and characteristics, (3) Practical applications in real-world scenarios, (4) Advantages and limitations.`,
        explanation: `A complete answer should cover the definition, properties, examples, and applications of ${topic}.`,
        tags: [topic.toLowerCase().replace(/\s+/g, '-'), 'short-answer', bloomsLevel.toLowerCase()]
      };
    },
    LONG_ANSWER: (topic, difficulty, bloomsLevel) => {
      const verbMap = { REMEMBER: 'Describe in detail', UNDERSTAND: 'Explain thoroughly', APPLY: 'Illustrate with a detailed example', ANALYZE: 'Analyze and evaluate', EVALUATE: 'Critically evaluate', CREATE: 'Design and implement' };
      const verb = verbMap[bloomsLevel] || 'Describe in detail';
      return {
        questionText: `${verb} ${topic} in ${subject}. Your answer should include: theoretical background, working mechanism, practical applications, advantages, disadvantages, and a suitable example or diagram.`,
        questionType: 'LONG_ANSWER',
        difficulty,
        bloomsLevel,
        marks: difficulty === 'EASY' ? 8 : difficulty === 'MEDIUM' ? 10 : 15,
        options: [],
        answer: `A comprehensive answer on ${topic} should include:\n1. Introduction and definition\n2. Historical background and motivation\n3. Core concepts and terminology\n4. Detailed working mechanism with algorithm/steps\n5. Real-world applications and use cases\n6. Performance analysis (time/space complexity if applicable)\n7. Comparison with alternatives\n8. Conclusion`,
        explanation: `This question tests deep understanding of ${topic} at the ${bloomsLevel} cognitive level.`,
        tags: [topic.toLowerCase().replace(/\s+/g, '-'), 'long-answer', 'detailed']
      };
    },
    NUMERICAL: (topic, difficulty, bloomsLevel) => ({
      questionText: `Given the following data related to ${topic} in ${subject}: [n=10, initial_value=100, rate=0.15]. Calculate the final result and verify using the standard formula. Show all steps.`,
      questionType: 'NUMERICAL',
      difficulty,
      bloomsLevel,
      marks: difficulty === 'EASY' ? 5 : difficulty === 'MEDIUM' ? 8 : 12,
      options: [],
      answer: `Step 1: Identify given values: n=10, initial=100, rate=0.15\nStep 2: Apply ${topic} formula\nStep 3: Calculate intermediate values\nStep 4: Verify result\nFinal Answer: [computed result] with verification`,
      explanation: `This numerical problem tests the ability to apply ${topic} concepts to compute results systematically.`,
      tags: [topic.toLowerCase().replace(/\s+/g, '-'), 'numerical', 'calculation']
    }),
    CASE_STUDY: (topic, difficulty, bloomsLevel) => ({
      questionText: `Case Study: A company is facing challenges in their ${subject} implementation specifically related to ${topic}. The system processes 10,000 requests per day with frequent bottlenecks at peak hours.\n\nAnalyze the given scenario and:\n(a) Identify the root cause of the problem\n(b) Propose a solution using ${topic} principles\n(c) Justify your approach with examples\n(d) Evaluate potential trade-offs`,
      questionType: 'CASE_STUDY',
      difficulty,
      bloomsLevel,
      marks: difficulty === 'EASY' ? 6 : difficulty === 'MEDIUM' ? 10 : 15,
      options: [],
      answer: `(a) Root Cause: The bottleneck arises from [specific issue related to ${topic}]\n(b) Solution: Apply ${topic} principles by [detailed approach]\n(c) Justification: This approach works because [reasoning with examples]\n(d) Trade-offs: [discuss time vs space, cost vs performance, etc.]`,
      explanation: `Case study tests higher-order thinking and ability to apply ${topic} knowledge to real-world situations.`,
      tags: [topic.toLowerCase().replace(/\s+/g, '-'), 'case-study', 'application']
    })
  };

  const generator = templates[questionType] || templates.SHORT_ANSWER;
  const questions = [];
  for (let i = 0; i < Math.min(count, 10); i++) {
    questions.push(generator(topic, difficulty, bloomsLevel));
  }
  return questions;
};

module.exports = { generateQuestionsWithAI, generateQuestionsLocally };
