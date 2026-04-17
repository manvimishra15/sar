import { useEffect, useMemo, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Search } from "lucide-react";

import { PageContainer } from "@/components/layout/PageContainer";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { formatCurrency, formatDate, getRiskBgColor, getStatusColor } from "@/utils/format";
import { getCasesFromReports, getStoredReports } from "@/utils/reportSync";

export default function Cases() {
  const location = useLocation();
  const [reports, setReports] = useState<any[]>([]);
  const [search, setSearch] = useState("");
  const params = new URLSearchParams(location.search);
  const urlRiskFilter = params.get("risk");
  const initialRiskFilter = urlRiskFilter ? urlRiskFilter.toLowerCase() : "all";
  const [riskFilter, setRiskFilter] = useState<string>(initialRiskFilter);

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

  useEffect(() => {
    setRiskFilter(urlRiskFilter ? urlRiskFilter.toLowerCase() : "all");
  }, [urlRiskFilter]);

  const sourceCases = useMemo(() => getCasesFromReports(reports), [reports]);

  const filteredReports = urlRiskFilter
    ? sourceCases.filter((c) => c.report?.risk === urlRiskFilter)
    : sourceCases;

  const filtered = filteredReports.filter((c) => {
    const matchSearch = c.customerName.toLowerCase().includes(search.toLowerCase()) ||
      c.caseNumber.toLowerCase().includes(search.toLowerCase());
    const matchRisk = riskFilter === "all" || c.riskLevel === riskFilter;
    return matchSearch && matchRisk;
  });

  return (
    <PageContainer title="Cases" subtitle="Manage and review suspicious activity cases.">
      {urlRiskFilter ? (
        <p className="mb-4 text-sm text-muted-foreground">Showing {urlRiskFilter} Risk Cases</p>
      ) : null}
      <div className="flex flex-col gap-4 mb-6 sm:flex-row">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input placeholder="Search cases..." value={search} onChange={(e) => setSearch(e.target.value)} className="pl-10" />
        </div>
        <div className="flex gap-2">
          {["all", "high", "medium", "low"].map((r) => (
            <Button key={r} variant={riskFilter === r ? "default" : "outline"} size="sm" onClick={() => setRiskFilter(r)} className="capitalize">
              {r === "all" ? "All" : r}
            </Button>
          ))}
        </div>
      </div>

      <Card>
        <CardContent className="p-0">
          {filtered.length === 0 ? (
            <div className="p-8 text-sm text-muted-foreground">
              No data available. Generate SAR to begin.
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Case ID</TableHead>
                  <TableHead>Customer Name</TableHead>
                  <TableHead>Type</TableHead>
                  <TableHead>Risk</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Amount</TableHead>
                  <TableHead>Assigned To</TableHead>
                  <TableHead>Updated date</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filtered.map((c) => (
                  <TableRow key={c.id} className="cursor-pointer hover:bg-muted/50">
                    <TableCell>
                      <Link to={`/cases/${c.id}`} className="font-medium text-accent hover:underline">{c.caseNumber}</Link>
                    </TableCell>
                    <TableCell className="font-medium">{c.customerName}</TableCell>
                    <TableCell>{c.type}</TableCell>
                    <TableCell>
                      <Badge variant="outline" className={`${getRiskBgColor(c.riskLevel)} text-xs`}>
                        {c.riskLevel}
                      </Badge>
                    </TableCell>
                    <TableCell>
                      <Badge variant="outline" className={`${getStatusColor(c.status)} text-xs capitalize`}>
                        {c.status.replace("_", " ")}
                      </Badge>
                    </TableCell>
                    <TableCell>{formatCurrency(c.totalAmount)}</TableCell>
                    <TableCell className="text-muted-foreground">{c.assignedTo}</TableCell>
                    <TableCell className="text-sm text-muted-foreground">{formatDate(c.updatedAt)}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </PageContainer>
  );
}
