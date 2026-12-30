"use client";
import { useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { Sparkles, ArrowUpRight, Feather } from "lucide-react";
import { send, Health } from "@/lib/api";
export function Create({ health }: { health?: Health }) {
  const [title, set] = useState("");
  const [error, fail] = useState("");
  const [busy, wait] = useState(false);
  const lock = useRef(false),
    field = useRef<HTMLInputElement>(null);
  const router = useRouter();
  async function submit() {
    if (lock.current || !title.trim()) return;
    wait(true);
    lock.current = true;
    fail("");
    try {
      const intent = JSON.parse(sessionStorage.getItem("create") || "null");
      const key = intent?.title === title ? intent.key : crypto.randomUUID();
      sessionStorage.setItem("create", JSON.stringify({ title, key }));
      const r = await send("/runs", { title }, key);
      sessionStorage.removeItem("create");
      router.push("/runs/" + r.run_id);
    } catch (e) {
      fail((e as Error).message);
      lock.current = false;
      wait(false);
    }
  }
  return (
    <>
      <section className="hero">
        <div className="eyebrow row">
          <Feather size={16} /> TẠO PHIM MỚI
        </div>
        <h1>
          <label htmlFor="title">
            Bạn muốn kể chuyện
            <br />
            về con gì?
          </label>
        </h1>
        <form
          className="row"
          onSubmit={(e) => {
            e.preventDefault();
            submit();
          }}
        >
          <input
            required
            id="title"
            ref={field}
            placeholder="Sao cá rô phi con lại chui vào miệng mẹ?"
            maxLength={200}
            value={title}
            onChange={(e) => {
              set(e.target.value);
              fail("");
            }}
            onKeyDown={(e) => {
              if (e.key === "Enter" && e.nativeEvent.isComposing)
                e.preventDefault();
            }}
          />
          <button className="primary row" disabled={busy || !title.trim()}>
            <Sparkles size={18} />
            {busy ? "Đang gửi…" : "Tạo video"}
          </button>
        </form>
        <div className="spec">
          Dọc 9:16　·　1–2 phút　·　Tối đa 16 cảnh　·　Tách giọng đọc
        </div>
        {error && (
          <p className="alert" role="alert">
            {error}
          </p>
        )}
      </section>
      {health?.provider === "fixture" ? (
        <section className="suggestions">
          <div className="row">
            <h2>Chọn nhanh đề tài mẫu</h2>
            <small>3 tiêu đề</small>
          </div>
          <div className="cards">
            {health.titles?.map((t, i) => (
              <button
                key={t}
                className="row suggestion"
                onClick={() => {
                  set(t);
                  fail("");
                  field.current?.focus();
                }}
              >
                <span className={"sample s" + i} />
                <span>{t}</span>
                <ArrowUpRight size={17} />
              </button>
            ))}
          </div>
        </section>
      ) : (
        health && (
          <p>
            {health.models?.[0] === "curated" &&
              "CLI viết lời mới từ kho dữ kiện có sẵn. "}
            Gợi ý · Rô phi vằn ấp trứng, cá con trú ẩn hay nhịp gọi của chim tu
            hú.
          </p>
        )
      )}
    </>
  );
}
