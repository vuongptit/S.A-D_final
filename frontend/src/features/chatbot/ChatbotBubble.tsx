import { FormEvent, useMemo, useRef, useState } from "react";
import { Bot, Loader2, MessageCircle, Send, X } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { sendChatbotMessage, type ChatbotProduct } from "./api";
import { useAuthStore } from "../auth/store";
import { cn } from "../../lib/cn";
import { formatCurrencyVND } from "../../lib/format";

type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  products?: ChatbotProduct[];
};

const suggestedPrompts = [
  "Gợi ý sản phẩm phù hợp với tôi",
  "Tôi nên mua tai nghe hay loa bluetooth?",
  "Có sản phẩm thời trang nào đáng mua không?",
];

export function ChatbotBubble() {
  const navigate = useNavigate();
  const user = useAuthStore((state) => state.user);
  const [isOpen, setIsOpen] = useState(false);
  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "welcome",
      role: "assistant",
      content:
        "Xin chào, tôi có thể tư vấn sản phẩm hoặc gợi ý mặt hàng phù hợp với bạn.",
    },
  ]);
  const [isSending, setIsSending] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const userId = useMemo(() => {
    if (!user?.id) return undefined;
    return String(user.id);
  }, [user?.id]);

  const openChat = () => {
    setIsOpen(true);
    window.setTimeout(() => inputRef.current?.focus(), 80);
  };

  const submitMessage = async (event?: FormEvent, override?: string) => {
    event?.preventDefault();
    const text = (override ?? message).trim();
    if (!text || isSending) return;

    setMessage("");
    setMessages((current) => [
      ...current,
      { id: crypto.randomUUID(), role: "user", content: text },
    ]);
    setIsSending(true);

    try {
      const result = await sendChatbotMessage({ user_id: userId, message: text });
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content:
            result.answer ||
            "Tôi chưa có câu trả lời phù hợp cho yêu cầu này.",
          products: result.products
            ?.filter((product) => product.product_id && product.name)
            .slice(0, 4),
        },
      ]);
    } catch {
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content:
            "Hiện chưa kết nối được AI Service. Vui lòng thử lại sau.",
        },
      ]);
    } finally {
      setIsSending(false);
    }
  };

  const openProduct = (productId: string) => {
    setIsOpen(false);
    navigate(`/products/${productId}`);
  };

  return (
    <div className="fixed bottom-5 right-5 z-[80]">
      {isOpen ? (
        <section
          aria-label="Trợ lý mua sắm AI"
          className="fixed bottom-24 left-4 right-4 z-[80] flex max-h-[calc(100dvh-8rem)] flex-col overflow-hidden rounded-lg border border-neutral-200 bg-white shadow-2xl sm:left-auto sm:right-5 sm:w-[30rem]"
        >
          <header className="flex shrink-0 items-center justify-between gap-3 border-b border-neutral-200 bg-secondary px-4 py-3 text-white">
            <div className="flex min-w-0 items-center gap-3">
              <span className="flex h-9 w-9 items-center justify-center rounded-full bg-primary text-secondary">
                <Bot className="h-5 w-5" aria-hidden="true" />
              </span>
              <div className="min-w-0">
                <h2 className="text-sm font-bold">Trợ lý mua sắm AI</h2>
                <p className="truncate text-xs text-neutral-300">
                  Tư vấn sản phẩm và gợi ý cá nhân
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setIsOpen(false)}
              className="shrink-0 rounded-lg p-2 text-neutral-300 transition hover:bg-white/10 hover:text-white focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
              aria-label="Đóng trợ lý"
              title="Đóng"
            >
              <X className="h-5 w-5" aria-hidden="true" />
            </button>
          </header>

          <div className="min-h-[18rem] flex-1 space-y-3 overflow-y-auto bg-neutral-50 px-4 py-4">
            {messages.map((item) => {
              const hasProducts =
                item.role === "assistant" &&
                item.products &&
                item.products.length > 0;

              return (
                <div
                  key={item.id}
                  className={cn(
                    "flex flex-col gap-2",
                    item.role === "user" ? "items-end" : "items-start",
                  )}
                >
                  <div
                    className={cn(
                      "max-w-[85%] rounded-lg px-3 py-2 text-sm leading-6 shadow-sm",
                      item.role === "user"
                        ? "ml-auto bg-primary text-secondary"
                        : "mr-auto border border-neutral-200 bg-white text-secondary",
                    )}
                  >
                    {item.content}
                  </div>

                  {hasProducts ? (
                    <div className="mr-auto grid w-full max-w-[92%] gap-2">
                      {item.products!.map((product) => (
                        <button
                          key={product.product_id}
                          type="button"
                          onClick={() => openProduct(product.product_id)}
                          className="flex gap-3 rounded-lg border border-neutral-200 bg-white p-2 text-left shadow-sm transition hover:border-secondary hover:shadow-md focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary"
                        >
                          <div className="h-16 w-16 shrink-0 overflow-hidden rounded-lg bg-neutral-100">
                            {product.image_url ? (
                              <img
                                src={product.image_url}
                                alt={product.name}
                                className="h-full w-full object-cover"
                              />
                            ) : null}
                          </div>
                          <div className="min-w-0 flex-1">
                            <p className="line-clamp-2 text-sm font-bold text-secondary">
                              {product.name}
                            </p>
                            <p className="mt-1 text-xs uppercase text-neutral-500">
                              {product.category ?? "sản phẩm"}
                            </p>
                            {product.price !== undefined ? (
                              <p className="mt-1 text-sm font-bold text-secondary">
                                {formatCurrencyVND(product.price)}
                              </p>
                            ) : null}
                          </div>
                        </button>
                      ))}
                    </div>
                  ) : null}
                </div>
              );
            })}

            {isSending ? (
              <div className="mr-auto flex max-w-[85%] items-center gap-2 rounded-lg border border-neutral-200 bg-white px-3 py-2 text-sm text-neutral-600 shadow-sm">
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                Đang trả lời...
              </div>
            ) : null}
          </div>

          <div className="shrink-0 border-t border-neutral-200 bg-white px-4 py-3">
            <div className="mb-3 flex flex-wrap gap-2">
              {suggestedPrompts.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => submitMessage(undefined, prompt)}
                  disabled={isSending}
                  className="rounded-full border border-neutral-200 px-3 py-1 text-xs font-medium text-neutral-700 transition hover:border-secondary hover:text-secondary disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {prompt}
                </button>
              ))}
            </div>
            <form onSubmit={submitMessage} className="flex gap-2">
              <input
                ref={inputRef}
                value={message}
                onChange={(event) => setMessage(event.target.value)}
                placeholder="Nhập câu hỏi..."
                className="min-w-0 flex-1 rounded-lg border border-neutral-300 px-3 py-2 text-sm focus:border-secondary focus:outline-none focus:ring-2 focus:ring-primary/40"
              />
              <button
                type="submit"
                disabled={!message.trim() || isSending}
                className="inline-flex h-10 w-10 items-center justify-center rounded-lg bg-secondary text-white transition hover:bg-neutral-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:cursor-not-allowed disabled:bg-neutral-300"
                aria-label="Gửi tin nhắn"
                title="Gửi"
              >
                <Send className="h-4 w-4" aria-hidden="true" />
              </button>
            </form>
          </div>
        </section>
      ) : null}

      <button
        type="button"
        onClick={openChat}
        className="inline-flex h-14 w-14 items-center justify-center rounded-full bg-primary text-secondary shadow-xl ring-1 ring-black/10 transition hover:scale-105 hover:bg-yellow-300 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-secondary"
        aria-label="Mở trợ lý mua sắm AI"
        title="Trợ lý mua sắm AI"
      >
        <MessageCircle className="h-7 w-7" aria-hidden="true" />
      </button>
    </div>
  );
}
