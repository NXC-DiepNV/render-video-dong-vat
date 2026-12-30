"use client";
import { providerLabel } from "@/lib/providers";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Bird, Layers, SlidersHorizontal, Clapperboard } from "lucide-react";
import { usePoll, Health } from "@/lib/api";
export function Header() {
  const path = usePathname();
  const { data: h, error } = usePoll<Health>("/health", 12000);
  return (
    <header>
      <div className="bar row">
        <Link className="brand row" href="/">
          <span>
            <Bird size={27} />
          </span>
          Wildlife Studio
        </Link>
        <nav className="row">
          {[
            ["/", "Xưởng phim", Clapperboard],
            ["/assets", "Tài nguyên", Layers],
            ["/settings", "Cấu hình AI", SlidersHorizontal],
          ].map(([href, label, Icon]) => (
            <Link
              key={String(href)}
              className="row"
              aria-current={path === href ? "page" : undefined}
              href={String(href)}
            >
              <Icon size={17} />
              {String(label)}
            </Link>
          ))}
        </nav>
        <Link href="/settings" className="status row">
          <i className={!error && h?.status === "ok" ? "on" : ""} />
          {error
            ? "Mất kết nối"
            : !h
              ? "Đang kết nối"
              : providerLabel(h.provider)}
          {h?.status === "degraded" ? " · Kiểm tra" : ""}
        </Link>
      </div>
    </header>
  );
}
