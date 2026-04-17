import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Shield, FileText, Search, BarChart3, ArrowRight, Sparkles } from "lucide-react";

const features = [
  {
    icon: Sparkles,
    title: "AI-Powered SAR Generation",
    description: "Generate comprehensive SAR narratives in seconds with intelligent context analysis and regulatory compliance built in.",
  },
  {
    icon: Search,
    title: "Explainable Audit Trail",
    description: "Every AI decision traced and explained. Sentence-level transparency with full provenance tracking.",
  },
  {
    icon: BarChart3,
    title: "Risk Intelligence",
    description: "Advanced pattern detection across structuring, layering, trade-based laundering, and more.",
  },
];

export default function Landing() {
  return (
    <div className="min-h-screen bg-background">
      <nav className="flex items-center justify-between px-8 py-5 max-w-[1400px] mx-auto">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary">
            <Shield className="h-5 w-5 text-primary-foreground" />
          </div>
          <span className="font-heading text-xl font-bold">SentinelAI</span>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/login">
            <Button variant="outline">Login</Button>
          </Link>
          <Link to="/login?mode=signup">
            <Button>Signup <ArrowRight className="ml-1 h-4 w-4" /></Button>
          </Link>
        </div>
      </nav>

      <section className="relative overflow-hidden px-8 py-24 md:py-36">
        <div className="absolute inset-0 bg-gradient-to-br from-primary via-primary/95 to-accent/80" />
        <div className="absolute inset-0 opacity-10" style={{ backgroundImage: "radial-gradient(circle at 25% 50%, hsl(var(--premium)) 0%, transparent 50%)" }} />
        <div className="relative max-w-[1400px] mx-auto text-center">
          <div className="inline-flex items-center gap-2 rounded-full border border-primary-foreground/20 bg-primary-foreground/10 px-4 py-1.5 text-sm text-primary-foreground/80 mb-8">
            <Sparkles className="h-3.5 w-3.5" />
            AI-Powered Compliance
          </div>
          <h1 className="font-heading text-4xl md:text-6xl lg:text-7xl font-bold text-primary-foreground leading-tight max-w-4xl mx-auto">
            Intelligent SAR Narratives with <span className="text-premium">Full Transparency</span>
          </h1>
          <p className="mt-6 text-lg md:text-xl text-primary-foreground/70 max-w-2xl mx-auto leading-relaxed">
            Transform your AML compliance workflow with AI-generated suspicious activity reports,
            complete with sentence-level explainability and regulatory-ready audit trails.
          </p>
          <div className="mt-10 flex flex-col sm:flex-row gap-4 justify-center">
            <Link to="/login">
              <Button size="lg" className="bg-premium text-premium-foreground hover:bg-premium/90 text-base px-8 py-6">
                Login <ArrowRight className="ml-2 h-5 w-5" />
              </Button>
            </Link>
            <Link to="/login?mode=signup">
              <Button size="lg" variant="outline" className="border-primary-foreground/30 text-primary-foreground hover:bg-primary-foreground/10 text-base px-8 py-6">
                Signup
              </Button>
            </Link>
          </div>
        </div>
      </section>

      <section className="px-8 py-24 max-w-[1400px] mx-auto">
        <div className="text-center mb-16">
          <h2 className="font-heading text-3xl md:text-4xl font-bold">
            Built for Modern Compliance Teams
          </h2>
          <p className="mt-4 text-muted-foreground text-lg max-w-2xl mx-auto">
            Enterprise-grade tools that reduce SAR preparation time by 70% while maintaining
            full regulatory compliance and audit readiness.
          </p>
        </div>
        <div className="grid md:grid-cols-3 gap-8">
          {features.map((f) => (
            <div key={f.title} className="rounded-2xl border bg-card p-8 shadow-sm hover:shadow-md transition-shadow">
              <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-accent/10 mb-6">
                <f.icon className="h-6 w-6 text-accent" />
              </div>
              <h3 className="font-heading text-xl font-semibold mb-3">{f.title}</h3>
              <p className="text-muted-foreground leading-relaxed">{f.description}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="px-8 py-24 bg-primary">
        <div className="max-w-[1400px] mx-auto">
          <div className="grid md:grid-cols-2 gap-12 items-center">
            <div>
              <h2 className="font-heading text-3xl md:text-4xl font-bold text-primary-foreground">
                From Alert to Filing in Minutes
              </h2>
              <p className="mt-4 text-primary-foreground/70 text-lg leading-relaxed">
                Our AI analyzes transaction patterns, generates compliant narratives, and provides
                a complete audit trail all within a single workflow.
              </p>
              <div className="mt-8 space-y-4">
                {["Automated pattern detection", "Regulatory-compliant narratives", "Sentence-level explainability", "Human-in-the-loop approval"].map((item) => (
                  <div key={item} className="flex items-center gap-3 text-primary-foreground/80">
                    <div className="h-2 w-2 rounded-full bg-premium" />
                    <span>{item}</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="rounded-2xl bg-primary-foreground/5 border border-primary-foreground/10 p-8">
              <div className="space-y-4">
                <div className="flex items-center gap-3 mb-6">
                  <FileText className="h-5 w-5 text-premium" />
                  <span className="font-heading font-semibold text-primary-foreground">SAR-2024-001</span>
                  <span className="ml-auto rounded-full bg-risk-high/20 text-risk-high text-xs px-3 py-1 font-medium">High Risk</span>
                </div>
                {["Introduction", "Customer Profile", "Transaction Analysis", "Suspicious Indicators", "Conclusion"].map((s) => (
                  <div key={s} className="flex items-center gap-3 rounded-lg bg-primary-foreground/5 px-4 py-3">
                    <div className="h-2 w-2 rounded-full bg-premium/60" />
                    <span className="text-sm text-primary-foreground/60">{s}</span>
                    <span className="ml-auto text-xs text-risk-low">Generated</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="px-8 py-24 text-center">
        <h2 className="font-heading text-3xl md:text-4xl font-bold">
          Ready to Transform Your Compliance Workflow?
        </h2>
        <p className="mt-4 text-muted-foreground text-lg max-w-xl mx-auto">
          Join leading financial institutions using AI-powered SAR generation.
        </p>
        <div className="mt-8 flex items-center justify-center gap-3">
          <Link to="/login">
            <Button size="lg" className="text-base px-8 py-6">
              Login <ArrowRight className="ml-2 h-5 w-5" />
            </Button>
          </Link>
          <Link to="/login?mode=signup">
            <Button size="lg" variant="outline" className="text-base px-8 py-6">
              Signup
            </Button>
          </Link>
        </div>
      </section>

      <footer className="border-t px-8 py-8">
        <div className="max-w-[1400px] mx-auto flex items-center justify-between text-sm text-muted-foreground">
          <div className="flex items-center gap-2">
            <Shield className="h-4 w-4" />
            <span>SentinelAI © 2024</span>
          </div>
          <span>Enterprise AML Compliance Platform</span>
        </div>
      </footer>
    </div>
  );
}
