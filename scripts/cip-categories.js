// Shared CIP → friendly-category mapping for the benchmark + competitor-map data
// builders. Single source of truth so the two tools categorize identically.
// Maps raw CIP strings (lowercased) to a stable category id + label; keywords are
// matched via .includes() so partial matches work.

const CIP_CATEGORIES = [
  { id: 'health-care-assistant',  label: 'Health Care Assistant',         keywords: ['health aide', 'home health aide', 'nursing assistant', 'nurse aide'] },
  { id: 'early-childhood-ed',     label: 'Early Childhood Education',     keywords: ['early childhood'] },
  { id: 'business-admin',         label: 'Business & Management',         keywords: ['business administration', 'business management', 'business/commerce'] },
  { id: 'hospitality',            label: 'Hospitality & Tourism',         keywords: ['hospitality', 'hotel/motel', 'tourism and travel'] },
  { id: 'animation-digital-arts', label: 'Animation & Digital Arts',      keywords: ['animation, interactive', 'digital arts', 'recording arts', 'game'] },
  { id: 'web-design-tech',        label: 'Web & Technology',              keywords: ['web page, digital', 'computer programming', 'computer science', 'information systems', 'network', 'cloud computing', 'information technology'] },
  { id: 'aviation',               label: 'Aviation & Piloting',           keywords: ['airline/commercial', 'flight instructor', 'commercial pilot'] },
  { id: 'aesthetics-beauty',      label: 'Aesthetics & Beauty',           keywords: ['aesthetician', 'cosmetology', 'make up', 'esthetics'] },
  { id: 'acupuncture-wellness',   label: 'Acupuncture & Eastern Medicine', keywords: ['acupuncture', 'asian bodywork'] },
  { id: 'massage-therapy',        label: 'Massage Therapy',               keywords: ['massage therapy'] },
  { id: 'accounting',             label: 'Accounting & Finance',          keywords: ['accounting', 'bookkeeping', 'payroll'] },
  { id: 'marketing',              label: 'Marketing',                     keywords: ['marketing/marketing management', 'marketing, other'] },
  { id: 'supply-chain',           label: 'Supply Chain & Logistics',      keywords: ['logistics, materials', 'supply chain'] },
  { id: 'social-community',       label: 'Social & Community Services',   keywords: ['family and community services', 'community health', 'social service', 'addictions'] },
  { id: 'dental',                 label: 'Dental Assisting',              keywords: ['dental'] },
  { id: 'pharmacy',               label: 'Pharmacy',                      keywords: ['pharmacy'] },
  { id: 'medical-office',         label: 'Medical Office & Admin',        keywords: ['medical office', 'medical administrative', 'healthcare office'] },
  { id: 'ece-assistant',          label: 'Education Assistant',           keywords: ['education assistant', 'educational assistant'] },
  { id: 'construction-trades',    label: 'Construction & Trades',         keywords: ['construction/heavy equipment', 'construction trades', 'crane'] },
  { id: 'esl',                    label: 'ESL / Language',                keywords: ['english as a second language', 'teaching english as a second'] },
  { id: 'fashion',                label: 'Fashion & Apparel',             keywords: ['fashion', 'apparel', 'jewellery', 'jewelry', 'costume', 'textile', 'millinery'] },
  { id: 'acting-arts',            label: 'Acting & Performing Arts',      keywords: ['acting', 'music'] },
  { id: 'interior-design',        label: 'Interior Design',               keywords: ['interior design', 'interior architecture'] },
  { id: 'real-estate',            label: 'Real Estate',                   keywords: ['real estate'] },
  { id: 'paralegal',              label: 'Paralegal & Legal',             keywords: ['paralegal', 'legal assistant'] },
  { id: 'international-business', label: 'International Business',        keywords: ['international business'] },
  { id: 'human-resources',        label: 'Human Resources',               keywords: ['human resources'] },
  { id: 'admin-office',           label: 'Office Administration',         keywords: ['administrative assistant', 'general office', 'customer service support'] },
  { id: 'health-admin',           label: 'Healthcare Administration',     keywords: ['health/health care administration', 'health services administration'] },
  { id: 'culinary-food',          label: 'Culinary & Food Service',       keywords: ['culinary', 'food service', 'baking', 'pastry'] },
  { id: 'security-protection',    label: 'Security & Protective Services', keywords: ['security', 'correctional', 'criminal justice'] },
];

function categorize(cip) {
  if (!cip) return null;
  const lower = cip.toLowerCase();
  for (const cat of CIP_CATEGORIES) {
    if (cat.keywords.some((kw) => lower.includes(kw))) return cat;
  }
  return null;
}

module.exports = { CIP_CATEGORIES, categorize };
