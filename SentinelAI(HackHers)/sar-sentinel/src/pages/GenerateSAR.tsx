import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { PageContainer } from "@/components/layout/PageContainer";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Input } from "@/components/ui/input";
import { PenTool, Save, CheckCircle, Sparkles, AlertTriangle, ShieldCheck, Loader2 } from "lucide-react";
import { toast } from "sonner";

import TRANSACTIONS from "@/data/transactions";
import generateSAR from "@/utils/generateSAR";
import { formatDateTime } from "@/utils/format";

const STORAGE_KEY = "reports";
const KYC_OPTIONS = Array.from(
  new Map(
    TRANSACTIONS.map((txn) => [
      txn.kyc,
      { kyc: txn.kyc, name: txn.name, account: txn.account, risk: txn.risk_profile },
    ]),
  ).values(),
);

const narrativeSections = [
  { key: "introduction", title: "Introduction", icon: PenTool },
  { key: "customerProfile", title: "Customer Profile", icon: PenTool },
  { key: "transactionAnalysis", title: "Transaction Analysis", icon: PenTool },
  { key: "suspiciousIndicators", title: "Suspicious Indicators", icon: AlertTriangle },
  { key: "conclusion", title: "Conclusion", icon: ShieldCheck },
];

const emptyNarrative = {
  introduction: "",
  customerProfile: "",
  transactionAnalysis: "",
  suspiciousIndicators: "",
  conclusion: "",
};

function readSection(text: string, start: string, end: string) {
  const startIndex = text.indexOf(start);
  if (startIndex === -1) {
    return "";
  }

  const contentStart = startIndex + start.length;
  const endIndex = end ? text.indexOf(end, contentStart) : -1;
  return text.slice(contentStart, endIndex === -1 ? undefined : endIndex).trim();
}

function parseSections(text: string) {
  return {
    introduction: readSection(text, "INTRODUCTION\n--------------------------------------------------", "--------------------------------------------------\nTRANSACTION OVERVIEW"),
    customerProfile: "",
    transactionAnalysis: [
      readSection(text, "TRANSACTION OVERVIEW\n--------------------------------------------------", "--------------------------------------------------\nBEHAVIORAL ANALYSIS"),
      readSection(text, "BEHAVIORAL ANALYSIS\n--------------------------------------------------", "--------------------------------------------------\nRISK INDICATORS"),
    ].filter(Boolean).join("\n\n"),
    suspiciousIndicators: [
      readSection(text, "RISK INDICATORS\n--------------------------------------------------", "--------------------------------------------------\nCRYPTO ANALYSIS"),
      readSection(text, "CRYPTO ANALYSIS\n--------------------------------------------------", "--------------------------------------------------\nCONCLUSION"),
    ].filter(Boolean).join("\n\n"),
    conclusion: readSection(text, "CONCLUSION\n--------------------------------------------------", ""),
  };
}

function persistReport(report: any) {
  const existing = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
  localStorage.setItem(STORAGE_KEY, JSON.stringify([report, ...existing]));
  window.dispatchEvent(new Event("reports-updated"));
}

export default function GenerateSAR() {
  const [searchParams] = useSearchParams();
  const [editingSections, setEditingSections] = useState<Record<string, string>>(emptyNarrative);
  const [generating, setGenerating] = useState(false);
  const [selectedKycId, setSelectedKycId] = useState(searchParams.get("case") || KYC_OPTIONS[0].kyc);
  const [selectedTransactionId, setSelectedTransactionId] = useState("");
  const [currentReport, setCurrentReport] = useState<any>(null);

  const transactionsForKyc = useMemo(
    () => TRANSACTIONS.filter((entry) => entry.kyc === selectedKycId),
    [selectedKycId],
  );

  useEffect(() => {
    const nextTransactionId = transactionsForKyc[0]?.transaction_id ?? "";
    setSelectedTransactionId((current) =>
      transactionsForKyc.some((entry) => entry.transaction_id === current) ? current : nextTransactionId,
    );
  }, [transactionsForKyc]);

  const selectedUser = useMemo(
    () => KYC_OPTIONS.find((entry) => entry.kyc === selectedKycId) ?? KYC_OPTIONS[0],
    [selectedKycId],
  );

  const selectedTransaction = useMemo(
    () => transactionsForKyc.find((entry) => entry.transaction_id === selectedTransactionId) ?? transactionsForKyc[0],
    [selectedTransactionId, transactionsForKyc],
  );

  const riskBadgeClass = selectedUser.risk === "HIGH"
    ? "bg-risk-high/10 text-risk-high border-risk-high/20"
    : selectedUser.risk === "MEDIUM"
      ? "bg-risk-medium/10 text-risk-medium border-risk-medium/20"
      : "bg-risk-low/10 text-risk-low border-risk-low/20";

  const handleEdit = (key: string, value: string) => {
    setEditingSections((prev) => ({ ...prev, [key]: value }));
  };

  const getValue = (key: string) => editingSections[key] ?? "";

  const handleGenerate = async () => {
    if (!selectedTransaction) {
      toast.error("Select a transaction first");
      return;
    }

    setGenerating(true);
    try {
      await new Promise((resolve) => setTimeout(resolve, 1500));
      const sar = generateSAR(selectedTransaction);
      const sections = parseSections(sar.text);
      const nextReport = {
        ...sar,
        caseId: sar.id,
        caseNumber: sar.id,
        customerName: sar.name,
        riskScore: sar.score,
        amount: selectedTransaction.amount_ngn,
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
        narrative: {
          ...sections,
          customerProfile: [
            `KYC: ${selectedTransaction.kyc}`,
            `Name: ${selectedTransaction.name}`,
            `Account: ${selectedTransaction.account}`,
            `Risk Profile: ${selectedTransaction.risk_profile}`,
            `Transaction ID: ${selectedTransaction.transaction_id}`,
            `Transaction Type: ${selectedTransaction.transaction_type}`,
            `Merchant Category: ${selectedTransaction.merchant_category}`,
            `Payment Channel: ${selectedTransaction.payment_channel}`,
            `Location: ${selectedTransaction.location}`,
            `Device: ${selectedTransaction.device_used}`,
          ].join("\n"),
        },
      };

      persistReport(nextReport);
      setCurrentReport(nextReport);
      setEditingSections(nextReport.narrative);
      toast.success("SAR Generated");
    } catch (error) {
      console.error("SAR generation failed:", error);
      toast.error("Unable to generate SAR right now.");
    } finally {
      setGenerating(false);
    }
  };

  const handleSave = () => {
    if (!currentReport) {
      toast.error("Generate a SAR first");
      return;
    }

    const existing = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    const updated = existing.map((item: any) =>
      item.id === currentReport.id
        ? { ...item, narrative: editingSections, updatedAt: new Date().toISOString() }
        : item,
    );

    localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
    window.dispatchEvent(new Event("reports-updated"));
    setCurrentReport((prev: any) => (prev ? { ...prev, narrative: editingSections } : prev));
    toast.success("Draft saved successfully");
  };

  const handleApprove = () => {
    if (!currentReport) {
      toast.error("Generate a SAR first");
      return;
    }

    const existing = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    const updated = existing.map((item: any) =>
      item.id === currentReport.id
        ? { ...item, status: "Approved", updatedAt: new Date().toISOString() }
        : item,
    );

    localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
    window.dispatchEvent(new Event("reports-updated"));
    setCurrentReport((prev: any) => (prev ? { ...prev, status: "Approved" } : prev));
    toast.success("SAR approved");
  };

  const flaggedRules = selectedTransaction ? [
    { rule: "Velocity Profile", confidence: Math.min(selectedTransaction.velocity_score, 99), description: `Velocity score of ${selectedTransaction.velocity_score} on ${selectedTransaction.payment_channel}` },
    { rule: "Geographic Divergence", confidence: Math.min(selectedTransaction.geo_anomaly_score, 99), description: `Observed from ${selectedTransaction.location} with anomaly score ${selectedTransaction.geo_anomaly_score}` },
    { rule: "Counterparty Density", confidence: Math.min(selectedTransaction.txn_count_last_24h, 99), description: `${selectedTransaction.txn_count_last_24h} transactions registered in the last 24 hours` },
    { rule: "Channel Exposure", confidence: Math.round(selectedTransaction.channel_risk_score * 100), description: `${selectedTransaction.payment_channel} channel risk scored at ${Math.round(selectedTransaction.channel_risk_score * 100)}%` },
  ] : [];

  return (
    <PageContainer title="Generate SAR" subtitle="AI-powered narrative generation with full explainability.">
      <div className="grid lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-base flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-muted-foreground" />
                Transaction Selection
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <Input value={selectedKycId} onChange={(e) => setSelectedKycId(e.target.value)} placeholder="Enter KYC ID" list="kyc-options" />
              <datalist id="kyc-options">
                {KYC_OPTIONS.map((kyc) => <option key={kyc.kyc} value={kyc.kyc} />)}
              </datalist>
              <Input value={selectedTransactionId} onChange={(e) => setSelectedTransactionId(e.target.value)} placeholder="Enter Transaction ID" list="transaction-options" />
              <datalist id="transaction-options">
                {transactionsForKyc.map((txn) => <option key={txn.transaction_id} value={txn.transaction_id} />)}
              </datalist>
              <div className="grid sm:grid-cols-4 gap-3">
                <div className="rounded-lg border bg-card p-4">
                  <div className="text-xs uppercase text-muted-foreground mb-1">KYC</div>
                  <div className="font-medium">{selectedUser.kyc}</div>
                </div>
                <div className="rounded-lg border bg-card p-4">
                  <div className="text-xs uppercase text-muted-foreground mb-1">Name</div>
                  <div className="font-medium">{selectedUser.name}</div>
                </div>
                <div className="rounded-lg border bg-card p-4">
                  <div className="text-xs uppercase text-muted-foreground mb-1">Account</div>
                  <div className="font-medium">{selectedUser.account}</div>
                </div>
                <div className="rounded-lg border bg-card p-4">
                  <div className="text-xs uppercase text-muted-foreground mb-1">Risk</div>
                  <Badge variant="outline" className={riskBadgeClass}>{selectedUser.risk}</Badge>
                </div>
              </div>
              {selectedTransaction ? (
                <div className="grid sm:grid-cols-4 gap-3">
                  <div className="rounded-lg border bg-card p-4">
                    <div className="text-xs uppercase text-muted-foreground mb-1">Transaction</div>
                    <div className="font-medium">{selectedTransaction.transaction_id}</div>
                  </div>
                  <div className="rounded-lg border bg-card p-4">
                    <div className="text-xs uppercase text-muted-foreground mb-1">Amount</div>
                    <div className="font-medium">{selectedTransaction.amount_ngn.toLocaleString("en-NG")} NGN</div>
                  </div>
                  <div className="rounded-lg border bg-card p-4">
                    <div className="text-xs uppercase text-muted-foreground mb-1">Channel</div>
                    <div className="font-medium">{selectedTransaction.payment_channel}</div>
                  </div>
                  <div className="rounded-lg border bg-card p-4">
                    <div className="text-xs uppercase text-muted-foreground mb-1">Location</div>
                    <div className="font-medium">{selectedTransaction.location}</div>
                  </div>
                </div>
              ) : null}
            </CardContent>
          </Card>

          <div className="flex items-center gap-3 mb-4">
            <Button onClick={handleGenerate} disabled={generating}>
              {generating ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <Sparkles className="mr-2 h-4 w-4" />}
              {generating ? "Generating..." : "Generate SAR"}
            </Button>
            <Button variant="outline" onClick={handleSave}>
              <Save className="mr-2 h-4 w-4" />Save Draft
            </Button>
            <Button variant="outline" onClick={handleApprove} className="border-risk-low/30 text-risk-low hover:bg-risk-low/10">
              <CheckCircle className="mr-2 h-4 w-4" />Approve Filing
            </Button>
          </div>

          {narrativeSections.map((section) => (
            <Card key={section.key}>
              <CardHeader className="pb-3">
                <CardTitle className="text-base flex items-center gap-2">
                  <section.icon className="h-4 w-4 text-muted-foreground" />
                  {section.title}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <Textarea
                  value={getValue(section.key)}
                  onChange={(e) => handleEdit(section.key, e.target.value)}
                  className="min-h-[120px] text-sm leading-relaxed resize-y"
                />
              </CardContent>
            </Card>
          ))}
        </div>

        <div className="space-y-6">
          <Card className="border-premium/20 bg-premium/5">
            <CardHeader>
              <CardTitle className="text-lg flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-premium" />
                Why Was This Flagged?
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {flaggedRules.map((rule) => (
                <div key={rule.rule} className="rounded-lg border bg-card p-4 transition-shadow hover:shadow-md">
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-medium">{rule.rule}</span>
                    <Badge variant="outline" className="text-xs bg-accent/10 text-accent border-accent/20">
                      {rule.confidence}%
                    </Badge>
                  </div>
                  <p className="text-xs text-muted-foreground">{rule.description}</p>
                  <div className="mt-2 h-1.5 rounded-full bg-muted overflow-hidden">
                    <div className="h-full rounded-full bg-accent" style={{ width: `${rule.confidence}%` }} />
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-base">Live Report Snapshot</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-sm">
              <div className="flex justify-between"><span className="text-muted-foreground">Case ID</span><span className="font-medium">{currentReport?.id ?? "Pending"}</span></div>
              <div className="flex justify-between"><span className="text-muted-foreground">Customer</span><span className="font-medium">{selectedUser.name}</span></div>
              <div className="flex justify-between"><span className="text-muted-foreground">Account</span><span className="font-medium">{selectedUser.account}</span></div>
              <div className="flex justify-between"><span className="text-muted-foreground">Transaction</span><span className="font-medium">{selectedTransaction?.transaction_id ?? "Not selected"}</span></div>
              <div className="flex justify-between"><span className="text-muted-foreground">Amount</span><span className="font-medium">{selectedTransaction?.amount_ngn?.toLocaleString("en-NG") ?? 0} NGN</span></div>
              <div className="flex justify-between"><span className="text-muted-foreground">Risk Score</span><span className="font-bold text-risk-high">{currentReport?.score ?? 0}/100</span></div>
              <div className="flex justify-between"><span className="text-muted-foreground">Status</span><Badge variant="outline" className="text-xs capitalize">{currentReport?.status ?? selectedUser.risk}</Badge></div>
              <div className="flex justify-between"><span className="text-muted-foreground">Timestamp</span><span className="font-medium">{currentReport ? formatDateTime(currentReport.timestamp) : "Not generated"}</span></div>
            </CardContent>
          </Card>

          {currentReport ? (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">SAR Preview</CardTitle>
              </CardHeader>
              <CardContent>
                <Textarea value={currentReport.text} readOnly className="min-h-[320px] text-xs leading-relaxed" />
              </CardContent>
            </Card>
          ) : null}
        </div>
      </div>
    </PageContainer>
  );
}
