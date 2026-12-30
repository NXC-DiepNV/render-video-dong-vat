"use client";
import { usePoll, Health } from "@/lib/api";
export default function Assets() {
  const { data: h, error } = usePoll<Health>("/health", 60000);
  return (
    <>
      <h1>Thư viện tài nguyên</h1>
      <p>{error || "Các gói hình và âm thanh đã đăng ký trên máy này."}</p>
      {Object.entries(h?.catalog || {}).map(([name, p]) => (
        <section key={name} className="panel">
          <small>
            {name} · v{p.version}
          </small>
          <h2>{p.species}</h2>
          <p>{p.habitat}</p>
          <p>
            {name === "tilapia"
              ? "Nền nước và hiệu ứng theo động tác"
              : "Nền gió tổng hợp, không giả tiếng chim"}
          </p>
          <details>
            <summary>{Object.keys(p.motions).length} chuyển động</summary>
            {Object.entries(p.motions).map(([id, m]) => (
              <div className="line" key={id}>
                <b>{id}</b> · {m.view} · {m.ref_frames} khung<p>{m.action}</p>
              </div>
            ))}
          </details>
        </section>
      ))}
      <p>
        Để thêm gói, xem mục mở rộng loài trong docs/05-RENDER.md. Chỉ dùng mã
        vẽ đã được duyệt.
      </p>
    </>
  );
}
