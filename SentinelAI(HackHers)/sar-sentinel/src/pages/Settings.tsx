import { PageContainer } from "@/components/layout/PageContainer";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Switch } from "@/components/ui/switch";
import { useAppStore } from "@/store/useAppStore";
import { toast } from "sonner";

export default function SettingsPage() {
  const { userRole, userName, setUserRole, setUserName } = useAppStore();

  return (
    <PageContainer title="Settings" subtitle="Manage your account and preferences.">
      <div className="max-w-2xl space-y-8">
        <Card>
          <CardHeader><CardTitle className="text-lg">Profile</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label>Full Name</Label>
              <Input value={userName} onChange={(e) => setUserName(e.target.value)} />
            </div>
            <div className="space-y-2">
              <Label>Role</Label>
              <Select value={userRole} onValueChange={(v: any) => setUserRole(v)}>
                <SelectTrigger><SelectValue /></SelectTrigger>
                <SelectContent>
                  <SelectItem value="analyst">AML Analyst</SelectItem>
                  <SelectItem value="compliance_officer">Compliance Officer</SelectItem>
                  <SelectItem value="regulator">Regulator</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <Button onClick={() => toast.success("Profile saved")}>Save Changes</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle className="text-lg">Preferences</CardTitle></CardHeader>
          <CardContent className="space-y-6">
            <div className="flex items-center justify-between">
              <div><Label>Email Notifications</Label><p className="text-xs text-muted-foreground mt-1">Receive alerts via email</p></div>
              <Switch defaultChecked />
            </div>
            <div className="flex items-center justify-between">
              <div><Label>Auto-generate SAR Drafts</Label><p className="text-xs text-muted-foreground mt-1">AI generates drafts for high-risk cases</p></div>
              <Switch defaultChecked />
            </div>
            <div className="flex items-center justify-between">
              <div><Label>Dark Mode</Label><p className="text-xs text-muted-foreground mt-1">Switch to dark theme</p></div>
              <Switch />
            </div>
          </CardContent>
        </Card>
      </div>
    </PageContainer>
  );
}
