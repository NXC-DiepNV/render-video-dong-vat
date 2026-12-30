"use client";
import { providerLabel } from "@/lib/providers";

import { usePoll, Health } from "@/lib/api";
export default function Settings() {
  const { data: h, error } = usePoll<Health>("/health", 8000);
  return (
    <>
      <h1>Cấu hình AI</h1>
      <div className="panel">
        <h2>{h ? providerLabel(h.provider) : "Đang kết nối"}</h2>
        <p>{error}</p>
        {h &&
          [
            ["Cơ sở dữ liệu", h.database],
            ["Hàng đợi", h.queue],
            ["Worker AI", h.ai_worker],
            ["Bộ dựng", h.renderer],
            ["Cấu hình nhà cung cấp", h.configured],
          ].map(([name, ok]) => (
            <div className="line row" key={String(name)}>
              {name}
              <b>{ok ? "Sẵn sàng" : "Cần kiểm tra"}</b>
            </div>
          ))}
        {h && h.provider !== "fixture" && (
          <>
            <p>
              Nghiên cứu ·{" "}
              {h.models?.[0] === "curated"
                ? "Kho dữ kiện có sẵn về cá rô phi và chim tu hú"
                : h.models?.[0] || "Chưa đặt"}
            </p>
            <p>
              Model viết ·{" "}
              {h.models?.[1] === "default"
                ? "Mặc định của CLI"
                : h.models?.[1] || "Chưa đặt"}
            </p>
          </>
        )}
        <h3>Viết kịch bản bằng CLI trên Windows</h3>
        <p>
          Dừng ứng dụng bằng Ctrl+C sau khi dựng xong. Tại thư mục dự án, chạy
          một trong hai lệnh sau và đăng nhập khi được yêu cầu.
        </p>
        <p>
          <code>{String.raw`.\.venv\Scripts\python.exe ops\windows_local.py --provider codex`}</code>
        </p>
        <p>
          <code>{String.raw`.\.venv\Scripts\python.exe ops\windows_local.py --provider antigravity`}</code>
        </p>
        <p>
          Cần cài Codex CLI hoặc Antigravity CLI (agy). Mỗi CLI có phiên đăng
          nhập riêng của Studio. Đặt <code>AI_CLI_MODEL</code> để chọn model.
          Tài khoản CLI có thể bị tính phí.
        </p>
        <p>
          Để tìm nguồn mới, đặt <code>AI_CLI_RESEARCH=gemini</code> và điền khóa
          cùng model nghiên cứu bên dưới.
        </p>
        <h3>Đổi cấu hình trên máy chủ</h3>
        <p>
          Trong <code>.env</code>, đặt <code>AI_PROVIDER=gemini</code>, điền{" "}
          <code>GEMINI_API_KEY</code>, <code>GEMINI_RESEARCH_MODEL</code> và{" "}
          <code>GEMINI_WRITER_MODEL</code>. Chạy lại{" "}
          <code>docker compose up -d --build</code>. Các yêu cầu Gemini có thể
          tính phí. Trạng thái sẵn sàng chỉ kiểm cấu hình, chưa xác nhận hạn
          mức.
        </p>
      </div>
    </>
  );
}
