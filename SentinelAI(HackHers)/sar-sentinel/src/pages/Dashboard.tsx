import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { AlertTriangle, FileText, Shield, Sparkles, TrendingUp } from "lucide-react";
import { Cell, Pie, PieChart } from "recharts";

import { PageContainer } from "@/components/layout/PageContainer";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { ChartContainer, ChartLegend, ChartLegendContent, ChartTooltip, ChartTooltipContent } from "@/components/ui/chart";
import RiskMap from "@/components/RiskMap";
import { formatDate, getStatusColor } from "@/utils/format";
import { getAlertsFromReports, getRecentReports, getReportStats, getStoredReports } from "@/utils/reportSync";

const chartConfig = {
  high: { label: "High", color: "#dc2626" },
  medium: { label: "Medium", color: "#f59e0b" },
  low: { label: "Low", color: "#16a34a" },
};

export default function Dashboard() {
  const navigate = useNavigate();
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

  const stats = getReportStats(reports);
  const alerts = getAlertsFromReports(reports).slice(0, 5);
  const recentReports = getRecentReports(reports);

  return (
    <PageContainer title="Welcome back" subtitle="Here's your compliance overview for today.">
      <div className="grid grid-cols-1 gap-6 mb-10 md:grid-cols-4">
        <Card className="border-l-4 border-l-risk-high">
          <CardContent className="p-6 cursor-pointer" onClick={() => navigate("/cases?risk=HIGH")}>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">High Risk Cases</p>
                <p className="mt-1 text-3xl font-bold font-heading">{stats.high}</p>
              </div>
              <AlertTriangle className="h-8 w-8 text-risk-high/40" />
            </div>
          </CardContent>
        </Card>
        <Card className="border-l-4 border-l-risk-medium">
          <CardContent className="p-6 cursor-pointer" onClick={() => navigate("/cases?risk=MEDIUM")}>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Medium Risk Cases</p>
                <p className="mt-1 text-3xl font-bold font-heading">{stats.medium}</p>
              </div>
              <TrendingUp className="h-8 w-8 text-risk-medium/40" />
            </div>
          </CardContent>
        </Card>
        <Card className="border-l-4 border-l-risk-low">
          <CardContent className="p-6 cursor-pointer" onClick={() => navigate("/cases?risk=LOW")}>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Low Risk Cases</p>
                <p className="mt-1 text-3xl font-bold font-heading">{stats.low}</p>
              </div>
              <Shield className="h-8 w-8 text-risk-low/40" />
            </div>
          </CardContent>
        </Card>
        <Card className="border-l-4 border-l-accent">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Pending Alerts</p>
                <p className="mt-1 text-3xl font-bold font-heading">{stats.pendingAlerts}</p>
              </div>
              <AlertTriangle className="h-8 w-8 text-accent/40" />
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="mb-8 grid gap-8 xl:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Risk Distribution</CardTitle>
          </CardHeader>
          <CardContent>
            {reports.length === 0 ? (
              <div className="rounded-lg border border-dashed p-8 text-sm text-muted-foreground">
                No data available. Generate SAR to begin.
              </div>
            ) : (
              <ChartContainer config={chartConfig} className="mx-auto h-[280px] max-w-[420px]">
                <PieChart>
                  <ChartTooltip content={<ChartTooltipContent hideLabel nameKey="name" />} />
                  <Pie data={stats.chartData} dataKey="value" nameKey="name" innerRadius={62} outerRadius={92} paddingAngle={4}>
                    {stats.chartData.map((entry) => (
                      <Cell key={entry.name} fill={entry.fill} />
                    ))}
                  </Pie>
                  <ChartLegend content={<ChartLegendContent nameKey="name" />} />
                </PieChart>
              </ChartContainer>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Geographic Risk Map</CardTitle>
          </CardHeader>
          <CardContent>
            <RiskMap />
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-8 md:grid-cols-3">
        <Card className="md:col-span-1">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg">
              <Sparkles className="h-5 w-5 text-premium" />
              AI Insights
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="rounded-lg bg-risk-high/5 border border-risk-high/10 p-4">
              <p className="text-sm font-medium text-risk-high">High-Risk Cases Ready for Review</p>
              <p className="text-xs text-muted-foreground mt-1">{stats.high} high-risk SAR cases currently require analyst attention.</p>
            </div>
            <div className="rounded-lg bg-risk-medium/5 border border-risk-medium/10 p-4">
              <p className="text-sm font-medium text-risk-medium">Medium-Risk Monitoring</p>
              <p className="text-xs text-muted-foreground mt-1">{stats.medium} medium-risk cases remain in the active surveillance queue.</p>
            </div>
            <div className="rounded-lg bg-accent/5 border border-accent/10 p-4">
              <p className="text-sm font-medium text-accent">Pending Alert Load</p>
              <p className="text-xs text-muted-foreground mt-1">{stats.pendingAlerts} report-driven alerts are currently open across dashboard monitoring.</p>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Recent Alerts</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {alerts.length === 0 ? (
              <div className="rounded-lg border border-dashed p-6 text-sm text-muted-foreground">
                No data available. Generate SAR to begin.
              </div>
            ) : (
              alerts.map((alert) => (
                <Link key={alert.id} to="/alerts" className="block">
                  <div className="flex items-start gap-3 rounded-lg p-3 transition-colors hover:bg-muted/50">
                    <Badge variant="outline" className={`${alert.severity === "critical" ? "bg-risk-high/10 text-risk-high border-risk-high/20" : "bg-risk-medium/10 text-risk-medium border-risk-medium/20"} text-xs shrink-0 mt-0.5`}>
                      {alert.type}
                    </Badge>
                    <div className="min-w-0">
                      <p className="text-sm font-medium truncate">{alert.title}</p>
                      <p className="text-xs text-muted-foreground truncate">{alert.description}</p>
                    </div>
                  </div>
                </Link>
              ))
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg">
              <FileText className="h-5 w-5 text-muted-foreground" />
              Recent Reports
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {recentReports.length === 0 ? (
              <div className="rounded-lg border border-dashed p-6 text-sm text-muted-foreground">
                No data available. Generate SAR to begin.
              </div>
            ) : (
              recentReports.map((report) => (
                <Link key={report.id} to={`/reports/${report.id}`} className="block">
                  <div className="flex items-center justify-between rounded-lg p-3 transition-colors hover:bg-muted/50">
                    <div>
                      <p className="text-sm font-medium">{report.id}</p>
                      <p className="text-xs text-muted-foreground">{report.name}</p>
                    </div>
                    <div className="text-right">
                      <Badge variant="outline" className={`${getStatusColor(report.status)} text-xs`}>
                        {report.status}
                      </Badge>
                      <p className="text-xs text-muted-foreground mt-1">
                        {formatDate(report.updatedAt || report.createdAt || report.timestamp)}
                      </p>
                    </div>
                  </div>
                </Link>
              ))
            )}
          </CardContent>
        </Card>
      </div>
    </PageContainer>
  );
}
