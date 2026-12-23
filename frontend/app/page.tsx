"use client";

import { useState } from "react";

type UploadResult = {
  message: string;
  track_id: string;
  original_filename: string;
  stored_filename: string;
  size_bytes: number;
};

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<UploadResult | null>(null);
  const [error, setError] = useState("");

  async function uploadTrack() {
    if (!file) {
      setError("Please select an audio file");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL}/tracks/`,
        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Upload failed"
        );
      }

      setResult(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Upload failed"
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen flex flex-col items-center justify-center p-6">
      <h1 className="text-5xl font-bold">
        SoundScape
      </h1>

      <p className="mt-3 text-gray-500">
        AI-powered music intelligence
      </p>

      <div className="mt-10 border rounded-xl p-8 w-full max-w-lg">
        <h2 className="text-2xl font-semibold">
          Upload a track
        </h2>

        <input
          type="file"
          accept=".mp3,.wav"
          className="mt-6 w-full"
          disabled={loading}
          onChange={(e) => {
            setFile(e.target.files?.[0] || null);
            setResult(null);
            setError("");
          }}
        />

        <button
          onClick={uploadTrack}
          disabled={loading || !file}
          className="mt-6 w-full bg-blue-600 text-white rounded-lg p-3 disabled:opacity-50"
        >
          {loading ? "Uploading..." : "Upload Track"}
        </button>

        {error && (
          <p className="mt-4 text-red-500">{error}</p>
        )}

        {result && (
          <div className="mt-6">
            <p className="text-green-500 font-semibold">
              {result.message}
            </p>

            <p className="mt-2 break-all">
              Filename: {result.original_filename}
            </p>

            <p>
              Size: {(result.size_bytes / 1024 / 1024).toFixed(2)} MiB
            </p>

            <p className="break-all">
              Track ID: {result.track_id}
            </p>
          </div>
        )}
      </div>
    </main>
  );
}