import { create } from "zustand";
import {
  mockCases,
  mockTransactions,
  mockAlerts,
  mockReports,
  mockAuditTraces,
  type Case,
  type Transaction,
  type Alert,
  type SARReport,
  type AuditTrace,
} from "@/data/mockData";

interface AppState {
  cases: Case[];
  transactions: Transaction[];
  alerts: Alert[];
  reports: SARReport[];
  auditTraces: AuditTrace[];
  userRole: "analyst" | "compliance_officer" | "regulator";
  userName: string;
  setUserRole: (role: AppState["userRole"]) => void;
  setUserName: (name: string) => void;
  addReport: (report: SARReport) => void;
  getCaseById: (id: string) => Case | undefined;
  getTransactionsByCaseId: (caseId: string) => Transaction[];
  getAlertsByCaseId: (caseId: string) => Alert[];
  getReportById: (id: string) => SARReport | undefined;
  getReportByCaseId: (caseId: string) => SARReport | undefined;
  getAuditTraceByReportId: (reportId: string) => AuditTrace | undefined;
  updateReportNarrative: (reportId: string, section: string, content: string) => void;
  updateReportStatus: (reportId: string, status: SARReport["status"]) => void;
}

export const useAppStore = create<AppState>((set, get) => ({
  cases: mockCases,
  transactions: mockTransactions,
  alerts: mockAlerts,
  reports: mockReports,
  auditTraces: mockAuditTraces,
  userRole: "analyst",
  userName: "Sarah Chen",

  setUserRole: (role) => set({ userRole: role }),
  setUserName: (name) => set({ userName: name }),

  addReport: (report) =>
    set((state) => {
      const existing = state.reports.find((item) => item.id === report.id);
      if (existing) {
        return {
          reports: state.reports.map((item) => (item.id === report.id ? report : item)),
        };
      }

      return {
        reports: [report, ...state.reports],
      };
    }),

  getCaseById: (id) => get().cases.find((c) => c.id === id),
  getTransactionsByCaseId: (caseId) => get().transactions.filter((t) => t.caseId === caseId),
  getAlertsByCaseId: (caseId) => get().alerts.filter((a) => a.caseId === caseId),
  getReportById: (id) => get().reports.find((r) => r.id === id),
  getReportByCaseId: (caseId) => get().reports.find((r) => r.caseId === caseId),
  getAuditTraceByReportId: (reportId) => get().auditTraces.find((a) => a.reportId === reportId),

  updateReportNarrative: (reportId, section, content) =>
    set((state) => ({
      reports: state.reports.map((r) =>
        r.id === reportId ? { ...r, narrative: { ...r.narrative, [section]: content }, updatedAt: new Date().toISOString() } : r
      ),
    })),

  updateReportStatus: (reportId, status) =>
    set((state) => ({
      reports: state.reports.map((r) =>
        r.id === reportId ? { ...r, status, updatedAt: new Date().toISOString() } : r
      ),
    })),
}));
