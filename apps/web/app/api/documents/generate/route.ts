import { NextRequest } from "next/server";

function absolutizeUrl(rawUrl: string | null | undefined, publicBackendUrl: string) {
  if (!rawUrl) {
    return null;
  }
  return rawUrl.startsWith("http") ? rawUrl : `${publicBackendUrl}${rawUrl}`;
}

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const internalBackendUrl = process.env.API_INTERNAL_BASE_URL || "http://127.0.0.1:8000";
    const publicBackendUrl = process.env.NEXT_PUBLIC_API_BASE_URL || internalBackendUrl;

    const backendRes = await fetch(`${internalBackendUrl}/api/v1/documents/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });

    const payload = await backendRes.json().catch(() => null);
    if (!backendRes.ok || payload?.error) {
      return Response.json(
        { success: false, error: payload?.error || "AI service temporarily unavailable. Please retry." },
        { status: backendRes.ok ? 500 : backendRes.status }
      );
    }

    if (payload?.type === "question") {
      return Response.json(
        { success: false, error: (payload.questions || []).join(" ") || "Missing required document details." },
        { status: 400 }
      );
    }

    if (payload?.type !== "document") {
      return Response.json({ success: false, error: "Unexpected document generation response." }, { status: 500 });
    }

    const downloadUrl = absolutizeUrl(payload.download_url, publicBackendUrl);

    return Response.json({
      success: true,
      data: {
        document: {
          title: body.template_slug,
          download_url: downloadUrl,
          rendered_html: `<pre>${String(payload.preview || "").replace(/[&<>]/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[char] || char))}</pre>`,
          preview: payload.preview || "",
        },
      },
    });
  } catch (err: unknown) {
    const message = err instanceof Error ? err.message : "Unknown error";
    return Response.json({ success: false, error: `Document generation failed: ${message}` }, { status: 500 });
  }
}
