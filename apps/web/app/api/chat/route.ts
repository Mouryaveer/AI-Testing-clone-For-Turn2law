import { NextRequest, NextResponse } from "next/server";

function absolutizeUrl(rawUrl: string | null | undefined, publicBackendUrl: string) {
  if (!rawUrl) {
    return null;
  }
  return rawUrl.startsWith("http") ? rawUrl : `${publicBackendUrl}${rawUrl}`;
}

export async function POST(req: NextRequest) {
  try {
    const { messages, threadId } = await req.json();
    const currentMessage = messages[messages.length - 1]?.content ?? "";
    const internalBackendUrl = process.env.API_INTERNAL_BASE_URL || "http://127.0.0.1:8000";
    const publicBackendUrl = process.env.NEXT_PUBLIC_API_BASE_URL || internalBackendUrl;

    const backendRes = await fetch(`${internalBackendUrl}/api/v1/chat/threads/${threadId}/messages`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ role: "user", content: currentMessage }),
    });

    const payload = await backendRes.json().catch(() => null);
    if (!backendRes.ok || payload?.error) {
      return NextResponse.json(
        {
          type: "error",
          message: payload?.error || "AI service temporarily unavailable. Please retry.",
          error: payload?.error || "AI service temporarily unavailable. Please retry.",
        },
        { status: backendRes.ok ? 500 : backendRes.status }
      );
    }

    if (payload?.type === "answer") {
      return NextResponse.json({
        type: "answer",
        message: `${payload.content}\n\nDisclaimer: ${payload.disclaimer}`,
        content: payload.content,
        disclaimer: payload.disclaimer,
      });
    }

    if (payload?.type === "question") {
      const questions = Array.isArray(payload.questions) ? payload.questions : [];
      return NextResponse.json({
        type: "question",
        message: questions.join("\n"),
        questions,
      });
    }

    if (payload?.type === "document") {
      const downloadUrl = absolutizeUrl(payload.download_url, publicBackendUrl);
      return NextResponse.json({
        type: "document",
        message: `${payload.message}\n\n${payload.preview || ""}`.trim(),
        download_url: downloadUrl,
        preview: payload.preview || "",
      });
    }

    return NextResponse.json(
      {
        type: "error",
        message: "AI service temporarily unavailable. Please retry.",
        error: "AI service temporarily unavailable. Please retry.",
      },
      { status: 500 }
    );
  } catch (err: unknown) {
    const message = err instanceof Error ? err.message : "Unknown error";
    return NextResponse.json(
      {
        type: "error",
        message: `AI service temporarily unavailable. Please retry.`,
        error: message,
      },
      { status: 500 }
    );
  }
}
