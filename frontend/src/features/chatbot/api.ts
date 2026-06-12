import { apiClient } from "../../lib/axios";

export type ChatbotSource = {
  type?: string;
  product_id?: string;
};

export type ChatbotProduct = {
  product_id: string;
  name: string;
  category?: string;
  brand?: string;
  price?: number;
  stock?: number;
  image_url?: string | null;
  reason?: string;
};

export type ChatbotResponse = {
  intent: string;
  answer: string;
  products?: ChatbotProduct[];
  sources: ChatbotSource[];
};

export async function sendChatbotMessage(payload: {
  user_id?: string;
  message: string;
}) {
  const response = await apiClient.post<ChatbotResponse>("/api/chatbot", payload);
  return response.data;
}
