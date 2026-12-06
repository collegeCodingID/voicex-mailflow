"use client";

import { useEffect, useState } from "react";

export default function Home() {
  const [status, setStatus] = useState("Connecting...");

  useEffect(() => {
    fetch("/api/health")
      .then((response) => response.json())
      .then((data) => setStatus(data.status))
      .catch(() => setStatus("Backend unavailable"));
  }, []);

  return (
    <main className="min-h-screen bg-white p-8 text-black">
      <h1 className="text-3xl font-bold">
        VoiceX MailFlow
      </h1>

      <p className="mt-3 text-gray-500">
        Enterprise AI Email Automation Platform
      </p>

      <div className="mt-10 rounded-xl border p-6">
        <h2 className="text-xl font-semibold">
          System Status
        </h2>

        <p className="mt-3">
          Backend: {status}
        </p>

        <p className="mt-2">
          Database: SQLite3
        </p>

        <p className="mt-2">
          AI: Qwen integration pending
        </p>
      </div>
    </main>
  );
}