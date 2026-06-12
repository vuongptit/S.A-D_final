import { Outlet } from "react-router-dom";
import { Header } from "./Header";
import { ChatbotBubble } from "../../features/chatbot/ChatbotBubble";

export function AppLayout() {
  return (
    <div className="min-h-screen bg-neutral-50">
      <Header />
      <main className="mx-auto w-full max-w-7xl px-4 pb-16 pt-6 sm:px-6 lg:pt-8">
        <Outlet />
      </main>
      <ChatbotBubble />
    </div>
  );
}
