export const GRAMMAR_CATEGORIES = {
  subject: {
    id: 'subject',
    label: 'Subject',
    short: 'S',
    bg: '#DBEAFE',
    border: '#2563EB',
    text: '#1E3A8A',
    description: 'Who or what performs the action or is described'
  },
  verb: {
    id: 'verb',
    label: 'Verb',
    short: 'V',
    bg: '#FFE4E6',
    border: '#E11D48',
    text: '#881337',
    description: 'Action, state, or auxiliary verb phrase'
  },
  object: {
    id: 'object',
    label: 'Object',
    short: 'O',
    bg: '#D1FAE5',
    border: '#059669',
    text: '#064E3B',
    description: 'Person or thing receiving the action of the verb'
  },
  adjective: {
    id: 'adjective',
    label: 'Adjective',
    short: 'Adj',
    bg: '#FEF3C7',
    border: '#D97706',
    text: '#78350F',
    description: 'Describes or modifies a noun'
  },
  adverb: {
    id: 'adverb',
    label: 'Adverb',
    short: 'Adv',
    bg: '#F3E8FF',
    border: '#9333EA',
    text: '#581C87',
    description: 'Modifies a verb, adjective, or another adverb'
  },
  preposition: {
    id: 'preposition',
    label: 'Preposition',
    short: 'Prep',
    bg: '#CFFAFE',
    border: '#0891B2',
    text: '#164E63',
    description: 'Shows time, place, direction, or relationship'
  },
  conjunction: {
    id: 'conjunction',
    label: 'Connector',
    short: 'Conj',
    bg: '#FFEDD5',
    border: '#EA580C',
    text: '#7C2D12',
    description: 'Links words, clauses, or contrasting ideas'
  },
  clause: {
    id: 'clause',
    label: 'Clause',
    short: 'Cl',
    bg: '#E0E7FF',
    border: '#4F46E5',
    text: '#312E81',
    description: 'Subordinate clause or subject/object complement'
  }
};

export const CATEGORY_LIST = Object.values(GRAMMAR_CATEGORIES);

export const GEMINI_MODELS = [
  {
    id: 'gemini-4-hydrogen',
    name: 'Gemini 4 Hydrogen',
    detail: 'Free Tier · Best IELTS Accuracy',
    badge: 'Recommended'
  },
  {
    id: 'gemini-3.8-flash',
    name: 'Gemini 3.8 Flash',
    detail: 'Free Tier · Fast & Balanced',
    badge: 'Fast'
  },
  {
    id: 'gemini-3.5-flash-lite',
    name: 'Gemini 3.5 Flash-Lite',
    detail: 'Free Tier · Ultra-Fast',
    badge: 'Lite'
  }
];

export const DEFAULT_SETTINGS = {
  onboardingComplete: false,
  userName: '',
  enabled: false, // Strictly OFF by default so tokens are never wasted
  mode: 'demo',   // 'gemini' | 'demo'
  apiKey: '',
  model: 'gemini-4-hydrogen',
  maxChars: 2200,
  enabledCategories: {
    subject: true,
    verb: true,
    object: true,
    adjective: true,
    adverb: true,
    preposition: true,
    conjunction: true,
    clause: true
  },
  stats: {
    totalAnalyses: 0,
    cacheHits: 0
  }
};
