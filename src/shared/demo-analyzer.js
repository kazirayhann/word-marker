// Offline Demo Analyzer so users can test UI, highlighting, tooltips, and filters
// immediately with 0 API calls before connecting their Gemini Free API key.

const CONNECTORS = new Set([
  'although', 'however', 'therefore', 'moreover', 'furthermore', 'nevertheless',
  'because', 'since', 'while', 'whereas', 'unless', 'until', 'if', 'and', 'but',
  'or', 'yet', 'so', 'consequently', 'meanwhile', 'instead', 'otherwise', 'though',
  'even though', 'in contrast', 'as a result', 'for instance', 'for example', 'in addition'
]);

const PREPOSITIONS = new Set([
  'in', 'on', 'at', 'by', 'for', 'with', 'about', 'against', 'between', 'into',
  'through', 'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up',
  'down', 'over', 'under', 'within', 'without', 'across', 'among', 'despite',
  'towards', 'upon', 'throughout', 'beyond', 'of'
]);

const AUX_AND_COMMON_VERBS = new Set([
  'is', 'are', 'was', 'were', 'be', 'been', 'being', 'has', 'have', 'had',
  'do', 'does', 'did', 'can', 'could', 'will', 'would', 'shall', 'should',
  'may', 'might', 'must', 'make', 'makes', 'made', 'take', 'takes', 'took',
  'give', 'gives', 'gave', 'show', 'shows', 'showed', 'shown', 'find', 'finds',
  'found', 'use', 'uses', 'used', 'suggest', 'suggests', 'suggested', 'indicate',
  'indicates', 'indicated', 'demonstrate', 'demonstrates', 'demonstrated',
  'increase', 'increases', 'increased', 'reduce', 'reduces', 'reduced',
  'require', 'requires', 'required', 'provide', 'provides', 'provided',
  'argue', 'argues', 'argued', 'believe', 'believes', 'believed', 'remain',
  'remains', 'remained', 'become', 'becomes', 'became', 'create', 'creates',
  'created', 'develop', 'develops', 'developed', 'transform', 'transforms',
  'transformed', 'affect', 'affects', 'affected', 'allow', 'allows', 'allowed',
  'help', 'helps', 'helped', 'need', 'needs', 'needed', 'offer', 'offers',
  'offered', 'lead', 'leads', 'led', 'cause', 'causes', 'caused', 'improve',
  'improves', 'improved', 'play', 'plays', 'played', 'enable', 'enables', 'enabled'
]);

const ADJECTIVES = new Set([
  'significant', 'rapid', 'urban', 'global', 'modern', 'traditional', 'economic',
  'environmental', 'public', 'private', 'major', 'minor', 'effective', 'essential',
  'critical', 'important', 'complex', 'simple', 'renewable', 'sustainable',
  'increasing', 'growing', 'new', 'old', 'high', 'low', 'large', 'small',
  'financial', 'social', 'cultural', 'academic', 'scientific', 'technological',
  'digital', 'local', 'national', 'international', 'primary', 'secondary',
  'severe', 'positive', 'negative', 'long-term', 'short-term', 'various',
  'numerous', 'several', 'different', 'similar', 'dramatic', 'steady', 'clear',
  'reliable', 'affordable', 'efficient', 'limited', 'excessive', 'extreme'
]);

const ADVERBS = new Set([
  'rapidly', 'significantly', 'dramatically', 'gradually', 'steadily', 'increasingly',
  'effectively', 'efficiently', 'primarily', 'mainly', 'largely', 'mostly',
  'frequently', 'rarely', 'often', 'always', 'never', 'usually', 'recently',
  'currently', 'traditionally', 'eventually', 'immediately', 'strongly', 'clearly',
  'directly', 'indirectly', 'particularly', 'especially', 'simply', 'merely',
  'extremely', 'highly', 'very', 'quite', 'too', 'also', 'already', 'still', 'only'
]);

const PRONOUN_SUBJECTS = new Set([
  'i', 'you', 'he', 'she', 'it', 'we', 'they', 'this', 'these', 'that', 'those', 'who', 'which'
]);

function splitSentences(text) {
  const matches = text.match(/[^.!?]+[.!?]*/g) || [text];
  return matches.map((s) => s.trim()).filter(Boolean);
}

function classifySentenceHeuristic(sentence) {
  const spans = [];
  const words = sentence.match(/[A-Za-z0-9'-]+/g) || [];
  let seenVerb = false;
  let subjectWords = [];
  let verbWords = [];
  let objectWords = [];

  for (let i = 0; i < words.length; i++) {
    const raw = words[i];
    const lower = raw.toLowerCase();

    if (CONNECTORS.has(lower)) {
      spans.push({
        text: raw,
        category: 'conjunction',
        grammarRole: 'Connector',
        explanation: `"${raw}" links two ideas or shows a shift in direction.`
      });
      continue;
    }

    if (PREPOSITIONS.has(lower)) {
      spans.push({
        text: raw,
        category: 'preposition',
        grammarRole: 'Preposition',
        explanation: `"${raw}" sets up a detail about time, place, or cause.`
      });
      continue;
    }

    if (ADVERBS.has(lower) || (lower.endsWith('ly') && lower.length > 4)) {
      spans.push({
        text: raw,
        category: 'adverb',
        grammarRole: 'Adverb',
        explanation: `"${raw}" tells you how, when, or how strongly something happens.`
      });
      continue;
    }

    if (
      AUX_AND_COMMON_VERBS.has(lower) ||
      (!seenVerb && i > 0 && (lower.endsWith('ed') || lower.endsWith('ing')) && !ADJECTIVES.has(lower))
    ) {
      seenVerb = true;
      verbWords.push(raw);
      spans.push({
        text: raw,
        category: 'verb',
        grammarRole: verbWords.length === 1 ? 'Main Verb' : 'Verb Phrase',
        explanation: `"${raw}" carries the action or state of this sentence.`
      });
      continue;
    }

    if (ADJECTIVES.has(lower) || lower.endsWith('ive') || lower.endsWith('ous') || lower.endsWith('al')) {
      spans.push({
        text: raw,
        category: 'adjective',
        grammarRole: 'Adjective',
        explanation: `"${raw}" adds detail or describes a noun.`
      });
      continue;
    }

    if (!seenVerb && (PRONOUN_SUBJECTS.has(lower) || (!['the', 'a', 'an'].includes(lower) && subjectWords.length < 3))) {
      subjectWords.push(raw);
      spans.push({
        text: raw,
        category: 'subject',
        grammarRole: 'Subject',
        explanation: `"${raw}" is part of who or what this sentence is about.`
      });
      continue;
    }

    if (seenVerb && !['the', 'a', 'an'].includes(lower) && objectWords.length < 4) {
      objectWords.push(raw);
      spans.push({
        text: raw,
        category: 'object',
        grammarRole: 'Object',
        explanation: `"${raw}" receives or completes the action of the verb.`
      });
    }
  }

  return {
    spans,
    summary: {
      sentence,
      subject: subjectWords.join(' ') || '—',
      verb: verbWords.join(' ') || '—',
      object: objectWords.join(' ') || '—',
      ieltsTip: 'Demo preview. Add your free Gemini API key for full IELTS sentence & clause accuracy.'
    }
  };
}

export function runDemoAnalysis(text) {
  const sentences = splitSentences(text);
  const allSpans = [];
  const sentenceSummaries = [];

  for (const s of sentences) {
    const res = classifySentenceHeuristic(s);
    allSpans.push(...res.spans);
    sentenceSummaries.push(res.summary);
  }

  return {
    source: 'demo',
    model: 'demo-offline',
    spans: allSpans,
    sentences: sentenceSummaries
  };
}
