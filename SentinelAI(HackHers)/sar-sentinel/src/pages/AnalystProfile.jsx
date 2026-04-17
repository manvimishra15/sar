import {
  BadgeCheck,
  Lock,
  ShieldAlert,
  ShieldCheck,
  UserCircle2,
  ScrollText,
  Eye,
  PencilLine,
  Database,
} from "lucide-react";

import { PageContainer } from "@/components/layout/PageContainer";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

const analyst = {
  name: "Sarah Chen",
  employee_id: "AML-78321",
  branch: "New York - Manhattan",
  role: "Senior AML Analyst",
  clearance: "Level 3 (Restricted Access)",
  aadhaar: "XXXX-XXXX-4821",
  last_login: "Mar 28, 2026 - 09:32 AM",
};

const activityLog = [
  {
    action: "Viewed SAR Report",
    case: "SAR-2024-001",
    time: "Mar 28, 10:15 AM",
    icon: Eye,
  },
  {
    action: "Edited SAR Conclusion",
    case: "SAR-2024-002",
    time: "Mar 28, 11:30 AM",
    icon: PencilLine,
  },
  {
    action: "Accessed Customer Profile",
    case: "CUS-88241",
    time: "Mar 28, 12:10 PM",
    icon: Database,
  },
  {
    action: "Generated SAR",
    case: "SAR-2024-010",
    time: "Mar 28, 01:05 PM",
    icon: ScrollText,
  },
];

const editHistory = [
  {
    item: "SAR-2024-001",
    change: "Conclusion modified",
    by: "Sarah Chen",
    time: "Mar 28, 09:30 PM",
  },
  {
    item: "SAR-2024-002",
    change: "Narrative summary refined",
    by: "Sarah Chen",
    time: "Mar 28, 08:05 PM",
  },
  {
    item: "SAR-2024-010",
    change: "Disposition notes updated",
    by: "Sarah Chen",
    time: "Mar 28, 06:40 PM",
  },
];

const accessibleData = ["Assigned Cases", "SAR Reports (limited)", "Alerts"];
const restrictedData = ["Full customer database", "Raw transaction logs", "Cross-branch access"];

function InfoRow({ label, value }) {
  return (
    <div className="flex items-center justify-between rounded-lg border bg-muted/20 px-4 py-3">
      <span className="text-sm text-muted-foreground">{label}</span>
      <span className="text-sm font-medium text-foreground">{value}</span>
    </div>
  );
}

export default function AnalystProfile() {
  return (
    <PageContainer
      title="Analyst Profile & Security"
      subtitle="This analyst operates under strict AML compliance protocols."
    >
      <div className="space-y-8">
        <Card>
          <CardContent className="p-6">
            <div className="flex flex-col gap-6 lg:flex-row lg:items-start lg:justify-between">
              <div className="flex items-start gap-4">
                <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-primary/10">
                  <UserCircle2 className="h-9 w-9 text-primary" />
                </div>
                <div>
                  <div className="flex flex-wrap items-center gap-3">
                    <h2 className="text-2xl font-bold font-heading">{analyst.name}</h2>
                    <Badge variant="outline" className="bg-risk-low/10 text-risk-low border-risk-low/20">
                      <BadgeCheck className="mr-1 h-3.5 w-3.5" />
                      Verified Analyst
                    </Badge>
                  </div>
                  <p className="mt-1 text-sm text-muted-foreground">{analyst.role}</p>
                  <p className="mt-2 text-xs uppercase tracking-[0.22em] text-muted-foreground">
                    Employee ID {analyst.employee_id}
                  </p>
                </div>
              </div>

              <div className="grid gap-3 sm:grid-cols-2 lg:min-w-[420px]">
                <InfoRow label="Branch" value={analyst.branch} />
                <InfoRow label="Clearance" value={analyst.clearance} />
                <InfoRow label="Identity Ref" value={analyst.aadhaar} />
                <InfoRow label="Last Login" value={analyst.last_login} />
              </div>
            </div>
          </CardContent>
        </Card>

        <div className="grid gap-8 xl:grid-cols-[1.1fr_0.9fr]">
          <div className="space-y-8">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-lg">
                  <Lock className="h-5 w-5 text-muted-foreground" />
                  Access Control
                </CardTitle>
              </CardHeader>
              <CardContent className="grid gap-6 lg:grid-cols-2">
                <div className="rounded-xl border border-risk-low/20 bg-risk-low/5 p-5">
                  <div className="mb-4 flex items-center gap-2">
                    <ShieldCheck className="h-4 w-4 text-risk-low" />
                    <span className="text-sm font-semibold text-risk-low">Accessible Data</span>
                  </div>
                  <div className="space-y-3">
                    {accessibleData.map((item) => (
                      <div key={item} className="flex items-center gap-3 text-sm">
                        <span className="flex h-6 w-6 items-center justify-center rounded-full bg-risk-low/15 text-risk-low">
                          ✓
                        </span>
                        <span>{item}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="rounded-xl border border-risk-high/20 bg-risk-high/5 p-5">
                  <div className="mb-4 flex items-center gap-2">
                    <ShieldAlert className="h-4 w-4 text-risk-high" />
                    <span className="text-sm font-semibold text-risk-high">Restricted</span>
                  </div>
                  <div className="space-y-3">
                    {restrictedData.map((item) => (
                      <div key={item} className="flex items-center gap-3 text-sm">
                        <span className="flex h-6 w-6 items-center justify-center rounded-full bg-risk-high/15 text-risk-high">
                          ✕
                        </span>
                        <span>{item}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-lg">
                  <ScrollText className="h-5 w-5 text-muted-foreground" />
                  Activity Log
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="relative space-y-4 pl-8 before:absolute before:left-3 before:top-1 before:h-[calc(100%-8px)] before:w-px before:bg-border">
                  {activityLog.map((entry) => {
                    const Icon = entry.icon;
                    return (
                      <div key={`${entry.action}-${entry.time}`} className="relative rounded-xl border bg-card p-4">
                        <div className="absolute -left-[21px] top-5 h-4 w-4 rounded-full border-4 border-background bg-accent" />
                        <div className="flex items-start gap-3">
                          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-muted">
                            <Icon className="h-4 w-4 text-muted-foreground" />
                          </div>
                          <div className="flex-1">
                            <div className="flex flex-wrap items-center gap-2">
                              <p className="text-sm font-medium">{entry.action}</p>
                              <Badge variant="outline" className="text-xs">{entry.case}</Badge>
                            </div>
                            <p className="mt-1 text-xs text-muted-foreground">{entry.time}</p>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </CardContent>
            </Card>
          </div>

          <div className="space-y-8">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-lg">
                  <ShieldAlert className="h-5 w-5 text-muted-foreground" />
                  Data Access Monitoring
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid gap-4 sm:grid-cols-3 xl:grid-cols-1">
                  <InfoRow label="Total Access Today" value="12" />
                  <InfoRow label="Sensitive Data Access" value="3" />
                  <InfoRow label="Unauthorized Attempts" value="0" />
                </div>

                <div className="rounded-xl border border-amber-200 bg-amber-50 p-4">
                  <p className="text-sm font-medium text-amber-900">All analyst actions are logged and monitored for compliance.</p>
                  <p className="mt-1 text-xs text-amber-800/80">
                    Security telemetry is retained for supervisory review and internal audit validation.
                  </p>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-lg">
                  <ScrollText className="h-5 w-5 text-muted-foreground" />
                  Edit History
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {editHistory.map((entry) => (
                  <div key={`${entry.item}-${entry.time}`} className="rounded-xl border bg-card p-4">
                    <p className="text-sm font-medium">{entry.item} → {entry.change}</p>
                    <div className="mt-2 flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
                      <span>By {entry.by}</span>
                      <span>{entry.time}</span>
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </PageContainer>
  );
}
