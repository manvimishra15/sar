import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, Download, FileText, ShieldCheck } from "lucide-react";

import { PageContainer } from "@/components/layout/PageContainer";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import RecommendedActions from "@/components/RecommendedActions";
import { formatDateTime, getRiskBgColor } from "@/utils/format";

const STORAGE_KEY = "reports";

function extractSection(text: string, start: string, endMarkers: string[]) {
  const startIndex = text.indexOf(start);
  if (startIndex === -1) return "";

  const contentStart = startIndex + start.length;
  const nextIndexes = endMarkers.map((marker) => text.indexOf(marker, contentStart)).filter((index) => index >= 0);
  const endIndex = nextIndexes.length > 0 ? Math.min(...nextIndexes) : text.length;
  return text.slice(contentStart, endIndex).trim();
}

export default function ReportDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [report, setReport] = useState<any>(null);

  useEffect(() => {
    const reports = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    setReport(reports.find((entry: any) => entry.id === id));
  }, [id]);

  const sections = useMemo(() => {
    const sourceText = String(report?.text || "");
    return [
      {
        title: "Introduction",
        icon: "📄",
        content: extractSection(sourceText, "INTRODUCTION\n--------------------------------------------------", ["--------------------------------------------------\nTRANSACTION OVERVIEW"]) || "No introduction available.",
      },
      {
        title: "Transaction Overview",
        icon: "📊",
        content: [
          extractSection(sourceText, "TRANSACTION OVERVIEW\n--------------------------------------------------", ["--------------------------------------------------\nBEHAVIORAL ANALYSIS"]),
          extractSection(sourceText, "BEHAVIORAL ANALYSIS\n--------------------------------------------------", ["--------------------------------------------------\nRISK INDICATORS"]),
        ].filter(Boolean).join("\n\n") || "No transaction overview available.",
      },
      {
        title: "Risk Indicators",
        icon: "🚨",
        content: extractSection(sourceText, "RISK INDICATORS\n--------------------------------------------------", ["--------------------------------------------------\nCRYPTO ANALYSIS"]) || "No risk indicators available.",
      },
      {
        title: "Crypto Analysis",
        icon: "🪙",
        content: extractSection(sourceText, "CRYPTO ANALYSIS\n--------------------------------------------------", ["--------------------------------------------------\nCONCLUSION"]) || "No crypto analysis available.",
      },
      {
        title: "Conclusion",
        icon: "✅",
        content: extractSection(sourceText, "CONCLUSION\n--------------------------------------------------", []) || "No conclusion available.",
      },
    ];
  }, [report]);

  if (!report) {
    return (
      <PageContainer title="Report Not Found">
        <Link to="/reports">
          <Button variant="outline">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back
          </Button>
        </Link>
      </PageContainer>
    );
  }

  const handleDownload = () => {
    const blob = new Blob([report.text], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${report.id}.txt`;
    link.click();
    URL.revokeObjectURL(url);
  };

  const riskLevel = String(report.risk || "LOW").toLowerCase();

  return (
    <PageContainer
      title={report.id}
      subtitle={`SAR Report - ${report.name}`}
      action={
        <div className="flex items-center gap-2">
          <Button variant="outline" onClick={() => navigate(`/audit?case=${report.id}`)}>
            <ShieldCheck className="mr-2 h-4 w-4" />
            Open Audit Trail
          </Button>
          <Button variant="outline" onClick={handleDownload}>
            <Download className="mr-2 h-4 w-4" />
            Download SAR
          </Button>
        </div>
      }
    >
      <Link to="/reports" className="inline-flex items-center text-sm text-muted-foreground hover:text-foreground mb-6">
        <ArrowLeft className="mr-1 h-4 w-4" />
        Back to Reports
      </Link>

      <div className="grid md:grid-cols-5 gap-4 mb-8">
        <div className="rounded-lg border bg-card p-4">
          <div className="text-xs uppercase text-muted-foreground mb-1">Name</div>
          <div className="font-medium">{report.name}</div>
        </div>
        <div className="rounded-lg border bg-card p-4">
          <div className="text-xs uppercase text-muted-foreground mb-1">Account</div>
          <div className="font-medium">{report.account}</div>
        </div>
        <div className="rounded-lg border bg-card p-4">
          <div className="text-xs uppercase text-muted-foreground mb-1">Amount</div>
          <div className="font-medium">{Number(report.amount || 0).toLocaleString("en-NG")} NGN</div>
        </div>
        <div className="rounded-lg border bg-card p-4">
          <div className="text-xs uppercase text-muted-foreground mb-1">Risk</div>
          <Badge variant="outline" className={getRiskBgColor(riskLevel)}>{report.risk}</Badge>
        </div>
        <div className="rounded-lg border bg-card p-4">
          <div className="text-xs uppercase text-muted-foreground mb-1">Timestamp</div>
          <div className="font-medium">{formatDateTime(report.timestamp)}</div>
        </div>
      </div>

      <div className="space-y-6">
        {sections.map((section) => (
          <Card key={section.title} className="transition-shadow hover:shadow-md">
            <CardHeader>
              <CardTitle className="text-lg flex items-center gap-2">
                <FileText className="h-4 w-4 text-muted-foreground" />
                <span>{section.icon}</span>
                {section.title}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <pre className="whitespace-pre-wrap text-sm leading-relaxed text-foreground/80 font-sans">
                {section.content}
              </pre>
            </CardContent>
          </Card>
        ))}

        <RecommendedActions report={report} />
      </div>
    </PageContainer>
  );
}
