const introVariants = [
  "This report evaluates transactional behavior for account linked with transaction",
  "This suspicious activity report reviews payment behavior associated with transaction",
  "This case assessment examines the financial activity tied to transaction",
];

const highRiskVariants = [
  "The transaction presents a concentrated risk signature driven by elevated velocity, anomaly signals, and unusually dense activity in a compressed period.",
  "Observed behavior is materially inconsistent with expected customer conduct and indicates a suspicious movement pattern requiring immediate escalation.",
  "The combined fraud indicators point to an elevated laundering risk, particularly across speed, geography, and channel exposure.",
];

const mediumRiskVariants = [
  "The activity shows moderate irregularity and deserves analyst review before closure.",
  "The transaction profile is not conclusively illicit, but several indicators exceed ordinary customer behavior.",
  "The observed pattern reflects emerging risk that should remain under analyst supervision.",
];

const lowRiskVariants = [
  "The transaction pattern appears stable and remains largely consistent with ordinary customer behavior.",
  "Current indicators show a low-risk profile with no material anomaly concentration.",
  "The activity remains within expected bounds and does not exhibit a strong suspicious signature.",
];

const highConclusions = [
  "This case should be escalated for immediate investigation and SAR filing consideration.",
  "The pattern meets the threshold for urgent compliance review and probable suspicious activity escalation.",
  "Given the overall risk concentration, the activity warrants prompt investigative action.",
];

const mediumConclusions = [
  "This case should remain under analyst review with enhanced monitoring.",
  "The account should be reviewed manually before any decision to close or escalate.",
  "The observed pattern supports a controlled review workflow rather than immediate closure.",
];

const lowConclusions = [
  "The transaction may remain under routine monitoring.",
  "No immediate escalation is indicated based on the present evidence.",
  "Standard surveillance is sufficient at this time.",
];

function pickVariant(list, key) {
  let hash = 0;
  for (let index = 0; index < key.length; index += 1) {
    hash = (hash * 31 + key.charCodeAt(index)) % 2147483647;
  }
  return list[Math.abs(hash) % list.length];
}

function formatNgn(amount) {
  return new Intl.NumberFormat("en-NG", {
    style: "currency",
    currency: "NGN",
    maximumFractionDigits: 0,
  }).format(amount);
}

export function calculateRisk(txn) {
  let score = 0;

  if (txn.amount_ngn > 500000) score += 20;
  if (txn.velocity_score > 70) score += 20;
  if (txn.geo_anomaly_score > 60) score += 15;
  if (txn.txn_count_last_24h > 50) score += 15;
  if (txn.merchant_fraud_rate > 0.5) score += 10;
  if (txn.channel_risk_score > 0.6) score += 10;
  if (txn.is_device_shared) score += 5;
  if (txn.is_ip_shared) score += 5;

  return score;
}

export function classify(score) {
  if (score > 70) return "HIGH";
  if (score > 40) return "MEDIUM";
  return "LOW";
}

function buildRiskSignals(txn, riskLevel) {
  const signals = [
    `Velocity score registered at ${txn.velocity_score}`,
    `24-hour activity count reached ${txn.txn_count_last_24h} transactions`,
    `Spending deviation measured ${txn.spending_deviation_score.toFixed(1)} against baseline`,
  ];

  if (riskLevel === "HIGH") {
    signals.push(`Geographic anomaly score rose to ${txn.geo_anomaly_score}`);
    signals.push(`Merchant fraud rate of ${(txn.merchant_fraud_rate * 100).toFixed(0)}% exceeds tolerance`);
    signals.push("The overall pattern suggests high velocity, anomaly concentration, and suspicious fund movement");
  } else if (riskLevel === "MEDIUM") {
    signals.push(`Channel risk score of ${(txn.channel_risk_score * 100).toFixed(0)}% indicates moderate exposure`);
    signals.push("Pattern variation is meaningful but not yet conclusive");
  } else {
    signals.push("Observed activity remains stable with no material anomaly cluster");
  }

  if (txn.is_device_shared) {
    signals.push("Shared-device access was detected during the review window");
  }

  if (txn.is_ip_shared) {
    signals.push(`Network overlap was identified through IP address ${txn.ip_address}`);
  }

  return signals;
}

function buildStatus(riskLevel) {
  if (riskLevel === "HIGH") return "Under Review";
  if (riskLevel === "MEDIUM") return "Review";
  return "Approved";
}

function buildCryptoSection(txn) {
  if (txn.payment_channel !== "Crypto" && txn.channel_risk_score <= 0.8) {
    return [
      "No concentrated cryptocurrency risk was identified in this event.",
      "Channel exposure remains outside the threshold normally associated with digital-asset escalation.",
    ].join("\n");
  }

  return [
    "The transaction shows exposure to digital asset systems.",
    "Indicators suggest potential wallet transfers and anonymization risks.",
    `Payment channel ${txn.payment_channel} and channel risk score ${(txn.channel_risk_score * 100).toFixed(0)}% reinforce the crypto-linked alert profile.`,
  ].join("\n");
}

export default function generateSAR(txn) {
  const riskScore = calculateRisk(txn);
  const riskLevel = classify(riskScore);
  const now = new Date().toLocaleString();
  const uniqueKey = `${txn.transaction_id}-${txn.device_hash}`;

  const introLine = `${pickVariant(introVariants, uniqueKey)} ${txn.transaction_id}.`;
  const behavioralSummary = riskLevel === "HIGH"
    ? pickVariant(highRiskVariants, uniqueKey)
    : riskLevel === "MEDIUM"
      ? pickVariant(mediumRiskVariants, uniqueKey)
      : pickVariant(lowRiskVariants, uniqueKey);
  const conclusionLine = riskLevel === "HIGH"
    ? pickVariant(highConclusions, uniqueKey)
    : riskLevel === "MEDIUM"
      ? pickVariant(mediumConclusions, uniqueKey)
      : pickVariant(lowConclusions, uniqueKey);

  const overviewLines = [
    `Amount: ${formatNgn(txn.amount_ngn)}`,
    `Transaction Type: ${txn.transaction_type}`,
    `Channel: ${txn.payment_channel}`,
    `Merchant Category: ${txn.merchant_category}`,
    `Location: ${txn.location}`,
    `Device: ${txn.device_used}`,
  ];

  const behaviorLines = [
    `Velocity Score: ${txn.velocity_score}`,
    `Geographic Anomaly Score: ${txn.geo_anomaly_score}`,
    `Spending Deviation Score: ${txn.spending_deviation_score.toFixed(1)}`,
    `Frequency: ${txn.txn_count_last_24h} transactions in the last 24 hours`,
    `Transactions in Last Hour: ${txn.txn_count_last_1h}`,
    `Merchant Fraud Rate: ${(txn.merchant_fraud_rate * 100).toFixed(0)}%`,
    `Persona Fraud Risk: ${(txn.persona_fraud_risk * 100).toFixed(0)}%`,
    `Location Fraud Risk: ${(txn.location_fraud_risk * 100).toFixed(0)}%`,
  ];

  const riskLines = buildRiskSignals(txn, riskLevel);
  const cryptoLines = buildCryptoSection(txn);

  const text = [
    "SUSPICIOUS ACTIVITY REPORT",
    "",
    `Generated: ${now}`,
    `Risk Level: ${riskLevel}`,
    `Risk Score: ${riskScore}`,
    "",
    "--------------------------------------------------",
    "INTRODUCTION",
    "--------------------------------------------------",
    introLine,
    `Customer account ${txn.account} was accessed from IP ${txn.ip_address} using device hash ${txn.device_hash}.`,
    "",
    "--------------------------------------------------",
    "TRANSACTION OVERVIEW",
    "--------------------------------------------------",
    ...overviewLines.map((line) => `- ${line}`),
    "",
    "--------------------------------------------------",
    "BEHAVIORAL ANALYSIS",
    "--------------------------------------------------",
    behavioralSummary,
    ...behaviorLines.map((line) => `- ${line}`),
    "",
    "--------------------------------------------------",
    "RISK INDICATORS",
    "--------------------------------------------------",
    ...riskLines.map((line) => `- ${line}`),
    "",
    "--------------------------------------------------",
    "CRYPTO ANALYSIS",
    "--------------------------------------------------",
    cryptoLines,
    "",
    "--------------------------------------------------",
    "CONCLUSION",
    "--------------------------------------------------",
    conclusionLine,
  ].join("\n");

  return {
    id: `SAR-${txn.transaction_id}`,
    name: txn.name,
    account: txn.account,
    amount: txn.amount_ngn,
    risk: riskLevel,
    score: riskScore,
    status: buildStatus(riskLevel),
    timestamp: now,
    text,
    transaction: txn,
  };
}
