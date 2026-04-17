const AUDIT_TRAILS_KEY = "audit_trails";

type RiskLevel = "HIGH" | "MEDIUM" | "LOW";

type RuleResult = {
  name: string;
  description: string;
  confidence: number;
};

type TimelineEntry = {
  step: string;
  time: string;
};

type SentenceExplainability = {
  sentence: string;
  confidence: number;
  rationale: string;
};

type AuditTrail = {
  case_id: string;
  customer: string;
  risk_score: number;
  status: string;
  transaction_summary: string;
  kyc_id?: string;
  summary: {
    transactions: number;
    total_amount: string;
    date_range: string;
  };
  rules: RuleResult[];
  timeline: TimelineEntry[];
  ai_trace: {
    prompt: string;
    context: string;
    output: string;
    keywords: string[];
  };
  sentence_explainability: SentenceExplainability[];
  narrative: {
    ai_original: string;
    human_edited: string;
  };
  updated_at: string;
};

const HIGH_RISK_RULES = [
  "Structuring Detection",
  "Velocity Anomaly",
  "High-risk Jurisdiction",
  "Multi-account Pattern",
];

const MEDIUM_RISK_RULES = [
  "Moderate Deviation",
  "Frequency Anomaly",
  "Counterparty Drift",
];

const LOW_RISK_RULES = [
  "Minimal Flags",
  "Routine Monitoring",
];

const KNOWN_KEYWORDS = [
  "structuring",
  "velocity",
  "crypto",
  "geographic",
  "jurisdiction",
  "multi-account",
  "layering",
  "frequency",
  "deviation",
  "offshore",
];

function randomInt(min: number, max: number) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

function clamp(value: number, min: number, max: number) {
  return Math.min(Math.max(value, min), max);
}

function formatCurrency(amount: number) {
  return new Intl.NumberFormat("en-NG", {
    style: "currency",
    currency: "NGN",
    maximumFractionDigits: 0,
  }).format(amount);
}

function formatDate(value: Date) {
  return value.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

function riskLabel(score: number): RiskLevel {
  if (score >= 70) return "HIGH";
  if (score >= 40) return "MEDIUM";
  return "LOW";
}

function buildTransactionSummary(sar: any) {
  const transaction = sar.transaction || {};
  return [
    transaction.transaction_type || "Account activity",
    transaction.payment_channel || "Standard channel",
    transaction.location || "Primary servicing jurisdiction",
    formatCurrency(Number(sar.amount || transaction.amount_ngn || 0)),
  ].join(" • ");
}

function buildSummary(sar: any) {
  const transaction = sar.transaction || {};
  const anchorDate = new Date();
  const startOffset = randomInt(5, 18);
  const startDate = new Date(anchorDate);
  startDate.setDate(anchorDate.getDate() - startOffset);

  const txnCount = clamp(
    Number(transaction.txn_count_last_24h || 0) + randomInt(-6, 8),
    10,
    50,
  );
  const totalAmountBase = Number(sar.amount || transaction.amount_ngn || 0);
  const totalAmount = totalAmountBase * (1 + txnCount / randomInt(7, 12));

  return {
    transactions: txnCount,
    total_amount: formatCurrency(totalAmount),
    date_range: `${formatDate(startDate)} - ${formatDate(anchorDate)}`,
  };
}

function buildRuleDescription(ruleName: string, sar: any) {
  const transaction = sar.transaction || {};
  const location = transaction.location || "the reviewed jurisdiction";
  const channel = transaction.payment_channel || "the observed channel";
  const velocity = transaction.velocity_score || sar.score;
  const count24h = transaction.txn_count_last_24h || randomInt(12, 36);

  switch (ruleName) {
    case "Structuring Detection":
      return `Inbound and outbound values cluster below expected escalation thresholds, with ${count24h} related movements suggesting staged placement behavior.`;
    case "Velocity Anomaly":
      return `The case recorded a velocity score of ${velocity}, materially above the customer's baseline for ${channel.toLowerCase()} activity.`;
    case "High-risk Jurisdiction":
      return `Transaction activity reflects exposure to ${location}, which elevated geographic risk within the monitoring window.`;
    case "Multi-account Pattern":
      return `Linked account behavior indicates possible fund dispersion across related counterparties and repeated beneficiary routing.`;
    case "Moderate Deviation":
      return `Observed turnover and transaction values show a moderate but notable variance from prior customer activity.`;
    case "Frequency Anomaly":
      return `Event frequency accelerated to ${count24h} records in the review period, exceeding expected daily behavior.`;
    case "Counterparty Drift":
      return `The customer interacted with a broader counterparty pattern than the established KYC profile normally supports.`;
    case "Minimal Flags":
      return `Only limited deviations were observed, with no single factor independently breaching escalation thresholds.`;
    case "Routine Monitoring":
      return `The case remains traceable and low-complexity, but retained for governance-grade monitoring continuity.`;
    default:
      return `Scenario review identified rule-based behavior requiring analyst visibility.`;
  }
}

function buildRules(sar: any): RuleResult[] {
  const risk = riskLabel(Number(sar.score || 0));
  const rules = risk === "HIGH" ? HIGH_RISK_RULES : risk === "MEDIUM" ? MEDIUM_RISK_RULES : LOW_RISK_RULES;
  const baseMin = risk === "HIGH" ? 84 : risk === "MEDIUM" ? 72 : 61;

  return rules.map((name, index) => ({
    name,
    description: buildRuleDescription(name, sar),
    confidence: clamp(baseMin + index * randomInt(3, 6) + randomInt(0, 4), 60, 99),
  }));
}

function buildTimeline(sar: any) {
  const now = new Date();
  const base = new Date(now);
  base.setHours(base.getHours() - randomInt(8, 30));

  const steps = [
    "Alert Generated",
    "Case Created",
    "Assigned to Analyst",
    "Review Started",
    "SAR Generated",
  ];

  return steps.map((step, index) => {
    const entry = new Date(base);
    entry.setMinutes(base.getMinutes() + index * randomInt(42, 88));
    return {
      step,
      time: entry.toISOString(),
    };
  });
}

function extractKeywords(prompt: string, sar: any) {
  const lowered = prompt.toLowerCase();
  const matched = KNOWN_KEYWORDS.filter((keyword) => lowered.includes(keyword));
  const transaction = sar.transaction || {};

  if (transaction.payment_channel === "Crypto" && !matched.includes("crypto")) matched.push("crypto");
  if ((transaction.velocity_score || 0) >= 70 && !matched.includes("velocity")) matched.push("velocity");
  if ((transaction.geo_anomaly_score || 0) >= 60 && !matched.includes("geographic")) matched.push("geographic");
  if (riskLabel(Number(sar.score || 0)) === "HIGH" && !matched.includes("structuring")) matched.push("structuring");

  return matched.slice(0, 4);
}

function buildContext(sar: any, summary: AuditTrail["summary"], rules: RuleResult[]) {
  const transaction = sar.transaction || {};
  return [
    `Case ${sar.id} concerns ${sar.name} (${transaction.kyc || "KYC linked"}) with risk score ${sar.score}.`,
    `Reviewed activity spans ${summary.transactions} transactions totaling ${summary.total_amount} during ${summary.date_range}.`,
    `Primary transaction signature: ${transaction.transaction_type || "Account activity"} via ${transaction.payment_channel || "standard channel"} in ${transaction.location || "recorded location"}.`,
    `Key rule hits: ${rules.map((rule) => `${rule.name} ${rule.confidence}%`).join(", ")}.`,
  ].join(" ");
}

function buildAiOutput(prompt: string, sar: any, summary: AuditTrail["summary"], keywords: string[]) {
  const risk = riskLabel(Number(sar.score || 0)).toLowerCase();
  const transaction = sar.transaction || {};
  const keywordText = keywords.length > 0 ? keywords.join(", ") : "risk concentration";
  const channel = transaction.payment_channel || "the monitored channel";
  const location = transaction.location || "the observed geography";

  return [
    `AI assessment generated from prompt "${prompt}" determined that this ${risk}-risk case reflects ${keywordText} indicators across ${summary.transactions} reviewed transactions.`,
    `The activity centered on ${channel.toLowerCase()} usage by ${sar.name}, with aggregate turnover of ${summary.total_amount} and notable pressure from behavior linked to ${location}.`,
    `Based on the rule stack and transaction profile, the case supports a suspicious activity narrative with traceable evidence, analyst review continuity, and a documented rationale for SAR escalation.`,
  ].join(" ");
}

function buildSentenceExplainability(output: string, rules: RuleResult[]) {
  const sentences = output
    .split(/(?<=[.])\s+/)
    .map((sentence) => sentence.trim())
    .filter(Boolean);

  return sentences.map((sentence, index) => {
    const linkedRule = rules[index % rules.length];
    return {
      sentence,
      confidence: clamp(linkedRule.confidence - randomInt(0, 7), 58, 99),
      rationale: `Supported primarily by ${linkedRule.name} and the underlying transaction summary.`,
    };
  });
}

function readHumanEdit(caseId: string, aiOriginal: string) {
  try {
    const stored = localStorage.getItem(`audit_${caseId}`);
    if (!stored) return aiOriginal;
    const parsed = JSON.parse(stored);
    return parsed?.human_edited || aiOriginal;
  } catch {
    return aiOriginal;
  }
}

export function getStoredAuditTrails(): AuditTrail[] {
  try {
    return JSON.parse(localStorage.getItem(AUDIT_TRAILS_KEY) || "[]");
  } catch {
    return [];
  }
}

export function saveAuditTrail(trail: AuditTrail) {
  const existing = getStoredAuditTrails();
  const next = [trail, ...existing.filter((item) => item.case_id !== trail.case_id)];
  localStorage.setItem(AUDIT_TRAILS_KEY, JSON.stringify(next));
  localStorage.setItem(
    `audit_${trail.case_id}`,
    JSON.stringify({
      case_id: trail.case_id,
      human_edited: trail.narrative.human_edited,
      updated_at: trail.updated_at,
    }),
  );
  window.dispatchEvent(new Event("audit-trails-updated"));
}

export function generateAuditTrail(sar: any, prompt?: string): AuditTrail {
  const safePrompt = prompt?.trim() || `Generate SAR narrative for ${riskLabel(Number(sar.score || 0)).toLowerCase()}-risk ${sar.transaction?.transaction_type?.toLowerCase() || "activity"} case`;
  const summary = buildSummary(sar);
  const rules = buildRules(sar);
  const keywords = extractKeywords(safePrompt, sar);
  const context = buildContext(sar, summary, rules);
  const output = buildAiOutput(safePrompt, sar, summary, keywords);
  const aiOriginal = output;

  return {
    case_id: sar.id,
    customer: sar.name,
    risk_score: sar.score,
    status: "review",
    transaction_summary: buildTransactionSummary(sar),
    kyc_id: sar.transaction?.kyc,
    summary,
    rules,
    timeline: buildTimeline(sar),
    ai_trace: {
      prompt: safePrompt,
      context,
      output,
      keywords,
    },
    sentence_explainability: buildSentenceExplainability(output, rules),
    narrative: {
      ai_original: aiOriginal,
      human_edited: readHumanEdit(sar.id, aiOriginal),
    },
    updated_at: new Date().toISOString(),
  };
}

export type { AuditTrail };
