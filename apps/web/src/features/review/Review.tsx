"use client";
import { useRef, useState, useEffect } from "react";
import { Run } from "@/lib/api";
import { Download, ChevronLeft, ChevronRight } from "lucide-react";
import { activeScene, at, stamp } from "./timeline.mjs";
import { Editor } from "./Editor";
const labels: Record<string, string> = {
  clean: "MP4 sạch",
  subtitled: "MP4 có chữ",
  narration: "Lời TTS",
  srt: "Phụ đề SRT",
  ass: "Phụ đề ASS",
  bundle: "Dự án ZIP",
  ambience: "Âm nền",
  report: "Kiểm tra",
  episode: "Kịch bản",
  timeline: "Lịch dựng",
  direction: "Chỉ dẫn hình",
  sources: "Nguồn",
};
function highlight(text: string) {
  return text.split("*").map((v, i) => (i % 2 ? <mark key={i}>{v}</mark> : v));
}
export function Review({ run: r }: { run: Run }) {
  const player = useRef<HTMLVideoElement>(null);
  const [clean, set] = useState(false),
    [index, select] = useState(0),
    [tab, open] = useState("Cảnh");
  const seek = useRef(0),
    resume = useRef(false);
  const shots = r.scenes!,
    s = shots[index];
  const find = (kind: string, id?: string) =>
    r.artifacts.find((a) => a.kind === kind && (!id || a.scene_id === id))?.url;
  const list = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const box = list.current;
    const active = box?.children[index];
    if (box && active) {
      const b = box.getBoundingClientRect(),
        a = active.getBoundingClientRect();
      if (a.top < b.top || a.bottom > b.bottom)
        box.scrollTop += a.top - b.top - 56;
    }
  }, [index, tab]);
  const movie = find(clean ? "clean" : "subtitled");
  function go(i: number) {
    select(i);
    seek.current = at(shots[i]);
    if (player.current?.readyState) player.current.currentTime = seek.current;
  }
  function change(value: boolean) {
    if (value === clean) return;
    seek.current = player.current?.currentTime || 0;
    resume.current = !!player.current && !player.current.paused;
    set(value);
  }
  return (
    <section className="review">
      <div className="player">
        {movie ? (
          <>
            <video
              key={movie}
              ref={player}
              controls
              playsInline
              preload="metadata"
              src={movie}
              onLoadedMetadata={(e) => {
                e.currentTarget.currentTime = seek.current;
                if (resume.current) void e.currentTarget.play().catch(() => {});
              }}
              onTimeUpdate={(e) =>
                select(activeScene(shots, e.currentTarget.currentTime))
              }
            />
            <div className="row switch">
              <button aria-pressed={!clean} onClick={() => change(false)}>
                Có chữ
              </button>
              <button aria-pressed={clean} onClick={() => change(true)}>
                Bản sạch
              </button>
            </div>
            <small>1080 × 1920 · 30 fps · Chờ duyệt nội dung</small>
          </>
        ) : find("proof", s.id) ? (
          <img
            className="proof"
            src={find("proof", s.id)}
            alt="Đầu, giữa và cuối cảnh"
          />
        ) : (
          <div className="empty">Đang chuẩn bị hình…</div>
        )}
      </div>
      <div className="desk">
        <div className="story">
          <div className="row heading">
            <b>
              CẢNH {s.id}　·　{stamp(at(s))}
            </b>
            <div className="row">
              <button
                aria-label="Cảnh trước"
                disabled={!index}
                onClick={() => go(index - 1)}
              >
                <ChevronLeft />
              </button>
              <button
                aria-label="Cảnh sau"
                disabled={index === shots.length - 1}
                onClick={() => go(index + 1)}
              >
                <ChevronRight />
              </button>
            </div>
          </div>
          <h2>{highlight(s.lines.join(" "))}</h2>
          <p>{s.action}</p>
          <small>
            {s.motion}　·　{s.frames} khung　·　{s.facts.join(", ")}
          </small>
        </div>
        <div className="rail">
          {shots.map((item, i) => (
            <button
              aria-label={"Tua cảnh " + item.id}
              key={item.id}
              aria-pressed={index === i}
              style={{ flex: item.frames }}
              onClick={() => go(i)}
            />
          ))}
        </div>
        <div className="tabs">
          {["Cảnh", "Kịch bản", "Nguồn", "Tệp"].map((t) => (
            <button key={t} aria-pressed={t === tab} onClick={() => open(t)}>
              {t}
            </button>
          ))}
        </div>
        {tab === "Cảnh" && (
          <div className="scenes" ref={list}>
            {shots.map((item, i) => (
              <button
                key={item.id}
                aria-pressed={i === index}
                className="row"
                onClick={() => go(i)}
              >
                <b>{item.id}</b>
                <span className="grow">
                  {item.lines.join(" ").replaceAll("*", "")}
                </span>
                <small>{stamp(at(item))}</small>
              </button>
            ))}
          </div>
        )}
        {tab === "Kịch bản" && (
          <>
            {find("proof", s.id) && (
              <img
                className="proof"
                src={find("proof", s.id)}
                alt={"Ảnh kiểm cảnh " + s.id}
              />
            )}
            <p>Hiệu ứng dự kiến · {s.sfx}</p>
            {find("shot", s.id) && (
              <a
                className="back"
                href={find("shot", s.id)}
                download={s.id + ".mp4"}
              >
                Tải cảnh {s.id} không tiếng
              </a>
            )}
            {r.state === "ready" && <Editor key={s.id} run={r} scene={s} />}
          </>
        )}
        {tab === "Nguồn" && (
          <>
            <h2>{r.research?.species}</h2>
            <p>{r.research?.answer}</p>
            {Object.entries(r.research?.facts || {}).map(([k, f]) => (
              <div className="line" key={k}>
                <b>
                  {k} · {f.level}
                </b>
                <p>{f.claim}</p>
                <a href={f.url} target="_blank" rel="noreferrer">
                  {f.locator} ↗
                </a>
              </div>
            ))}
          </>
        )}
        {tab === "Tệp" && (
          <>
            <p>Thời gian dự kiến, chưa có giọng.</p>
            <div className="downloads">
              {r.artifacts
                .filter((a) => labels[a.kind])
                .map((a) => (
                  <a className="row" key={a.id} download href={a.url}>
                    <Download size={17} />
                    {labels[a.kind]}{" "}
                    <small>{(a.size_bytes / 1048576).toFixed(2)} MB</small>
                  </a>
                ))}
            </div>
          </>
        )}
      </div>
    </section>
  );
}
