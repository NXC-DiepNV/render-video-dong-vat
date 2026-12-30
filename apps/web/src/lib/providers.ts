const providers: Record<string, string> = {
  fixture: "Dữ liệu mẫu",
  gemini: "Gemini",
  codex_cli: "Codex CLI",
  antigravity_cli: "Antigravity CLI",
};

export function providerLabel(provider?: string) {
  return provider ? (providers[provider] ?? provider) : "Chưa cấu hình";
}
