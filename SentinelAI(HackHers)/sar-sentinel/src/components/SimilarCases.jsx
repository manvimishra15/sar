import { Link } from "react-router-dom";
import { Search } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { getRiskBgColor } from "@/utils/format";

const referenceCases = [
  { id: "SAR-2024-021", type: "Crypto", risk: "HIGH", reason: "Crypto layering through exchange wallets" },
  { id: "SAR-2024-008", type: "Structuring", risk: "MEDIUM", reason: "Repeated cash deposits below reporting threshold" },
  { id: "SAR-2024-014", type: "Offshore", risk: "HIGH", reason: "Wire activity routed through offshore shell entity" },
  { id: "SAR-2024-032", type: "Crypto", risk: "HIGH", reason: "Stablecoin conversion linked to mule accounts" },
  { id: "SAR-2024-017", type: "Structuring", risk: "LOW", reason: "Branch cash pattern under continued observation" },
  { id: "SAR-2024-026", type: "Offshore", risk: "MEDIUM", reason: "Cross-border payments inconsistent with business profile" },
  { id: "SAR-2024-019", type: "Velocity", risk: "MEDIUM", reason: "Rapid transaction spike across linked channels" },
  { id: "SAR-2024-037", type: "Crypto", risk: "MEDIUM", reason: "Wallet transfers tied to high-risk counterparties" },
  { id: "SAR-2024-041", type: "Structuring", risk: "HIGH", reason: "Multi-branch deposits paired with round-dollar transfers" },
  { id: "SAR-2024-044", type: "Offshore", risk: "HIGH", reason: "International settlement pattern with nominee accounts" },
  { id: "SAR-2024-052", type: "Velocity", risk: "LOW", reason: "Short-lived behavioral anomaly normalized after review" },
  { id: "SAR-2024-057", type: "Crypto", risk: "HIGH", reason: "Exchange cash-out with wallet obfuscation indicators" },
];

function detectType(caseData, report) {
  const text = String(report?.text || "").toLowerCase();
  if (String(caseData?.type || "").toLowerCase().includes("crypto") || text.includes("crypto")) return "Crypto";
  if (String(caseData?.type || "").toLowerCase().includes("structuring") || text.includes("structuring")) return "Structuring";
  if (String(caseData?.type || "").toLowerCase().includes("offshore") || text.includes("offshore")) return "Offshore";
  return String(caseData?.type || "Velocity");
}

export default function SimilarCases({ caseData, report }) {
  const currentRisk = String(report?.risk || "LOW").toUpperCase();
  const currentType = detectType(caseData, report);
  const currentText = String(report?.text || "").toLowerCase();
  const hasCrypto = currentText.includes("crypto") || currentType === "Crypto";

  const similarCases = referenceCases
    .filter((entry) =>
      entry.risk === currentRisk ||
      entry.type === currentType ||
      (hasCrypto && entry.type === "Crypto"),
    )
    .slice(0, 4);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg flex items-center gap-2">
          <Search className="h-5 w-5 text-muted-foreground" />
          Similar Cases
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        {similarCases.map((entry) => (
          <Link key={entry.id} to={`/reports/${report.id}`} className="block">
            <div className="rounded-lg border p-4 transition-colors hover:bg-muted/50">
              <div className="flex items-center justify-between gap-3">
                <div className="min-w-0">
                  <p className="text-sm font-medium">{entry.id}</p>
                  <p className="text-xs text-muted-foreground mt-1">{entry.type} → {entry.reason}</p>
                </div>
                <Badge variant="outline" className={`${getRiskBgColor(entry.risk.toLowerCase())} text-xs shrink-0`}>
                  {entry.risk}
                </Badge>
              </div>
            </div>
          </Link>
        ))}
      </CardContent>
    </Card>
  );
}
