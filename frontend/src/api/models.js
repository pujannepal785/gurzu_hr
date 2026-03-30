import client from "./client";

export const getModels = () => client.get("/models/");

export const setPreferredModel = (model_id) =>
  client.put("/models/preference", { model_id });
