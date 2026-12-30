"use client";
import { usePoll, Health } from "@/lib/api";
import { Create } from "@/features/create/Create";
import { History } from "@/features/runs/History";
export default function Home() {
  const { data, error } = usePoll<Health>("/health", 15000);
  return (
    <>
      <Create health={data} />
      {error && <p role="alert">{error}</p>}
      <History />
    </>
  );
}
