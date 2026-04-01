import client from "./client";

export const sendMessage = (message, model_id = null) =>
  client.post("/chat/", { message, model_id });

export const getChatHistory = (limit = 50) =>
  client.get("/chat/history", { params: { limit } });
