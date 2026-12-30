import "./studio.css";
import { Header } from "@/features/settings/Header";
export const metadata = {
  title: "Wildlife Studio · Xưởng phim động vật",
  description: "Kể chuyện thế giới tự nhiên bằng phim dọc 2D.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi">
      <body>
        <Header />
        <main>{children}</main>
      </body>
    </html>
  );
}
