import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { formatCurrency, getRiskBgColor } from "@/utils/format";

function buildNetwork(report, caseData) {
  const transaction = report?.transaction || {};
  const mainRisk = String(report?.risk || "LOW").toUpperCase();
  const isCrypto = String(report?.text || "").toLowerCase().includes("crypto") || String(transaction.payment_channel || "").toLowerCase().includes("crypto");

  const nodes = [
    { id: caseData.customerName, label: caseData.customerName, x: 50, y: 50, risk: mainRisk, subtitle: transaction.account || caseData.customerId },
    { id: "linked-1", label: `Linked ${transaction.account || "ACC"}-A`, x: 18, y: 24, risk: mainRisk === "HIGH" ? "HIGH" : "MEDIUM", subtitle: "Related account" },
    { id: "linked-2", label: `Linked ${transaction.account || "ACC"}-B`, x: 80, y: 22, risk: "MEDIUM", subtitle: "Beneficiary route" },
    { id: "suspicious", label: "Suspicious Counterparty", x: 20, y: 78, risk: "HIGH", subtitle: transaction.location || "External jurisdiction" },
    { id: "wallet", label: isCrypto ? "Crypto Wallet" : "Transit Account", x: 82, y: 78, risk: isCrypto ? "HIGH" : "LOW", subtitle: isCrypto ? "Digital asset endpoint" : "Settlement node" },
  ];

  const edges = [
    { from: "linked-1", to: caseData.customerName, amount: Number(report.amount || 0) * 0.35, label: "Inbound flow" },
    { from: caseData.customerName, to: "linked-2", amount: Number(report.amount || 0) * 0.25, label: "Outbound transfer" },
    { from: caseData.customerName, to: "suspicious", amount: Number(report.amount || 0) * 0.4, label: "High-risk route" },
    { from: caseData.customerName, to: "wallet", amount: Number(report.amount || 0) * 0.2, label: isCrypto ? "Wallet funding" : "Secondary settlement" },
  ];

  return { nodes, edges };
}

function findNode(nodes, id) {
  return nodes.find((node) => node.id === id);
}

function edgePosition(start, end) {
  return {
    x1: `${start.x}%`,
    y1: `${start.y}%`,
    x2: `${end.x}%`,
    y2: `${end.y}%`,
    mx: `${(start.x + end.x) / 2}%`,
    my: `${(start.y + end.y) / 2}%`,
  };
}

export default function NetworkGraph({ report, caseData }) {
  const { nodes, edges } = buildNetwork(report, caseData);

  return (
    <Card className="mb-8">
      <CardHeader>
        <CardTitle className="text-lg flex items-center gap-2">
          <span>🌐</span>
          Fraud Network Analysis
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="relative h-[420px] overflow-hidden rounded-xl border bg-gradient-to-br from-background to-muted/30">
          <svg className="absolute inset-0 h-full w-full">
            {edges.map((edge) => {
              const start = findNode(nodes, edge.from);
              const end = findNode(nodes, edge.to);
              if (!start || !end) return null;
              const position = edgePosition(start, end);

              return (
                <g key={`${edge.from}-${edge.to}`}>
                  <line
                    x1={position.x1}
                    y1={position.y1}
                    x2={position.x2}
                    y2={position.y2}
                    stroke="currentColor"
                    strokeOpacity="0.22"
                    strokeWidth="2"
                    className="text-foreground"
                  />
                </g>
              );
            })}
          </svg>

          {edges.map((edge) => {
            const start = findNode(nodes, edge.from);
            const end = findNode(nodes, edge.to);
            if (!start || !end) return null;
            const position = edgePosition(start, end);

            return (
              <div
                key={`${edge.from}-${edge.to}-label`}
                className="absolute -translate-x-1/2 -translate-y-1/2 rounded-full border bg-card px-2 py-1 text-[10px] text-center text-muted-foreground shadow-sm"
                style={{ left: position.mx, top: position.my }}
                title={`${edge.label}: ${formatCurrency(edge.amount)}`}
              >
                {edge.label} • {formatCurrency(edge.amount)}
              </div>
            );
          })}

          {nodes.map((node) => (
            <div
              key={node.id}
              className="absolute -translate-x-1/2 -translate-y-1/2"
              style={{ left: `${node.x}%`, top: `${node.y}%` }}
              title={`${node.subtitle} | Risk: ${node.risk}`}
            >
              <div className="rounded-xl border bg-card p-3 text-center shadow-sm min-w-[150px] transition-transform hover:scale-[1.02]">
                <div className={`mx-auto mb-2 h-3 w-3 rounded-full ${node.risk === "HIGH" ? "bg-risk-high" : node.risk === "MEDIUM" ? "bg-risk-medium" : "bg-risk-low"}`} />
                <p className="text-sm font-medium leading-tight">{node.label}</p>
                <p className="mt-1 text-[11px] text-muted-foreground">{node.subtitle}</p>
                <div className="mt-2">
                  <Badge variant="outline" className={`${getRiskBgColor(node.risk.toLowerCase())} text-[10px]`}>
                    {node.risk}
                  </Badge>
                </div>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
