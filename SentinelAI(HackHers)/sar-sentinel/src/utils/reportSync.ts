const REPORTS_KEY = "reports";

type ReportRecord = any;

function normalizeRisk(risk: string) {
  const value = String(risk || "LOW").toUpperCase();
  if (value === "HIGH" || value === "MEDIUM" || value === "LOW") return value;
  return "LOW";
}

function normalizeStatus(status: string) {
  const value = String(status || "").toLowerCase().replace(/\s+/g, "_");
  if (value === "approved") return "closed";
  if (value === "review") return "under_review";
  if (value === "under_review") return "under_review";
  if (value === "filed") return "closed";
  if (value === "draft") return "open";
  if (value === "resolved") return "closed";
  if (value === "closed") return "closed";
  if (value === "escalated") return "escalated";
  return "under_review";
}

function inferType(report: ReportRecord) {
  const text = String(report?.text || "").toLowerCase();
  if (text.includes("structuring")) return "Structuring";
  if (text.includes("layering")) return "Layering";
  if (text.includes("crypto")) return "Crypto";
  if (text.includes("velocity")) return "Velocity";
  return "Suspicious Activity";
}

function buildSummary(report: ReportRecord) {
  const transaction = report?.transaction || {};
  return [
    transaction.transaction_type || "Transaction activity reviewed",
    transaction.payment_channel ? `via ${transaction.payment_channel}` : null,
    transaction.location ? `in ${transaction.location}` : null,
  ].filter(Boolean).join(" ");
}

export function getStoredReports(): ReportRecord[] {
  try {
    const stored = JSON.parse(localStorage.getItem(REPORTS_KEY) || "[]");
    return Array.isArray(stored) ? stored : [];
  } catch {
    return [];
  }
}

export function getReportStats(reports: ReportRecord[]) {
  const high = reports.filter((report) => normalizeRisk(report.risk) === "HIGH").length;
  const medium = reports.filter((report) => normalizeRisk(report.risk) === "MEDIUM").length;
  const low = reports.filter((report) => normalizeRisk(report.risk) === "LOW").length;

  return {
    high,
    medium,
    low,
    pendingAlerts: high + medium,
    chartData: [
      { name: "High", value: high, fill: "var(--color-high)" },
      { name: "Medium", value: medium, fill: "var(--color-medium)" },
      { name: "Low", value: low, fill: "var(--color-low)" },
    ],
  };
}

export function getRecentReports(reports: ReportRecord[]) {
  return reports.slice(-3).reverse();
}

export function getAlertsFromReports(reports: ReportRecord[]) {
  return reports
    .filter((report) => normalizeRisk(report.risk) !== "LOW")
    .map((report) => {
      const risk = normalizeRisk(report.risk);
      const type = inferType(report);

      return {
        id: String(report.id),
        caseId: String(report.id),
        severity: risk === "HIGH" ? "critical" : "medium",
        type: risk === "HIGH" ? "critical" : "warning",
        title: risk === "HIGH" ? "High Risk Transaction Detected" : "Suspicious Activity Pattern",
        description: `${report.name} shows unusual behavior`,
        createdAt: String(report.updatedAt || report.createdAt || report.timestamp || new Date().toISOString()),
        status: risk === "HIGH" ? "new" : "acknowledged",
        tags: [type.toLowerCase(), risk.toLowerCase()],
      };
    });
}

export function getCasesFromReports(reports: ReportRecord[]) {
  return reports.map((report, index) => {
    const risk = normalizeRisk(report.risk);

    return {
      id: String(report.id),
      caseNumber: String(report.id),
      customerName: String(report.name || report.customerName || "Unknown Customer"),
      customerId: String(report.transaction?.kyc || report.account || `customer-${index}`),
      status: normalizeStatus(report.status),
      riskLevel: risk.toLowerCase(),
      assignedTo: "AML Review Queue",
      createdAt: String(report.createdAt || report.timestamp || new Date().toISOString()),
      updatedAt: String(report.updatedAt || report.createdAt || report.timestamp || new Date().toISOString()),
      type: inferType(report),
      totalAmount: Number(report.amount || report.transaction?.amount_ngn || 0),
      transactionCount: Number(report.transaction?.txn_count_last_24h || 1),
      summary: buildSummary(report),
      report,
    };
  });
}

export function getCaseFromReports(reports: ReportRecord[], id: string) {
  return getCasesFromReports(reports).find((item) => item.id === id);
}
