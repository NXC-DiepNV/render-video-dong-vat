"use client";
import { useState, useRef } from "react";
import { useRouter } from "next/navigation";
import { Run, Scene, send } from "@/lib/api";
export function Editor({ run, scene }: { run: Run; scene: Scene }) {
  const [value, set] = useState(scene.lines.join("\n"));
  const [seconds, time] = useState(scene.frames / 30);
  const [error, fail] = useState("");
  const [busy, wait] = useState(false);
  const last = useRef({ body: "", key: "" });
  const router = useRouter();
  const lines = value.split("\n").map((l) => l.trim());
  const invalid =
    lines.length > 22 ||
    lines.some(
      (l) =>
        !l ||
        l.replaceAll("*", "").length > 27 ||
        l.split(/\s+/).length > 6 ||
        !/^([^*|]*)(\*[^*|]+\*[^*|]*)?$/.test(l),
    );
  async function save(force: boolean) {
    const body = {
      base_version: run.version,
      lines,
      seconds,
      force_render: force,
    };
    if (JSON.stringify(body) !== last.current.body)
      last.current = { body: JSON.stringify(body), key: crypto.randomUUID() };
    wait(true);
    try {
      const next = await send(
        "/runs/" + run.run_id + "/scenes/" + scene.id,
        body,
        last.current.key,
      );
      router.push("/runs/" + next.run_id);
    } catch (e) {
      fail((e as Error).message);
      wait(false);
    }
  }
  return (
    <section className="editor">
      <h3>Sửa lời cảnh {scene.id}</h3>
      <p>
        Mỗi dòng tối đa 6 tiếng, 27 ký tự. Dùng *dấu sao* để nhấn vàng. Kiểm lại
        nguồn khi đổi ý nghĩa.
      </p>
      <textarea
        aria-label="Lời kể"
        rows={7}
        value={value}
        onChange={(e) => set(e.target.value)}
      />
      <div className="story">
        {lines.map((line, i) => (
          <div key={i}>
            {line
              .split("*")
              .map((t, j) => (j % 2 ? <mark key={j}>{t}</mark> : t))}{" "}
            <small>
              · {line.split(/\s+/).length} tiếng ·{" "}
              {line.replaceAll("*", "").length} ký tự
            </small>
          </div>
        ))}
      </div>
      <label>
        Thời lượng (giây){" "}
        <input
          type="number"
          min={1}
          max={20}
          step="any"
          value={seconds}
          onChange={(e) => time(+e.target.value)}
        />
      </label>
      {(invalid || error) && (
        <p role="alert">
          {invalid
            ? "Rút ngắn từng dòng hoặc kiểm tra dấu nhấn. Ví dụ “Cá mẹ bơi tới.”"
            : error}
        </p>
      )}
      <div className="row">
        <button
          className="primary"
          disabled={invalid || busy}
          onClick={() => save(false)}
        >
          Lưu thành phiên bản mới
        </button>
        <button disabled={invalid || busy} onClick={() => save(true)}>
          Dựng lại cảnh {scene.id}
        </button>
      </div>
    </section>
  );
}
