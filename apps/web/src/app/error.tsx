"use client";
export default function ErrorPanel({ reset }: { reset: () => void }) {
  return (
    <section>
      <h2>Chưa mở được trang</h2>
      <button onClick={reset}>Thử lại</button>
    </section>
  );
}
