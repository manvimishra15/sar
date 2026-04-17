export interface Case {
  id: string;
  caseNumber: string;
  customerName: string;
  customerId: string;
  status: "open" | "under_review" | "escalated" | "closed";
  riskLevel: "high" | "medium" | "low";
  assignedTo: string;
  createdAt: string;
  updatedAt: string;
  type: string;
  totalAmount: number;
  transactionCount: number;
  summary: string;
}

export interface Transaction {
  id: string;
  caseId: string;
  date: string;
  type: string;
  amount: number;
  currency: string;
  fromAccount: string;
  toAccount: string;
  description: string;
  riskFlag: boolean;
  flagReason?: string;
}

export interface Alert {
  id: string;
  caseId: string;
  severity: "critical" | "high" | "medium" | "low";
  type: string;
  description: string;
  createdAt: string;
  status: "new" | "acknowledged" | "resolved";
  tags: string[];
}

export interface SARReport {
  id: string;
  caseId: string;
  caseNumber: string;
  customerName: string;
  status: "draft" | "review" | "approved" | "filed";
  riskScore: number;
  createdAt: string;
  updatedAt: string;
  filedBy?: string;
  account?: string;
  narrative: SARNarrative;
}

export interface SARNarrative {
  introduction: string;
  customerProfile: string;
  transactionAnalysis: string;
  suspiciousIndicators: string;
  conclusion: string;
}

export interface AuditEntry {
  id: string;
  reportId: string;
  timestamp: string;
  action: string;
  actor: string;
  actorType: "human" | "ai";
  details: string;
  section?: string;
}

export interface AuditTrace {
  reportId: string;
  caseId: string;
  inputData: {
    transactionCount: number;
    totalAmount: number;
    dateRange: string;
    rulesTriggered: string[];
  };
  ruleDetection: {
    rule: string;
    confidence: number;
    evidence: string;
  }[];
  aiGeneration: {
    prompt: string;
    context: string;
    output: string;
    model: string;
    timestamp: string;
  };
  sentenceExplainability: {
    sentence: string;
    source: string;
    confidence: number;
    dataPoints: string[];
  }[];
  timeline: AuditEntry[];
  humanEdits: { original: string; edited: string; editor: string; timestamp: string }[];
}

// Mock Cases
export const mockCases: Case[] = [
  {
    id: "c1",
    caseNumber: "SAR-2024-001",
    customerName: "Meridian Holdings LLC",
    customerId: "CUS-88421",
    status: "under_review",
    riskLevel: "high",
    assignedTo: "Sarah Chen",
    createdAt: "2024-01-15T10:30:00Z",
    updatedAt: "2024-01-18T14:22:00Z",
    type: "Structuring",
    totalAmount: 847500,
    transactionCount: 34,
    summary: "Multiple cash deposits just below $10,000 threshold across 5 branches over 3 weeks.",
  },
  {
    id: "c2",
    caseNumber: "SAR-2024-002",
    customerName: "Atlas Import-Export Co",
    customerId: "CUS-76215",
    status: "open",
    riskLevel: "high",
    assignedTo: "Michael Torres",
    createdAt: "2024-01-20T08:15:00Z",
    updatedAt: "2024-01-22T11:30:00Z",
    type: "Layering",
    totalAmount: 2340000,
    transactionCount: 18,
    summary: "Complex wire transfer patterns through multiple shell companies in high-risk jurisdictions.",
  },
  {
    id: "c3",
    caseNumber: "SAR-2024-003",
    customerName: "James Whitmore",
    customerId: "CUS-93102",
    status: "escalated",
    riskLevel: "medium",
    assignedTo: "Lisa Park",
    createdAt: "2024-02-01T09:45:00Z",
    updatedAt: "2024-02-05T16:10:00Z",
    type: "Unusual Activity",
    totalAmount: 125000,
    transactionCount: 8,
    summary: "Sudden high-value transactions inconsistent with customer profile and stated income.",
  },
  {
    id: "c4",
    caseNumber: "SAR-2024-004",
    customerName: "Pinnacle Ventures Inc",
    customerId: "CUS-61884",
    status: "open",
    riskLevel: "medium",
    assignedTo: "David Kim",
    createdAt: "2024-02-10T13:20:00Z",
    updatedAt: "2024-02-12T09:55:00Z",
    type: "Rapid Movement",
    totalAmount: 560000,
    transactionCount: 22,
    summary: "Funds received and transferred out within 24 hours across multiple accounts.",
  },
  {
    id: "c5",
    caseNumber: "SAR-2024-005",
    customerName: "Elena Rodriguez",
    customerId: "CUS-44219",
    status: "closed",
    riskLevel: "low",
    assignedTo: "Sarah Chen",
    createdAt: "2024-02-15T11:00:00Z",
    updatedAt: "2024-02-20T17:30:00Z",
    type: "Third-Party Transfers",
    totalAmount: 45000,
    transactionCount: 6,
    summary: "Multiple third-party transfers to unrelated individuals. Cleared after review.",
  },
  {
    id: "c6",
    caseNumber: "SAR-2024-006",
    customerName: "Oceanic Trading Group",
    customerId: "CUS-55723",
    status: "under_review",
    riskLevel: "high",
    assignedTo: "Michael Torres",
    createdAt: "2024-03-01T07:30:00Z",
    updatedAt: "2024-03-04T12:15:00Z",
    type: "Trade-Based Laundering",
    totalAmount: 4200000,
    transactionCount: 45,
    summary: "Overvalued invoices for commodity imports with discrepancies in shipping records.",
  },
];

// Mock Transactions
export const mockTransactions: Transaction[] = [
  { id: "t1", caseId: "c1", date: "2024-01-03", type: "Cash Deposit", amount: 9800, currency: "USD", fromAccount: "Cash", toAccount: "ACC-8842-01", description: "Branch deposit - Downtown", riskFlag: true, flagReason: "Just below CTR threshold" },
  { id: "t2", caseId: "c1", date: "2024-01-04", type: "Cash Deposit", amount: 9500, currency: "USD", fromAccount: "Cash", toAccount: "ACC-8842-01", description: "Branch deposit - Midtown", riskFlag: true, flagReason: "Just below CTR threshold" },
  { id: "t3", caseId: "c1", date: "2024-01-05", type: "Cash Deposit", amount: 9900, currency: "USD", fromAccount: "Cash", toAccount: "ACC-8842-02", description: "Branch deposit - Westside", riskFlag: true, flagReason: "Just below CTR threshold" },
  { id: "t4", caseId: "c1", date: "2024-01-08", type: "Wire Transfer", amount: 28000, currency: "USD", fromAccount: "ACC-8842-01", toAccount: "EXT-771204", description: "Wire to offshore account", riskFlag: true, flagReason: "High-risk jurisdiction" },
  { id: "t5", caseId: "c1", date: "2024-01-10", type: "Cash Deposit", amount: 9700, currency: "USD", fromAccount: "Cash", toAccount: "ACC-8842-03", description: "Branch deposit - East End", riskFlag: true, flagReason: "Pattern detected" },
  { id: "t6", caseId: "c2", date: "2024-01-18", type: "Wire Transfer", amount: 500000, currency: "USD", fromAccount: "ACC-7621-01", toAccount: "SHELL-001", description: "Transfer to Bahamas entity", riskFlag: true, flagReason: "Shell company" },
  { id: "t7", caseId: "c2", date: "2024-01-19", type: "Wire Transfer", amount: 500000, currency: "USD", fromAccount: "SHELL-001", toAccount: "SHELL-002", description: "Inter-company transfer", riskFlag: true, flagReason: "Layering pattern" },
  { id: "t8", caseId: "c2", date: "2024-01-20", type: "Wire Transfer", amount: 490000, currency: "USD", fromAccount: "SHELL-002", toAccount: "ACC-FINAL", description: "Final destination account", riskFlag: true, flagReason: "Rapid movement" },
  { id: "t9", caseId: "c3", date: "2024-01-28", type: "Wire Transfer", amount: 75000, currency: "USD", fromAccount: "EXT-UNKNOWN", toAccount: "ACC-9310-01", description: "Incoming international wire", riskFlag: true, flagReason: "Inconsistent with profile" },
  { id: "t10", caseId: "c3", date: "2024-01-30", type: "Check Deposit", amount: 50000, currency: "USD", fromAccount: "Third Party", toAccount: "ACC-9310-01", description: "Third-party check", riskFlag: false },
];

// Mock Alerts
export const mockAlerts: Alert[] = [
  { id: "a1", caseId: "c1", severity: "critical", type: "Structuring", description: "34 cash deposits below $10,000 CTR threshold detected across multiple branches", createdAt: "2024-01-15T10:30:00Z", status: "acknowledged", tags: ["structuring", "cash", "multi-branch"] },
  { id: "a2", caseId: "c2", severity: "critical", type: "Layering", description: "Complex wire transfer chain through 3 shell companies in Bahamas and Cayman Islands", createdAt: "2024-01-20T08:15:00Z", status: "new", tags: ["layering", "shell-company", "offshore"] },
  { id: "a3", caseId: "c3", severity: "high", type: "Unusual Activity", description: "Wire transfer 5x larger than historical average for this customer profile", createdAt: "2024-02-01T09:45:00Z", status: "acknowledged", tags: ["unusual-activity", "profile-mismatch"] },
  { id: "a4", caseId: "c4", severity: "high", type: "Rapid Movement", description: "Funds deposited and withdrawn within 24 hours across 4 accounts", createdAt: "2024-02-10T13:20:00Z", status: "new", tags: ["rapid-movement", "multi-account"] },
  { id: "a5", caseId: "c6", severity: "critical", type: "Trade-Based Laundering", description: "Invoice amounts exceed fair market value by 300% for declared commodities", createdAt: "2024-03-01T07:30:00Z", status: "new", tags: ["trade-based", "over-invoicing", "commodities"] },
  { id: "a6", caseId: "c1", severity: "medium", type: "Velocity", description: "Deposit frequency increased 400% compared to prior 6-month average", createdAt: "2024-01-16T14:00:00Z", status: "resolved", tags: ["velocity", "pattern-change"] },
  { id: "a7", caseId: "c5", severity: "low", type: "Third-Party", description: "Multiple transfers to unrelated individuals not previously seen", createdAt: "2024-02-15T11:00:00Z", status: "resolved", tags: ["third-party", "new-recipients"] },
];

// Mock SAR Reports
export const mockReports: SARReport[] = [
  {
    id: "r1",
    caseId: "c1",
    caseNumber: "SAR-2024-001",
    customerName: "Meridian Holdings LLC",
    status: "review",
    riskScore: 92,
    createdAt: "2024-01-18T14:00:00Z",
    updatedAt: "2024-01-19T10:30:00Z",
    narrative: {
      introduction: "This Suspicious Activity Report is filed regarding Meridian Holdings LLC (Customer ID: CUS-88421), a Delaware-registered limited liability company that has maintained accounts with the institution since March 2022. The activity described herein occurred between January 3, 2024 and January 15, 2024.",
      customerProfile: "Meridian Holdings LLC is registered as a consulting firm with stated annual revenue of $500,000. The company's beneficial owner is Robert J. Caldwell, who opened the accounts citing domestic business operations. The customer maintains three checking accounts across multiple branches. Historical transaction patterns show average monthly deposits of $15,000-$20,000, primarily via ACH and check deposits.",
      transactionAnalysis: "Between January 3 and January 15, 2024, 34 cash deposits totaling $847,500 were made across 5 branch locations. Individual deposit amounts ranged from $8,200 to $9,900, all falling below the $10,000 Currency Transaction Report (CTR) threshold. Deposits were made at different branches, often on consecutive business days. On January 8, a wire transfer of $28,000 was initiated to an account held at a financial institution in the Cayman Islands.",
      suspiciousIndicators: "The following indicators of suspicious activity were identified: (1) Structured cash deposits deliberately kept below the $10,000 CTR reporting threshold; (2) Use of multiple branch locations to avoid detection; (3) Deposit amounts and frequency inconsistent with stated business type and historical patterns; (4) Subsequent wire transfer to a high-risk jurisdiction; (5) Total deposit volume represents a 4,200% increase over the prior 6-month average.",
      conclusion: "Based on the analysis of transaction patterns, the deliberate structuring of deposits below the CTR threshold, and the subsequent movement of funds to a high-risk jurisdiction, this activity is being reported as suspicious. The institution recommends continued monitoring and potential account restrictions pending further investigation.",
    },
  },
  {
    id: "r2",
    caseId: "c2",
    caseNumber: "SAR-2024-002",
    customerName: "Atlas Import-Export Co",
    status: "draft",
    riskScore: 88,
    createdAt: "2024-01-22T11:00:00Z",
    updatedAt: "2024-01-22T11:00:00Z",
    narrative: {
      introduction: "This SAR pertains to Atlas Import-Export Co (CUS-76215), flagged for complex layering activity involving multiple shell entities across high-risk jurisdictions.",
      customerProfile: "Atlas Import-Export Co is a Florida-registered corporation engaged in international trade. The company was established in 2021 with stated revenue of $3M annually. The beneficial owner is Marcus Chen, a dual US-Singapore citizen.",
      transactionAnalysis: "18 wire transfers totaling $2,340,000 were traced through a chain of three shell companies registered in the Bahamas and Cayman Islands. Funds moved rapidly between entities with minimal holding periods.",
      suspiciousIndicators: "Key indicators include: (1) Use of shell companies with no apparent business purpose; (2) Rapid fund movement through multiple jurisdictions; (3) Transaction amounts inconsistent with trade documentation; (4) Circular fund flows returning to related accounts.",
      conclusion: "The layering pattern and use of offshore shell companies strongly suggest money laundering activity. Immediate escalation recommended.",
    },
  },
  {
    id: "r3",
    caseId: "c5",
    caseNumber: "SAR-2024-005",
    customerName: "Elena Rodriguez",
    status: "filed",
    riskScore: 35,
    createdAt: "2024-02-18T09:00:00Z",
    updatedAt: "2024-02-20T17:30:00Z",
    filedBy: "Sarah Chen",
    narrative: {
      introduction: "This report documents the review of third-party transfer activity associated with Elena Rodriguez (CUS-44219).",
      customerProfile: "Elena Rodriguez is an individual account holder since 2019 with a consistent financial profile. Employment verified as a marketing director with annual income of $95,000.",
      transactionAnalysis: "6 transfers totaling $45,000 were made to 4 different individuals over a 2-week period. Amounts ranged from $5,000 to $12,000.",
      suspiciousIndicators: "Initial flags included transfers to previously unseen recipients and aggregate volume above normal patterns. Upon review, customer provided documentation showing these were related to a family real estate transaction.",
      conclusion: "After review, the activity was determined to be consistent with the customer's explanation. Case closed with no further action required.",
    },
  },
];

// Mock Audit Trail
export const mockAuditTraces: AuditTrace[] = [
  {
    reportId: "r1",
    caseId: "c1",
    inputData: {
      transactionCount: 34,
      totalAmount: 847500,
      dateRange: "Jan 3 - Jan 15, 2024",
      rulesTriggered: ["Structuring Detection", "CTR Threshold Avoidance", "Multi-Branch Pattern", "Velocity Anomaly", "High-Risk Jurisdiction Transfer"],
    },
    ruleDetection: [
      { rule: "Structuring Detection", confidence: 0.96, evidence: "34 deposits below $10,000 threshold across 5 branches" },
      { rule: "CTR Threshold Avoidance", confidence: 0.94, evidence: "All deposit amounts between $8,200 and $9,900" },
      { rule: "Multi-Branch Pattern", confidence: 0.91, evidence: "5 different branch locations used within 12 days" },
      { rule: "Velocity Anomaly", confidence: 0.89, evidence: "4,200% increase in deposit volume vs 6-month average" },
      { rule: "High-Risk Jurisdiction", confidence: 0.85, evidence: "Wire transfer to Cayman Islands account" },
    ],
    aiGeneration: {
      prompt: "Generate a SAR narrative for case SAR-2024-001 involving Meridian Holdings LLC. The subject engaged in structured cash deposits below the $10,000 CTR threshold across multiple branches, followed by wire transfers to high-risk jurisdictions. Include all relevant transaction details, risk indicators, and regulatory context.",
      context: "Customer: Meridian Holdings LLC (CUS-88421), Delaware LLC, consulting firm. Beneficial owner: Robert J. Caldwell. 3 checking accounts. Historical avg: $15-20K/month. Alert period: Jan 3-15, 2024. 34 cash deposits totaling $847,500. Wire transfer of $28,000 to Cayman Islands. Rules triggered: Structuring, CTR avoidance, multi-branch, velocity anomaly, high-risk jurisdiction.",
      output: "The AI-generated narrative covered all 5 sections with detailed transaction analysis and regulatory references.",
      model: "SAR-Generator v2.1",
      timestamp: "2024-01-18T14:00:00Z",
    },
    sentenceExplainability: [
      { sentence: "34 cash deposits totaling $847,500 were made across 5 branch locations.", source: "Transaction Database", confidence: 0.99, dataPoints: ["Transaction count: 34", "Sum: $847,500", "Unique branches: 5"] },
      { sentence: "Individual deposit amounts ranged from $8,200 to $9,900, all falling below the $10,000 CTR threshold.", source: "Transaction Analysis Engine", confidence: 0.98, dataPoints: ["Min deposit: $8,200", "Max deposit: $9,900", "CTR threshold: $10,000"] },
      { sentence: "Total deposit volume represents a 4,200% increase over the prior 6-month average.", source: "Behavioral Analytics", confidence: 0.95, dataPoints: ["Current period: $847,500", "6-month avg: $20,000/month", "Increase: 4,200%"] },
      { sentence: "A wire transfer of $28,000 was initiated to an account held at a financial institution in the Cayman Islands.", source: "Wire Transfer Records", confidence: 0.99, dataPoints: ["Amount: $28,000", "Destination: Cayman Islands", "Date: Jan 8, 2024"] },
    ],
    timeline: [
      { id: "ae1", reportId: "r1", timestamp: "2024-01-15T10:30:00Z", action: "Alert Generated", actor: "System", actorType: "ai", details: "Structuring detection rule triggered for Meridian Holdings LLC" },
      { id: "ae2", reportId: "r1", timestamp: "2024-01-15T11:00:00Z", action: "Case Created", actor: "System", actorType: "ai", details: "Case SAR-2024-001 auto-created from alert aggregation" },
      { id: "ae3", reportId: "r1", timestamp: "2024-01-15T14:30:00Z", action: "Case Assigned", actor: "Sarah Chen", actorType: "human", details: "Case assigned to Senior AML Analyst Sarah Chen" },
      { id: "ae4", reportId: "r1", timestamp: "2024-01-16T09:00:00Z", action: "Review Started", actor: "Sarah Chen", actorType: "human", details: "Manual review of transaction patterns initiated" },
      { id: "ae5", reportId: "r1", timestamp: "2024-01-17T15:00:00Z", action: "Additional Data Requested", actor: "Sarah Chen", actorType: "human", details: "Requested branch surveillance footage and teller notes" },
      { id: "ae6", reportId: "r1", timestamp: "2024-01-18T14:00:00Z", action: "SAR Narrative Generated", actor: "AI Engine", actorType: "ai", details: "AI-generated SAR narrative created using SAR-Generator v2.1" },
      { id: "ae7", reportId: "r1", timestamp: "2024-01-18T16:00:00Z", action: "Narrative Edited", actor: "Sarah Chen", actorType: "human", details: "Manual edits to conclusion section for regulatory precision", section: "conclusion" },
      { id: "ae8", reportId: "r1", timestamp: "2024-01-19T10:00:00Z", action: "Submitted for Review", actor: "Sarah Chen", actorType: "human", details: "SAR submitted to Compliance Officer for approval" },
    ],
    humanEdits: [
      {
        original: "Based on the analysis, this activity appears suspicious and warrants further investigation.",
        edited: "Based on the analysis of transaction patterns, the deliberate structuring of deposits below the CTR threshold, and the subsequent movement of funds to a high-risk jurisdiction, this activity is being reported as suspicious.",
        editor: "Sarah Chen",
        timestamp: "2024-01-18T16:00:00Z",
      },
    ],
  },
];

// Analytics data
export const monthlyRiskData = [
  { month: "Jul", high: 12, medium: 24, low: 45 },
  { month: "Aug", high: 15, medium: 22, low: 38 },
  { month: "Sep", high: 18, medium: 28, low: 42 },
  { month: "Oct", high: 14, medium: 31, low: 50 },
  { month: "Nov", high: 20, medium: 26, low: 44 },
  { month: "Dec", high: 22, medium: 30, low: 48 },
  { month: "Jan", high: 25, medium: 34, low: 41 },
  { month: "Feb", high: 19, medium: 29, low: 46 },
  { month: "Mar", high: 28, medium: 32, low: 39 },
];

export const caseVolumeData = [
  { month: "Jul", cases: 81, sars: 12 },
  { month: "Aug", cases: 75, sars: 15 },
  { month: "Sep", cases: 88, sars: 18 },
  { month: "Oct", cases: 95, sars: 14 },
  { month: "Nov", cases: 90, sars: 20 },
  { month: "Dec", cases: 100, sars: 22 },
  { month: "Jan", cases: 100, sars: 25 },
  { month: "Feb", cases: 94, sars: 19 },
  { month: "Mar", cases: 99, sars: 28 },
];

export const typologyDistribution = [
  { name: "Structuring", value: 35 },
  { name: "Layering", value: 25 },
  { name: "Trade-Based", value: 15 },
  { name: "Rapid Movement", value: 12 },
  { name: "Unusual Activity", value: 8 },
  { name: "Third-Party", value: 5 },
];

