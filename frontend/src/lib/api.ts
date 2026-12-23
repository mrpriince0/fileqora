export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
export const MAX_MB = Number(process.env.NEXT_PUBLIC_MAX_FILE_MB ?? 50);

export type JobRef = { job_id: string; token: string };
export type JobStatus = {
  status: "queued" | "processing" | "done" | "failed";
  error: string | null; note: string | null; filename: string | null;
  input_bytes: number; output_bytes: number | null;
};

/** XHR is used because fetch cannot report upload progress. */
export function upload(slug: string, files: File[], options: object, onProgress: (p: number) => void): Promise<JobRef> {
  return new Promise((resolve, reject) => {
    const form = new FormData();
    files.forEach((f) => form.append("files", f));
    form.append("options", JSON.stringify(options));
    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${API}/api/v1/tools/${slug}`);
    xhr.upload.onprogress = (e) => e.lengthComputable && onProgress(Math.round((e.loaded / e.total) * 100));
    xhr.onerror = () => reject(new Error("Cannot reach the processing server. Please try again."));
    xhr.onload = () => {
      let body: { detail?: unknown } & Partial<JobRef> = {};
      try { body = JSON.parse(xhr.responseText); } catch { /* non-JSON error page */ }
      if (xhr.status === 202) resolve(body as JobRef);
      else reject(new Error(typeof body.detail === "string" ? body.detail : "Upload failed."));
    };
    xhr.send(form);
  });
}

export async function jobStatus(job: JobRef): Promise<JobStatus> {
  const res = await fetch(`${API}/api/v1/jobs/${job.job_id}?token=${job.token}`, { cache: "no-store" });
  if (!res.ok) throw new Error("The job was not found. It may have expired.");
  return res.json();
}

export const downloadUrl = (job: JobRef) => `${API}/api/v1/jobs/${job.job_id}/download?token=${job.token}`;
export const deleteJob = (job: JobRef) =>
  fetch(`${API}/api/v1/jobs/${job.job_id}?token=${job.token}`, { method: "DELETE" });

export const formatBytes = (n: number) =>
  n < 1024 ? `${n} B` : n < 1048576 ? `${(n / 1024).toFixed(1)} KB` : `${(n / 1048576).toFixed(2)} MB`;
