const AUTH_BASE_URL = "http://127.0.0.1:8001/auth";

export async function login(data) {
  try {
    const res = await fetch(`${AUTH_BASE_URL}/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });

    const payload = await res.json();
    if (!res.ok) {
      throw new Error(payload?.detail || "Login failed");
    }

    return payload;
  } catch (error) {
    console.error("login failed:", error);
    return { error: error instanceof Error ? error.message : "Login failed" };
  }
}

export async function signup(data) {
  try {
    const res = await fetch(`${AUTH_BASE_URL}/signup`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });

    const payload = await res.json();
    if (!res.ok) {
      throw new Error(payload?.detail || "Signup failed");
    }

    return payload;
  } catch (error) {
    console.error("signup failed:", error);
    return { error: error instanceof Error ? error.message : "Signup failed" };
  }
}
