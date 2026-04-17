import { useEffect, useMemo, useState } from "react";
import { Bell } from "lucide-react";

import { PageContainer } from "@/components/layout/PageContainer";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { formatDate, getStatusColor } from "@/utils/format";
import { getAlertsFromReports, getStoredReports } from "@/utils/reportSync";

export default function Alerts() {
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

  const alerts = useMemo(() => getAlertsFromReports(reports), [reports]);

  return (
    <PageContainer title="Alerts" subtitle="Monitor and manage compliance alerts.">
      <div className="space-y-4">
        {alerts.length === 0 ? (
          <Card>
            <CardContent className="p-8 text-sm text-muted-foreground">
              No data available. Generate SAR to begin.
            </CardContent>
          </Card>
        ) : (
          alerts.map((alert) => (
            <Card key={alert.id} className="transition-shadow hover:shadow-md">
              <CardContent className="p-6">
                <div className="flex items-start gap-4">
                  <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-muted">
                    <Bell className="h-5 w-5 text-muted-foreground" />
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="mb-2 flex items-center gap-3">
                      <Badge variant="outline" className={`${alert.severity === "critical" ? "bg-risk-high/10 text-risk-high border-risk-high/20" : "bg-risk-medium/10 text-risk-medium border-risk-medium/20"} text-xs`}>
                        {alert.type}
                      </Badge>
                      <span className="text-sm font-medium">{alert.title}</span>
                      <Badge variant="outline" className={`${getStatusColor(alert.status)} ml-auto text-xs`}>
                        {alert.status}
                      </Badge>
                    </div>
                    <p className="text-sm text-muted-foreground">{alert.description}</p>
                    <div className="mt-3 flex items-center gap-2">
                      {alert.tags.map((tag: string) => (
                        <Badge key={tag} variant="secondary" className="text-xs">{tag}</Badge>
                      ))}
                      <span className="ml-auto text-xs text-muted-foreground">{formatDate(alert.createdAt)}</span>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))
        )}
      </div>
    </PageContainer>
  );
}
