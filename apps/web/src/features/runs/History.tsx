"use client";
import { providerLabel } from "@/lib/providers";

import {
  HistoryPage,
  usePoll,
  states,
  runLabel,
  dateVN,
  api,
  Run,
} from "@/lib/api";
import { useState } from "react";
import Link from "next/link";
import { Film, ChevronRight } from "lucide-react";
export function History() {
  const { data, error } = usePoll<HistoryPage>("/runs", 5000);
  const [more, set] = useState<HistoryPage>();
  const [filter, choose] = useState("all");
  const [err, fail] = useState("");
  const cursor = more ? more.next_cursor : data?.next_cursor;
  const runs = Array.from(
    new Map(
      [...(more?.items || []), ...(data?.items || [])].map((r) => [
        r.run_id,
        r,
      ]),
    ).values(),
  ).sort((a, b) => b.created_at.localeCompare(a.created_at));
  const list = runs.filter((r) => filter === "all" || r.state === filter);
  async function load() {
    try {
      const page = await api<HistoryPage>("/runs?cursor=" + cursor);
      set({ ...page, items: [...(more?.items || []), ...page.items] });
    } catch {
      fail("Không tải được lịch sử.");
    }
  }
  return (
    <section>
      <div className="row heading">
        <h2>Video của bạn</h2>
        <select
          aria-label="Lọc trạng thái"
          value={filter}
          onChange={(e) => choose(e.target.value)}
        >
          <option value="all">Tất cả trạng thái</option>
          {Object.entries(states).map(([key, label]) => (
            <option value={key} key={key}>
              {key === "needs_asset"
                ? "Thiếu hình hoặc cần kiểm tra cảnh"
                : label}
            </option>
          ))}
        </select>
      </div>
      {(error || err) && <p role="alert">{error || err}</p>}
      <div className="library">
        {!list.length && (
          <div className="empty">
            <Film />
            {data ? "Chưa có video trong danh sách này." : "Đang tải lịch sử…"}
          </div>
        )}
        {list.map((r) => (
          <Item key={r.run_id} run={r} />
        ))}
      </div>
      {cursor && <button onClick={load}>Tải thêm</button>}
    </section>
  );
}
function Item({ run: r }: { run: Run }) {
  const img = r.artifacts[0];
  return (
    <Link className="item row" href={"/runs/" + r.run_id}>
      <div className="thumb">
        {img ? <img alt="" src={img.url} /> : <Film />}
      </div>
      <div className="grow">
        <strong>{r.title}</strong>
        <small>
          {dateVN(r.created_at)} · v{r.version} · {providerLabel(r.provider)}
          {r.duration_s ? " · " + r.duration_s + " giây" : ""}
        </small>
      </div>
      <span className={"pill " + r.state}>
        {runLabel(r)}
        {r.progress > 0 && r.progress < 100 ? " · " + r.progress + "%" : ""}
      </span>
      <ChevronRight size={18} />
    </Link>
  );
}
