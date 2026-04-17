const BASE_URL = "http://127.0.0.1:8001";

export async function predictTransaction(data) {
  try {
    const res = await fetch(`${BASE_URL}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });

    if (!res.ok) {
      throw new Error(`Predict request failed with status ${res.status}`);
    }

    return await res.json();
  } catch (error) {
    console.error("predictTransaction failed:", error);
    return null;
  }
}

export async function getCases() {
  try {
    const res = await fetch(`${BASE_URL}/cases`);

    if (!res.ok) {
      throw new Error(`Cases request failed with status ${res.status}`);
    }

    return await res.json();
  } catch (error) {
    console.error("getCases failed:", error);
    return null;
  }
}

export async function getAlerts() {
  try {
    const res = await fetch(`${BASE_URL}/alerts`);

    if (!res.ok) {
      throw new Error(`Alerts request failed with status ${res.status}`);
    }

    return await res.json();
  } catch (error) {
    console.error("getAlerts failed:", error);
    return null;
  }
}

export async function getReports() {
  try {
    const res = await fetch(`${BASE_URL}/reports`);

    if (!res.ok) {
      throw new Error(`Reports request failed with status ${res.status}`);
    }

    return await res.json();
  } catch (error) {
    console.error("getReports failed:", error);
    return null;
  }
}

export async function getReportById(id) {
  try {
    const res = await fetch(`${BASE_URL}/reports/${id}`);

    if (!res.ok) {
      throw new Error(`Report detail request failed with status ${res.status}`);
    }

    return await res.json();
  } catch (error) {
    console.error("getReportById failed:", error);
    return null;
  }
}

export async function downloadReport(id) {
  try {
    const res = await fetch(`${BASE_URL}/reports/${id}/download`);

    if (!res.ok) {
      throw new Error(`Report download failed with status ${res.status}`);
    }

    return await res.text();
  } catch (error) {
    console.error("downloadReport failed:", error);
    return null;
  }
}
