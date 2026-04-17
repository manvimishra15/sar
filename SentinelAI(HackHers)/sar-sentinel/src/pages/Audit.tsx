import { useEffect, useMemo, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import {
  ArrowRight,
  Bot,
  BrainCircuit,
  Clock3,
  Database,
  FileSearch,
  GitCompare,
  RefreshCw,
  Save,
  ShieldCheck,
} from "lucide-react";
import { toast } from "sonner";

import { PageContainer } from "@/components/layout/PageContainer";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/textarea";
import TRANSACTIONS from "@/data/transactions";
import generateSAR, { calculateRisk } from "@/utils/generateSAR";
import { type AuditTrail, generateAuditTrail, getStoredAuditTrails, saveAuditTrail } from "@/utils/auditTrail";
import { formatDateTime, getRiskBgColor, getStatusColor } from "@/utils/format";

const REPORTS_KEY = "reports";

type ReportRecord = any;

const KYC_OPTIONS = Array.from(
  new Map(
    TRANSACTIONS.map((transaction) => [
      transaction.kyc,
      {
        kyc: transaction.kyc,
        name: transaction.name,
        account: transaction.account,
        risk: transaction.risk_profile,
      },
    ]),
  ).values(),
);

function getStoredReports(): ReportRecord[] {
  try {
    return JSON.parse(localStorage.getItem(REPORTS_KEY) || "[]");
  } catch {
    return [];
  }
}

function persistReport(report: ReportRecord) {
  const existing = getStoredReports();
  localStorage.setItem(
    REPORTS_KEY,
    JSON.stringify([report, ...existing.filter((item) => item.id !== report.id)]),
  );
  window.dispatchEvent(new Event("reports-updated"));
}

function getReportKyc(report: ReportRecord) {
  return report?.transaction?.kyc || "";
}

function getBestTransactionForKyc(kycId: string) {
  return [...TRANSACTIONS]
    .filter((transaction) => transaction.kyc === kycId)
    .sort((left, right) => {
      const rightScore = calculateRisk(right) + right.amount_ngn / 100000;
      const leftScore = calculateRisk(left) + left.amount_ngn / 100000;
      return rightScore - leftScore;
    })[0];
}

function ensureReportForKyc(kycId: string, reports: ReportRecord[]) {
  const existing = reports.find((report) => getReportKyc(report) === kycId);
  if (existing) return existing;

  const transaction = getBestTransactionForKyc(kycId);
  if (!transaction) return null;

  const generated = {
    ...generateSAR(transaction),
    caseId: `CASE-${transaction.transaction_id}`,
    caseNumber: `CASE-${transaction.transaction_id}`,
    customerName: transaction.name,
    riskScore: calculateRisk(transaction),
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
  };

  persistReport(generated);
  return generated;
}

function resolveInitialKyc(caseValue: string | null, reports: ReportRecord[]) {
  if (!caseValue) return KYC_OPTIONS[0]?.kyc || "";

  const matchedReport = reports.find((report) => report.id === caseValue || getReportKyc(report) === caseValue);
  if (matchedReport) return getReportKyc(matchedReport) || caseValue;

  const matchedKyc = KYC_OPTIONS.find((option) => option.kyc === caseValue);
  return matchedKyc?.kyc || KYC_OPTIONS[0]?.kyc || "";
}

function buildDefaultPrompt(report: ReportRecord | null) {
  if (!report) return "Generate SAR narrative for suspicious activity case";
  const risk = String(report.risk || "medium").toLowerCase();
  const transactionType = report.transaction?.transaction_type?.toLowerCase() || "transaction";
  return `Generate SAR narrative for ${risk}-risk ${transactionType} case`;
}

function SectionHeader({ title }: { title: string }) {
  return (
    <div className="mb-5">
      <div className="text-sm font-semibold tracking-[0.16em] text-[#1e293b]">{title}</div>
      <Separator className="mt-3 bg-slate-200" />
    </div>
  );
}

function DashboardCard({ children, className = "" }: { children: React.ReactNode; className?: string }) {
  return (
    <Card className={`rounded-2xl border border-slate-200 bg-white shadow-[0_10px_30px_rgba(15,23,42,0.06)] transition-all duration-200 hover:-translate-y-0.5 hover:shadow-[0_18px_40px_rgba(15,23,42,0.08)] ${className}`}>
      {children}
    </Card>
  );
}

function MetricTile({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-slate-50/80 p-4 transition-colors duration-200 hover:bg-slate-50">
      <div className="text-xs uppercase tracking-[0.2em] text-[#64748b]">{label}</div>
      <div className="mt-2 text-base font-semibold leading-6 text-[#1e293b]">{value}</div>
    </div>
  );
}

export default function Audit() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const [reports, setReports] = useState<ReportRecord[]>([]);
  const [selectedKyc, setSelectedKyc] = useState("");
  const [prompt, setPrompt] = useState("");
  const [trail, setTrail] = useState<AuditTrail | null>(null);
  const [humanEdited, setHumanEdited] = useState("");

  useEffect(() => {
    const load = () => setReports(getStoredReports());
    load();
    window.addEventListener("storage", load);
    window.addEventListener("reports-updated", load);
    return () => {
      window.removeEventListener("storage", load);
      window.removeEventListener("reports-updated", load);
    };
  }, []);

  useEffect(() => {
    if (selectedKyc) return;
    setSelectedKyc(resolveInitialKyc(searchParams.get("case"), reports));
  }, [reports, searchParams, selectedKyc]);

  const selectedReport = useMemo(() => {
    if (!selectedKyc) return null;
    return ensureReportForKyc(selectedKyc, reports);
  }, [reports, selectedKyc]);

  useEffect(() => {
    setPrompt(buildDefaultPrompt(selectedReport));
  }, [selectedReport?.id]);

  useEffect(() => {
    if (!selectedReport) {
      setTrail(null);
      return;
    }

    const storedTrail = getStoredAuditTrails().find((item) => item.case_id === selectedReport.id);
    if (storedTrail) {
      setTrail(storedTrail);
      setHumanEdited(storedTrail.narrative.human_edited);
      return;
    }

    const generated = generateAuditTrail(selectedReport, buildDefaultPrompt(selectedReport));
    saveAuditTrail(generated);
    setTrail(generated);
    setHumanEdited(generated.narrative.human_edited);
  }, [selectedReport]);

  const selectedKycProfile = useMemo(
    () => KYC_OPTIONS.find((entry) => entry.kyc === selectedKyc) || null,
    [selectedKyc],
  );

  const handleGenerate = () => {
    if (!selectedReport) {
      toast.error("No SAR available for the selected KYC");
      return;
    }

    const nextTrail = generateAuditTrail(selectedReport, prompt);
    saveAuditTrail(nextTrail);
    setTrail(nextTrail);
    setHumanEdited(nextTrail.narrative.human_edited);
    const nextParams = new URLSearchParams(searchParams);
    nextParams.set("case", nextTrail.case_id);
    setSearchParams(nextParams);
    toast.success("Audit trail refreshed");
  };

  const handleSave = () => {
    if (!trail) {
      toast.error("Generate an audit trail first");
      return;
    }

    const updatedTrail = {
      ...trail,
      narrative: {
        ...trail.narrative,
        human_edited: humanEdited,
      },
      updated_at: new Date().toISOString(),
    };

    saveAuditTrail(updatedTrail);
    setTrail(updatedTrail);
    toast.success("Human narrative saved");
  };

  const handleKycChange = (value: string) => {
    setSelectedKyc(value);
    const nextReports = getStoredReports();
    const matchingReport = nextReports.find((item) => getReportKyc(item) === value);
    const nextParams = new URLSearchParams(searchParams);
    nextParams.set("case", matchingReport?.id || value);
    setSearchParams(nextParams);
  };

  const riskLevel = String(selectedReport?.risk || selectedKycProfile?.risk || "LOW").toLowerCase();

  if (!selectedKycProfile || !selectedReport || !trail) {
    return (
      <PageContainer title="Audit Trail" subtitle="Generate or select a SAR-backed KYC case to review explainability.">
        <div />
      </PageContainer>
    );
  }

  return (
    <PageContainer
      title="Audit Trail"
      subtitle={`Bank-grade explainability for ${trail.case_id}`}
      action={
        <Button variant="outline" onClick={() => navigate(`/reports/${selectedReport.id}`)} className="border-slate-200 bg-white shadow-sm hover:bg-slate-50">
          View SAR
          <ArrowRight className="ml-2 h-4 w-4" />
        </Button>
      }
    >
      <div className="-mx-2 space-y-6 rounded-[28px] bg-[#f8fafc] px-2 py-2 text-[#1e293b]">
        <DashboardCard>
          <CardHeader className="pb-4">
            <CardTitle className="flex items-center gap-2 text-base font-semibold text-[#1e293b]">
              <FileSearch className="h-4 w-4 text-[#64748b]" />
              Audit Generator
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-5 p-5 pt-0">
            <div className="grid gap-4 lg:grid-cols-[280px_1fr_auto]">
              <div className="space-y-2">
                <div className="text-xs font-medium uppercase tracking-[0.2em] text-[#64748b]">KYC Selection</div>
                <Select value={selectedKyc} onValueChange={handleKycChange}>
                  <SelectTrigger className="border-slate-200 bg-white text-[#1e293b] shadow-sm">
                    <SelectValue placeholder="Select KYC" />
                  </SelectTrigger>
                  <SelectContent>
                    {KYC_OPTIONS.map((option) => (
                      <SelectItem key={option.kyc} value={option.kyc}>
                        {option.kyc} | {option.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-2">
                <div className="text-xs font-medium uppercase tracking-[0.2em] text-[#64748b]">AI Prompt</div>
                <Input
                  value={prompt}
                  onChange={(event) => setPrompt(event.target.value)}
                  placeholder="Generate SAR narrative for high-risk structuring case"
                  className="border-slate-200 bg-white text-[#1e293b] shadow-sm placeholder:text-slate-400"
                />
              </div>

              <div className="flex items-end gap-2">
                <Button onClick={handleGenerate} className="shadow-sm">
                  <BrainCircuit className="mr-2 h-4 w-4" />
                  Generate Audit
                </Button>
                <Button variant="outline" onClick={handleGenerate} className="border-slate-200 bg-white shadow-sm hover:bg-slate-50">
                  <RefreshCw className="mr-2 h-4 w-4" />
                  Refresh
                </Button>
              </div>
            </div>

            <div className="grid gap-4 md:grid-cols-4">
              <MetricTile label="KYC" value={selectedKycProfile.kyc} />
              <MetricTile label="Customer" value={selectedKycProfile.name} />
              <MetricTile label="Account" value={selectedKycProfile.account} />
              <MetricTile label="Transaction Summary" value={trail.transaction_summary} />
            </div>
          </CardContent>
        </DashboardCard>

        <div className="grid gap-6 xl:grid-cols-[minmax(0,1.02fr)_minmax(0,1fr)]">
          <div className="space-y-6">
            <DashboardCard>
              <CardContent className="p-5">
                <SectionHeader title="CASE SUMMARY" />
                <div className="grid gap-4 sm:grid-cols-2">
                  <MetricTile label="Case ID" value={trail.case_id} />
                  <MetricTile label="Customer" value={trail.customer} />
                  <MetricTile
                    label="Risk Score"
                    value={
                      <Badge variant="outline" className={`${getRiskBgColor(riskLevel)} px-3 py-1 text-sm font-semibold`}>
                        {trail.risk_score}/100
                      </Badge>
                    }
                  />
                  <MetricTile
                    label="Status"
                    value={
                      <Badge variant="outline" className={`${getStatusColor(trail.status)} px-3 py-1 text-sm font-semibold`}>
                        {trail.status}
                      </Badge>
                    }
                  />
                </div>
              </CardContent>
            </DashboardCard>

            <DashboardCard>
              <CardContent className="p-5">
                <SectionHeader title="INPUT DATA" />
                <div className="grid gap-4">
                  <MetricTile label="Transactions" value={<span className="text-xl">{trail.summary.transactions}</span>} />
                  <MetricTile label="Amount" value={<span className="text-xl">{trail.summary.total_amount}</span>} />
                  <MetricTile label="Date Range" value={trail.summary.date_range} />
                </div>
              </CardContent>
            </DashboardCard>
          </div>

          <div className="space-y-6">
            <DashboardCard>
              <CardContent className="p-5">
                <SectionHeader title="RULE RESULTS" />
                <div className="space-y-4">
                  {trail.rules.map((rule) => (
                    <div key={rule.name} className="rounded-2xl border border-slate-200 bg-slate-50/70 p-4 shadow-sm transition-all duration-200 hover:-translate-y-0.5 hover:bg-white hover:shadow-md">
                      <div className="flex items-start justify-between gap-4">
                        <div className="min-w-0 flex-1">
                          <div className="font-semibold text-[#1e293b]">{rule.name}</div>
                          <p className="mt-1 text-sm leading-6 text-[#64748b]">{rule.description}</p>
                        </div>
                        <Badge variant="outline" className="shrink-0 border-slate-200 bg-white px-3 py-1 text-sm font-semibold text-[#1e293b]">
                          {rule.confidence}%
                        </Badge>
                      </div>
                      <div className="mt-4 h-2.5 overflow-hidden rounded-full bg-slate-200">
                        <div className="h-full rounded-full bg-gradient-to-r from-slate-700 via-slate-800 to-slate-900" style={{ width: `${rule.confidence}%` }} />
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </DashboardCard>

            <DashboardCard>
              <CardContent className="p-5">
                <SectionHeader title="AI TRACE" />
                <Tabs defaultValue="prompt" className="w-full">
                  <TabsList className="grid w-full grid-cols-3 rounded-xl bg-slate-100 p-1">
                    <TabsTrigger value="prompt" className="rounded-lg data-[state=active]:bg-white data-[state=active]:text-[#1e293b] data-[state=active]:shadow-sm">
                      Prompt
                    </TabsTrigger>
                    <TabsTrigger value="context" className="rounded-lg data-[state=active]:bg-white data-[state=active]:text-[#1e293b] data-[state=active]:shadow-sm">
                      Context
                    </TabsTrigger>
                    <TabsTrigger value="output" className="rounded-lg data-[state=active]:bg-white data-[state=active]:text-[#1e293b] data-[state=active]:shadow-sm">
                      Output
                    </TabsTrigger>
                  </TabsList>

                  <TabsContent value="prompt" className="mt-4">
                    <div className="rounded-2xl border border-slate-200 bg-slate-50/80 p-5">
                      <div className="mb-3 flex items-center gap-2 text-xs uppercase tracking-[0.2em] text-[#64748b]">
                        <Bot className="h-3.5 w-3.5" />
                        Prompt
                      </div>
                      <p className="text-sm leading-7 text-[#1e293b]">{trail.ai_trace.prompt}</p>
                    </div>
                  </TabsContent>

                  <TabsContent value="context" className="mt-4">
                    <div className="rounded-2xl border border-slate-200 bg-slate-50/80 p-5">
                      <div className="mb-3 flex items-center gap-2 text-xs uppercase tracking-[0.2em] text-[#64748b]">
                        <Database className="h-3.5 w-3.5" />
                        Context
                      </div>
                      <p className="text-sm leading-7 text-[#1e293b]">{trail.ai_trace.context}</p>
                    </div>
                  </TabsContent>

                  <TabsContent value="output" className="mt-4">
                    <div className="rounded-2xl border border-slate-200 bg-slate-50/80 p-5">
                      <div className="mb-3 flex items-center gap-2 text-xs uppercase tracking-[0.2em] text-[#64748b]">
                        <ShieldCheck className="h-3.5 w-3.5" />
                        Output
                      </div>
                      <p className="text-sm leading-7 text-[#1e293b]">{trail.ai_trace.output}</p>
                      <div className="mt-4 text-xs text-[#64748b]">
                        Keywords: {trail.ai_trace.keywords.length > 0 ? trail.ai_trace.keywords.join(", ") : "baseline"}
                      </div>
                    </div>
                  </TabsContent>
                </Tabs>
              </CardContent>
            </DashboardCard>
          </div>
        </div>

        <DashboardCard>
          <CardContent className="p-5">
            <SectionHeader title="SENTENCE EXPLAINABILITY" />
            <div className="space-y-3">
              {trail.sentence_explainability.map((item, index) => (
                <div key={`${trail.case_id}-sentence-${index}`} className="rounded-2xl border border-slate-200 bg-slate-50/70 p-4 transition-all duration-200 hover:-translate-y-0.5 hover:bg-white hover:shadow-sm">
                  <div className="flex items-start justify-between gap-4">
                    <p className="text-sm leading-7 text-[#1e293b]">{item.sentence}</p>
                    <Badge variant="outline" className="shrink-0 border-slate-200 bg-white px-3 py-1 text-sm font-semibold text-[#1e293b]">
                      {item.confidence}%
                    </Badge>
                  </div>
                  <p className="mt-3 text-xs uppercase tracking-[0.18em] text-[#64748b]">{item.rationale}</p>
                </div>
              ))}
            </div>
          </CardContent>
        </DashboardCard>

        <DashboardCard>
          <CardContent className="p-5">
            <SectionHeader title="TIMELINE" />
            <div className="relative space-y-4 pl-8 before:absolute before:left-[11px] before:top-1 before:h-[calc(100%-8px)] before:w-px before:bg-slate-200">
              {trail.timeline.map((entry) => (
                <div key={`${entry.step}-${entry.time}`} className="relative rounded-2xl border border-slate-200 bg-slate-50/70 p-4 transition-all duration-200 hover:-translate-y-0.5 hover:bg-white hover:shadow-sm">
                  <div className="absolute -left-[26px] top-5 h-5 w-5 rounded-full border-4 border-white bg-slate-700 shadow-sm" />
                  <div className="flex items-start gap-3">
                    <div className="rounded-full border border-slate-200 bg-white p-2">
                      <Clock3 className="h-4 w-4 text-[#64748b]" />
                    </div>
                    <div className="flex-1">
                      <div className="font-semibold text-[#1e293b]">{entry.step}</div>
                      <div className="mt-1 text-sm text-[#64748b]">{formatDateTime(entry.time)}</div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </DashboardCard>

        <DashboardCard>
          <CardContent className="p-5">
            <SectionHeader title="HUMAN VS AI" />
            <div className="grid gap-6 lg:grid-cols-2">
              <div className="rounded-2xl border border-slate-200 bg-slate-50/80 p-5 shadow-sm transition-all duration-200 hover:-translate-y-0.5 hover:bg-white hover:shadow-md">
                <div className="mb-3 flex items-center gap-2 text-xs uppercase tracking-[0.2em] text-[#64748b]">
                  <Bot className="h-3.5 w-3.5 text-[#64748b]" />
                  AI Original
                </div>
                <Textarea
                  readOnly
                  value={trail.narrative.ai_original}
                  className="min-h-[240px] resize-none border-slate-200 bg-white text-[#1e293b] leading-7 shadow-sm"
                />
              </div>

              <div className="rounded-2xl border border-slate-200 bg-slate-50/80 p-5 shadow-sm transition-all duration-200 hover:-translate-y-0.5 hover:bg-white hover:shadow-md">
                <div className="mb-3 flex items-center gap-2 text-xs uppercase tracking-[0.2em] text-[#64748b]">
                  <GitCompare className="h-3.5 w-3.5 text-[#64748b]" />
                  Human Edited
                </div>
                <Textarea
                  value={humanEdited}
                  onChange={(event) => setHumanEdited(event.target.value)}
                  className="min-h-[240px] border-slate-200 bg-white text-[#1e293b] leading-7 shadow-sm"
                />
                <div className="mt-3 flex items-center justify-between gap-4">
                  <div className="text-xs text-[#64748b]">Saved to localStorage as audit_{trail.case_id}</div>
                  <Button onClick={handleSave} className="shadow-sm">
                    <Save className="mr-2 h-4 w-4" />
                    Save
                  </Button>
                </div>
              </div>
            </div>
          </CardContent>
        </DashboardCard>
      </div>
    </PageContainer>
  );
}
