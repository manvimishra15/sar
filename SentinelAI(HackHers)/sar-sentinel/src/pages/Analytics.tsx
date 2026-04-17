import { PageContainer } from "@/components/layout/PageContainer";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { monthlyRiskData, caseVolumeData, typologyDistribution } from "@/data/mockData";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  LineChart, Line, PieChart, Pie, Cell, Legend,
} from "recharts";

const COLORS = ["hsl(0, 84%, 60%)", "hsl(38, 92%, 50%)", "hsl(174, 58%, 40%)", "hsl(213, 95%, 58%)", "hsl(39, 35%, 59%)", "hsl(215, 20%, 65%)"];

export default function Analytics() {
  return (
    <PageContainer title="Analytics" subtitle="Risk trends, case volumes, and typology distribution.">
      <div className="grid lg:grid-cols-2 gap-8 mb-8">
        <Card>
          <CardHeader><CardTitle className="text-lg">Risk Distribution by Month</CardTitle></CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={monthlyRiskData}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="high" fill="hsl(0, 84%, 60%)" name="High" radius={[2, 2, 0, 0]} />
                <Bar dataKey="medium" fill="hsl(38, 92%, 50%)" name="Medium" radius={[2, 2, 0, 0]} />
                <Bar dataKey="low" fill="hsl(142, 71%, 45%)" name="Low" radius={[2, 2, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle className="text-lg">Cases & SAR Filings Over Time</CardTitle></CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={caseVolumeData}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Line type="monotone" dataKey="cases" stroke="hsl(213, 95%, 58%)" strokeWidth={2} name="Cases" />
                <Line type="monotone" dataKey="sars" stroke="hsl(39, 35%, 59%)" strokeWidth={2} name="SARs Filed" />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader><CardTitle className="text-lg">Typology Distribution</CardTitle></CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={350}>
            <PieChart>
              <Pie data={typologyDistribution} cx="50%" cy="50%" outerRadius={120} dataKey="value" label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}>
                {typologyDistribution.map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>
    </PageContainer>
  );
}
