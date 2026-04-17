import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { PageContainer } from "@/components/layout/PageContainer";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { formatDateTime, getRiskBgColor } from "@/utils/format";

const STORAGE_KEY = "reports";

export default function Reports() {
  const navigate = useNavigate();
  const [reports, setReports] = useState<any[]>([]);

  useEffect(() => {
    const loadReports = () => {
      const storedReports = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
      setReports(storedReports);
    };

    loadReports();
    window.addEventListener("storage", loadReports);
    window.addEventListener("reports-updated", loadReports);
    return () => {
      window.removeEventListener("storage", loadReports);
      window.removeEventListener("reports-updated", loadReports);
    };
  }, []);

  return (
    <PageContainer title="Reports" subtitle="SAR reports and their current status.">
      <Card>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Case ID</TableHead>
                <TableHead>Name</TableHead>
                <TableHead>Account</TableHead>
                <TableHead>Risk</TableHead>
                <TableHead>Amount</TableHead>
                <TableHead>Score</TableHead>
                <TableHead>Timestamp</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {reports.map((report) => {
                const riskLevel = String(report.risk || "LOW").toLowerCase();
                return (
                  <TableRow
                    key={report.id}
                    className="cursor-pointer transition-colors hover:bg-muted/50"
                    onClick={() => navigate(`/reports/${report.id}`)}
                  >
                    <TableCell className="font-medium text-accent">{report.id}</TableCell>
                    <TableCell className="font-medium">{report.name}</TableCell>
                    <TableCell>{report.account}</TableCell>
                    <TableCell>
                      <Badge variant="outline" className={`${getRiskBgColor(riskLevel)} text-xs`}>
                        {report.risk}
                      </Badge>
                    </TableCell>
                    <TableCell>{Number(report.amount || 0).toLocaleString("en-NG")} NGN</TableCell>
                    <TableCell>{report.score}</TableCell>
                    <TableCell className="text-sm text-muted-foreground">{formatDateTime(report.timestamp)}</TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </PageContainer>
  );
}
