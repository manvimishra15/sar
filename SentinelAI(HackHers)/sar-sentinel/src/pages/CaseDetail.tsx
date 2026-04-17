import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { AlertTriangle, ArrowLeft, PenTool, UserCircle } from "lucide-react";

import { PageContainer } from "@/components/layout/PageContainer";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import NetworkGraph from "@/components/NetworkGraph";
import SimilarCases from "@/components/SimilarCases";
import { formatCurrency, formatDate, getRiskBgColor, getStatusColor } from "@/utils/format";
import { getAlertsFromReports, getCaseFromReports, getStoredReports } from "@/utils/reportSync";

export default function CaseDetail() {
  const { id } = useParams<{ id: string }>();
  const [reports, setReports] = useState<any[]>([]);

  useEffect(() => {
    const loadReports = () => setReports(getStoredReports());
    loadReports();
    window.addEventListener("storage", loadReports);
    window.addEventListener("reports-updated", loadReports);
    return () => {
      window.removeEventListener("storage", loadReports);
      window.removeEventListener("reports-updated", loadReports);
    };
  }, []);

  const caseData = useMemo(() => getCaseFromReports(reports, id || ""), [id, reports]);
  const report = caseData?.report;
  const caseAlerts = useMemo(
    () => getAlertsFromReports(reports).filter((alert) => alert.caseId === id),
    [id, reports],
  );

  if (!caseData || !report) {
    return (
      <PageContainer title="Case Not Found" subtitle="The requested case could not be found.">
        <Link to="/cases">
          <Button variant="outline">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Cases
          </Button>
        </Link>
      </PageContainer>
    );
  }

  const transaction = report.transaction;
  const syntheticTransactions = transaction ? [
    {
      id: transaction.transaction_id,
      date: report.createdAt || report.timestamp,
      type: transaction.transaction_type,
      amount: report.amount,
      fromAccount: transaction.account,
      toAccount: transaction.payment_channel,
      description: `${transaction.merchant_category} activity in ${transaction.location}`,
      flagReason: `${caseData.type} indicators detected`,
    },
  ] : [];

  return (
    <PageContainer
      title={caseData.caseNumber}
      subtitle={caseData.customerName}
      action={
        <div className="flex gap-3">
          <Link to={`/reports/${report.id}`}>
            <Button variant="outline">View SAR Report</Button>
          </Link>
          <Link to={`/audit?case=${report.id}`}>
            <Button>
              <PenTool className="mr-2 h-4 w-4" />
              Open Audit
            </Button>
          </Link>
        </div>
      }
    >
      <Link to="/cases" className="inline-flex items-center text-sm text-muted-foreground hover:text-foreground mb-6">
        <ArrowLeft className="mr-1 h-4 w-4" />
        Back to Cases
      </Link>

      <div className="grid md:grid-cols-4 gap-6 mb-8">
        <Card>
          <CardContent className="p-5">
            <p className="text-xs text-muted-foreground uppercase tracking-wider">Risk Level</p>
            <div className="mt-2">
              <Badge variant="outline" className={`${getRiskBgColor(caseData.riskLevel)} text-sm`}>{caseData.riskLevel}</Badge>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-5">
            <p className="text-xs text-muted-foreground uppercase tracking-wider">Status</p>
            <div className="mt-2">
              <Badge variant="outline" className={`${getStatusColor(caseData.status)} text-sm capitalize`}>{caseData.status.replace("_", " ")}</Badge>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-5">
            <p className="text-xs text-muted-foreground uppercase tracking-wider">Total Amount</p>
            <p className="mt-2 text-xl font-bold font-heading">{formatCurrency(caseData.totalAmount)}</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-5">
            <p className="text-xs text-muted-foreground uppercase tracking-wider">Transactions</p>
            <p className="mt-2 text-xl font-bold font-heading">{caseData.transactionCount}</p>
          </CardContent>
        </Card>
      </div>

      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            <UserCircle className="h-5 w-5 text-muted-foreground" />
            Case Summary
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-2 gap-6">
            <div className="space-y-3">
              <div><span className="text-sm text-muted-foreground">Customer ID:</span> <span className="text-sm font-medium ml-2">{caseData.customerId}</span></div>
              <div><span className="text-sm text-muted-foreground">Type:</span> <span className="text-sm font-medium ml-2">{caseData.type}</span></div>
              <div><span className="text-sm text-muted-foreground">Assigned To:</span> <span className="text-sm font-medium ml-2">{caseData.assignedTo}</span></div>
            </div>
            <div className="space-y-3">
              <div><span className="text-sm text-muted-foreground">Created:</span> <span className="text-sm font-medium ml-2">{formatDate(caseData.createdAt)}</span></div>
              <div><span className="text-sm text-muted-foreground">Updated:</span> <span className="text-sm font-medium ml-2">{formatDate(caseData.updatedAt)}</span></div>
            </div>
          </div>
          <p className="mt-4 text-sm text-muted-foreground bg-muted/50 rounded-lg p-4">{caseData.summary}</p>
        </CardContent>
      </Card>

      {syntheticTransactions.length > 0 && (
        <Card className="mb-8">
          <CardHeader>
            <CardTitle className="text-lg">Transactions</CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Date</TableHead>
                  <TableHead>Type</TableHead>
                  <TableHead>Amount</TableHead>
                  <TableHead>From</TableHead>
                  <TableHead>To</TableHead>
                  <TableHead>Description</TableHead>
                  <TableHead>Flag</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {syntheticTransactions.map((t) => (
                  <TableRow key={t.id}>
                    <TableCell className="text-sm">{formatDate(t.date)}</TableCell>
                    <TableCell className="text-sm">{t.type}</TableCell>
                    <TableCell className="font-medium">{formatCurrency(t.amount)}</TableCell>
                    <TableCell className="text-sm text-muted-foreground">{t.fromAccount}</TableCell>
                    <TableCell className="text-sm text-muted-foreground">{t.toAccount}</TableCell>
                    <TableCell className="text-sm">{t.description}</TableCell>
                    <TableCell>
                      <Badge variant="outline" className="bg-risk-high/10 text-risk-high border-risk-high/20 text-xs">
                        <AlertTriangle className="mr-1 h-3 w-3" />
                        {t.flagReason}
                      </Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      )}

      <NetworkGraph report={report} caseData={caseData} />

      <div className="mb-8">
        <SimilarCases caseData={caseData} report={report} />
      </div>

      {caseAlerts.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Related Alerts</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {caseAlerts.map((a) => (
              <div key={a.id} className="flex items-start gap-3 p-3 rounded-lg border">
                <Badge variant="outline" className={`${a.severity === "critical" ? "bg-risk-high/10 text-risk-high border-risk-high/20" : "bg-risk-medium/10 text-risk-medium border-risk-medium/20"} text-xs shrink-0 mt-0.5`}>
                  {a.type}
                </Badge>
                <div className="flex-1">
                  <p className="text-sm font-medium">{a.title}</p>
                  <p className="text-xs text-muted-foreground mt-1">{a.description}</p>
                  <div className="flex gap-2 mt-2">
                    {a.tags.map((tag) => <Badge key={tag} variant="secondary" className="text-xs">{tag}</Badge>)}
                  </div>
                </div>
                <span className="text-xs text-muted-foreground">{formatDate(a.createdAt)}</span>
              </div>
            ))}
          </CardContent>
        </Card>
      )}
    </PageContainer>
  );
}
