"use client";
import { providerLabel } from "@/lib/providers";

import { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowLeft } from "lucide-react";
import { api, usePoll, Run, states, finished, RunEvent, send } from "@/lib/api";
import { Review } from "@/features/review/Review";
export function RunPage({ id }: { id: string }) {
  const path = "/runs/" + id;
  const { data: r, error } = usePoll<Run>(path);
  const [message, fail] = useState("");
  const [busy, set] = useState(false);
  const [events, update] = useState<RunEvent[]>([]);
  const cursor = useRef(0),
    retryKey = useRef("");
  const route = useRouter();
  useEffect(() => {
    if (!r) return;
    const ctrl = new AbortController();
    api<RunEvent[]>(path + "/events?after=" + cursor.current, {
      signal: ctrl.signal,
    })
      .then((next) => {
        if (!ctrl.signal.aborted && next.length) {
          cursor.current = next[next.length - 1].id;
          update((old) => [...old, ...next]);
        }
      })
      .catch(() => {});
    return () => ctrl.abort();
  }, [r, path]);
  if (!r) return <p role="status">{error || "Đang mở lần dựng…"}</p>;
  const active = !finished(r.state);
  async function act() {
    set(true);
    try {
      if (active) {
        await api(path + "/cancel", { method: "POST" });
        set(false);
      } else {
        retryKey.current ||= crypto.randomUUID();
        const child = await send(path + "/retry", undefined, retryKey.current);
        route.push("/runs/" + child.run_id);
      }
    } catch (e) {
      fail((e as Error).message);
      set(false);
    }
  }
  return (
    <>
      <div className="row">
        <Link className="row back" href="/">
          <ArrowLeft size={17} /> Xưởng phim
        </Link>
        {r.parent_run_id && (
          <Link className="back" href={"/runs/" + r.parent_run_id}>
            Mở bản trước
          </Link>
        )}
      </div>
      <h1>{r.title}</h1>
      <div className="row heading">
        <div className="row meta">
          <span className={"pill " + r.state}>{states[r.state]}</span> v
          {r.version} · {providerLabel(r.provider)}{" "}
          {r.scene_count &&
            " · " + r.scene_count + " cảnh · " + r.duration_s + " giây"}
        </div>
        {r.state !== "ready" && (
          <button disabled={busy || r.state === "cancelling"} onClick={act}>
            {active ? "Hủy dựng" : "Thử lại"}
          </button>
        )}
      </div>
      {active && (
        <div className="panel" aria-live="polite">
          <strong>
            {states[r.state]} · {r.progress}%
          </strong>
          {r.state === "rendering" && (
            <p>
              Đã dựng{" "}
              {
                new Set(
                  events
                    .filter(
                      (e) => e.event_type === "rendering" && e.payload.scene_id,
                    )
                    .map((e) => e.payload.scene_id),
                ).size
              }
              /{r.scene_count} cảnh{" "}
              {r.scene_id && " · Vừa xong cảnh " + r.scene_id}
            </p>
          )}
          <progress value={r.progress} max="100" />
        </div>
      )}
      {(error || message) && <p role="alert">{error || message}</p>}
      {r.error && (
        <div className="alert" role="alert">
          <b>{r.error.message}</b>
          <p>{String(r.error.details?.brief || "")}</p>
          <small>
            {r.error.stage} · {r.error.code} {r.error.scene_id} ·{" "}
            {r.error.trace_id}
          </small>
        </div>
      )}
      {r.scenes?.length ? (
        <Review run={r} />
      ) : (
        r.research && (
          <section className="panel">
            <h2>Bản nháp · {r.research.species}</h2>
            <p>{r.research.answer}</p>
            {Object.values(r.research.facts).map((f) => (
              <p key={f.claim}>
                <a href={f.url} rel="noreferrer" target="_blank">
                  {f.claim}
                </a>
              </p>
            ))}
          </section>
        )
      )}
      <details className="panel">
        <summary>Nhật ký công đoạn</summary>
        {events.map((e) => (
          <p key={e.id}>
            {states[e.event_type as Run["state"]]}{" "}
            {String(e.payload.scene_id || "")} · {String(e.payload.progress)}%{" "}
            {e.payload.reused ? " · Dùng lại hình" : ""}
          </p>
        ))}
      </details>
    </>
  );
}
