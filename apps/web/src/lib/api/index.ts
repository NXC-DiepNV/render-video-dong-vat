import type { components, paths } from "./schema";
import { useEffect, useState } from "react";
type S = components["schemas"];
export type Run = S["Run"];
export type Scene = NonNullable<Run["scenes"]>[number];
export type Health = S["Health"];
export type Edit = S["Edit"];
export type Accepted = S["Accepted"];
export type HistoryPage = S["RunList"];
export type RunEvent = S["Event"];
export type Title =
  paths["/runs"]["post"]["requestBody"]["content"]["application/json"];
export const states: Record<S["State"], string> = {
  queued: "Đang chờ",
  researching: "Tìm nguồn",
  writing: "Viết lời kể",
  planning: "Phân cảnh",
  previewing: "Kiểm tra hình",
  rendering: "Dựng cảnh",
  muxing: "Ghép âm và chữ",
  checking: "Kiểm tra phim",
  ready: "Hoàn tất",
  needs_asset: "Thiếu hình",
  needs_sources: "Thiếu nguồn",
  failed: "Gặp lỗi",
  cancelling: "Đang hủy",
  cancelled: "Đã hủy",
};
// Older workers used needs_asset for both unavailable artwork and failed review.
export function legacySceneError(r: Run) {
  return (
    r.state === "needs_asset" &&
    r.error?.stage === "writing" &&
    !r.error.details?.reason
  );
}
export function runLabel(r: Run) {
  if (legacySceneError(r)) return "Cần kiểm tra cảnh";
  return r.error?.code === "invalid_story"
    ? "Kịch bản chưa đạt"
    : states[r.state];
}
export const finished = (s: Run["state"]) =>
  ["ready", "needs_sources", "needs_asset", "failed", "cancelled"].includes(s);
export async function api<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const res = await fetch("/api/v1" + path, { cache: "no-store", ...options });
  const data = await res.json();
  if (!res.ok)
    throw Object.assign(
      new Error(data.message || "Không nhận được phản hồi."),
      { status: res.status },
    );
  return data;
}
export function send(path: string, body?: Title | Edit, key?: string) {
  return api<Accepted>(path, {
    method: body && "lines" in body ? "PATCH" : "POST",
    headers: {
      "Content-Type": "application/json",
      "Idempotency-Key": key || crypto.randomUUID(),
    },
    body: body && JSON.stringify(body),
  });
}
export function usePoll<T>(path: string, delay = 2000) {
  const [data, set] = useState<T>();
  const [error, fail] = useState("");
  useEffect(() => {
    let timer: ReturnType<typeof setTimeout>;
    const ctrl = new AbortController();
    async function poll() {
      let done = false;
      try {
        const next = await api<T>(path, { signal: ctrl.signal });
        if (ctrl.signal.aborted) return;
        set(next);
        fail("");
        if (next && typeof next === "object" && "state" in next)
          done = finished(next.state as Run["state"]);
      } catch (e) {
        const status = (e as { status?: number }).status;
        done = status === 404 || status === 422 || status === 403;
        if (!ctrl.signal.aborted)
          fail(done ? (e as Error).message : "Mất kết nối. Đang thử lại…");
      }
      if (!done && !ctrl.signal.aborted)
        timer = setTimeout(poll, document.hidden ? 15000 : delay);
    }
    poll();
    return () => {
      ctrl.abort();
      clearTimeout(timer);
    };
  }, [path, delay]);
  return { data, error };
}
export const dateVN = (s: string) =>
  new Date(s).toLocaleString("vi-VN", {
    timeZone: "Asia/Ho_Chi_Minh",
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
