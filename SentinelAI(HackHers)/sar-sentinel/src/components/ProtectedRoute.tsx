import { Navigate, useLocation } from "react-router-dom";

export default function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const location = useLocation();

  let token: string | null = null;
  try {
    token = localStorage.getItem("token");
  } catch (error) {
    console.error("ProtectedRoute token check failed:", error);
  }

  if (!token) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  return <>{children}</>;
}
