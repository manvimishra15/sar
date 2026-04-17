import { BrainCircuit, ShieldAlert } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

function extractFlags(report) {
  const text = String(report?.text || "").toLowerCase();
  return {
    crypto: text.includes("crypto") || text.includes("wallet"),
    structuring: text.includes("structuring"),
    velocity: text.includes("velocity"),
    offshore: text.includes("offshore") || text.includes("jurisdiction"),
  };
}

export function getRecommendedActions(riskLevel, flags) {
  if (riskLevel === "HIGH") {
    return [
      "Verify KYC documents immediately",
      "Freeze account temporarily",
      "Investigate linked accounts",
      flags.crypto ? "Review crypto wallet activity" : "Review cross-channel transaction activity",
      "Escalate to compliance officer",
    ];
  }

  if (riskLevel === "MEDIUM") {
    return [
      "Monitor transactions",
      "Review last 30 transactions",
      flags.velocity ? "Check behavioral anomalies" : "Validate recent pattern deviation",
    ];
  }

  return [
    "Continue monitoring",
    "No immediate action required",
  ];
}

export default function RecommendedActions({ report }) {
  const riskLevel = String(report?.risk || "LOW").toUpperCase();
  const flags = extractFlags(report);
  const actions = getRecommendedActions(riskLevel, flags);

  const toneClass = riskLevel === "HIGH"
    ? "border-risk-high/20 bg-risk-high/5"
    : riskLevel === "MEDIUM"
      ? "border-risk-medium/20 bg-risk-medium/5"
      : "border-risk-low/20 bg-risk-low/5";

  const textClass = riskLevel === "HIGH"
    ? "text-risk-high"
    : riskLevel === "MEDIUM"
      ? "text-risk-medium"
      : "text-risk-low";

  return (
    <Card className={`transition-shadow hover:shadow-md ${toneClass}`}>
      <CardHeader>
        <CardTitle className="text-lg flex items-center gap-2">
          <BrainCircuit className="h-5 w-5 text-muted-foreground" />
          AI Recommended Actions
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        <div className="flex items-start gap-3 rounded-lg border bg-card p-4">
          <ShieldAlert className={`mt-0.5 h-4 w-4 ${textClass}`} />
          <p className="text-sm text-muted-foreground">
            Recommendation engine aligned to current risk posture, behavioral indicators, and known case flags.
          </p>
        </div>

        <div className="space-y-2">
          {actions.map((action) => (
            <div key={action} className="flex items-start gap-3 rounded-lg border bg-card p-3">
              <span className={`mt-1 h-2 w-2 rounded-full ${riskLevel === "HIGH" ? "bg-risk-high" : riskLevel === "MEDIUM" ? "bg-risk-medium" : "bg-risk-low"}`} />
              <span className={`text-sm ${riskLevel === "HIGH" ? "font-medium text-foreground" : "text-muted-foreground"}`}>
                {action}
              </span>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
