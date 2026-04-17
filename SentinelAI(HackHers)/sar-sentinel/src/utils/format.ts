export function formatCurrency(amount: number): string {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(amount);
}

export function formatDate(dateString: string): string {
  return new Date(dateString).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
}

export function formatDateTime(dateString: string): string {
  return new Date(dateString).toLocaleString("en-US", { month: "short", day: "numeric", year: "numeric", hour: "2-digit", minute: "2-digit" });
}

export function getRiskColor(level: string): string {
  switch (level) {
    case "high":
    case "critical":
      return "text-risk-high";
    case "medium":
      return "text-risk-medium";
    case "low":
      return "text-risk-low";
    default:
      return "text-muted-foreground";
  }
}

export function getRiskBgColor(level: string): string {
  switch (level) {
    case "high":
    case "critical":
      return "bg-risk-high/10 text-risk-high border-risk-high/20";
    case "medium":
      return "bg-risk-medium/10 text-risk-medium border-risk-medium/20";
    case "low":
      return "bg-risk-low/10 text-risk-low border-risk-low/20";
    default:
      return "bg-muted text-muted-foreground";
  }
}

export function getStatusColor(status: string): string {
  switch (status) {
    case "open":
    case "new":
      return "bg-accent/10 text-accent border-accent/20";
    case "under_review":
    case "review":
    case "acknowledged":
      return "bg-risk-medium/10 text-risk-medium border-risk-medium/20";
    case "escalated":
      return "bg-risk-high/10 text-risk-high border-risk-high/20";
    case "closed":
    case "resolved":
    case "filed":
    case "approved":
      return "bg-risk-low/10 text-risk-low border-risk-low/20";
    case "draft":
      return "bg-muted text-muted-foreground";
    default:
      return "bg-muted text-muted-foreground";
  }
}
