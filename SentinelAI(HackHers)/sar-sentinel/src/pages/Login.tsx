import { FormEvent, useMemo, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { Shield } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

export default function Login() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const mode = useMemo(() => searchParams.get("mode") === "signup" ? "signup" : "login", [searchParams]);

  const handleModeChange = (nextMode: "login" | "signup") => {
    setError("");
    setSearchParams(nextMode === "signup" ? { mode: "signup" } : {});
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setLoading(true);
    setError("");

    try {
      localStorage.setItem("token", "dummy");
      navigate("/dashboard");
    } catch (submitError) {
      console.error("Navigation submit failed:", submitError);
      setError("Unable to open dashboard right now.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background flex items-center justify-center px-6 py-12">
      <div className="w-full max-w-md space-y-6">
        <div className="flex items-center justify-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-primary">
            <Shield className="h-6 w-6 text-primary-foreground" />
          </div>
          <div>
            <div className="font-heading text-2xl font-bold">SentinelAI</div>
            <div className="text-sm text-muted-foreground">AML access portal</div>
          </div>
        </div>

        <Card>
          <CardHeader className="space-y-4">
            <div className="flex gap-2">
              <Button type="button" variant={mode === "login" ? "default" : "outline"} className="flex-1" onClick={() => handleModeChange("login")}>Login</Button>
              <Button type="button" variant={mode === "signup" ? "default" : "outline"} className="flex-1" onClick={() => handleModeChange("signup")}>Signup</Button>
            </div>
            <CardTitle>{mode === "signup" ? "Create your account" : "Welcome back"}</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="email">Email</Label>
                <Input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
              </div>
              <div className="space-y-2">
                <Label htmlFor="password">Password</Label>
                <Input id="password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
              </div>
              {error ? <p className="text-sm text-destructive">{error}</p> : null}
              <Button type="submit" className="w-full" disabled={loading}>
                {loading ? "Please wait..." : mode === "signup" ? "Create account" : "Login"}
              </Button>
            </form>
          </CardContent>
        </Card>

        <div className="text-center text-sm text-muted-foreground">
          <Link to="/" className="hover:underline">Back to landing page</Link>
        </div>
      </div>
    </div>
  );
}
